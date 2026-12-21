"""Command-line interface backing all Rare Signal Makefile targets and release checks."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from rare_signal.config import EngineConfig, ProfileName
from rare_signal.corpus import (
    KnowledgeBase,
    build_annotated_prompt_pack,
    load_entities_from_sqlite,
    load_prompts_from_sqlite,
    save_corpus_atomic,
    validate_corpus,
)
from rare_signal.eval import (
    partition_by_split,
    run_rarity_evaluation,
    run_retrieval_benchmark,
    write_study_report,
)
from rare_signal.evidence import generate_acceptance_bundle
from rare_signal.game import ResearchGameManager
from rare_signal.models_types import (
    AdjudicationAction,
    AdjudicationRole,
    ObjectiveMode,
    PolicyRequest,
)
from rare_signal.policy import RareSignalPolicyEngine
from rare_signal.probabilistic import fit_model_suite_for_seed


def _load_or_build_corpus(config: EngineConfig) -> tuple[KnowledgeBase, list]:
    if config.db_path.exists():
        try:
            ents = load_entities_from_sqlite(config.db_path)
            prompts = load_prompts_from_sqlite(config.db_path)
            if ents and prompts:
                return KnowledgeBase(ents), prompts
        except Exception:
            pass
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile=config.profile)
    save_corpus_atomic(
        config.db_path,
        kb.entities,
        prompts,
        revision_id=config.corpus_revision,
        corpus_digest=kb.digest(),
    )
    return kb, prompts


DOCTOR_TOOLS = ("go", "tsc", "bun", "dot", "git")


def cmd_doctor(config: EngineConfig) -> int:
    usage = shutil.disk_usage(config.repo_root)
    print(f"Python: {sys.version.split()[0]}")
    print(f"Repo root: {config.repo_root}")
    print(f"Disk free bytes: {usage.free:,}")
    print(f"Configured max project cap bytes: {config.budget.max_project_bytes:,}")
    missing = []
    for tool in DOCTOR_TOOLS:
        path = shutil.which(tool)
        print(f"Tool {tool}: {path or 'MISSING'}")
        if path is None:
            missing.append(tool)
    if missing:
        print("Missing tools: " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0


def cmd_build_corpus(config: EngineConfig) -> int:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile=config.profile)
    report = validate_corpus(kb, prompts)
    if not report.passed:
        print("Corpus validation failed:", report.errors, file=sys.stderr)
        return 1
    save_corpus_atomic(
        config.db_path,
        kb.entities,
        prompts,
        revision_id=config.corpus_revision,
        corpus_digest=kb.digest(),
    )
    print(
        f"Built SQLite corpus at {config.db_path}: "
        f"entities={report.entity_count}, prompts={report.prompt_count}, "
        f"categories={report.category_count}, family_leaks={report.cross_split_family_leaks}"
    )
    return 0


def _ensure_benchmark_dir(out_dir: Path) -> bool:
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"Cannot create benchmark output directory {out_dir}: {exc}", file=sys.stderr)
        return False
    return True


def cmd_benchmark_retrieval(config: EngineConfig, output: Path | None = None) -> int:
    out_dir = output if output is not None else config.artifacts_dir / "bench"
    if not _ensure_benchmark_dir(out_dir):
        return 1
    kb, prompts = _load_or_build_corpus(config)
    parts = partition_by_split(prompts)
    limit = 60 if config.profile == "fast" else 140
    report = run_retrieval_benchmark(kb, parts.test, limit=limit)
    out_file = out_dir / "retrieval_bench.json"
    out_file.write_text(json.dumps(report.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"Retrieval benchmark ({report.prompts_benchmarked} prompts): "
        f"recall@5={report.recall_at_5}, recall@20={report.recall_at_20}, "
        f"MRR={report.mean_reciprocal_rank}, uncached_p50={report.uncached_p50_ms}ms, "
        f"cached_p50={report.cached_p50_ms}ms ({report.cache_speedup_ratio}x)"
    )
    return 0


def cmd_evaluate_rarity(config: EngineConfig, output: Path | None = None) -> int:
    out_dir = output if output is not None else config.artifacts_dir / "bench"
    if not _ensure_benchmark_dir(out_dir):
        return 1
    kb, prompts = _load_or_build_corpus(config)
    corp_report = validate_corpus(kb, prompts)
    parts = partition_by_split(prompts)
    ret_report = run_retrieval_benchmark(kb, parts.test, limit=60 if config.profile == "fast" else 140)
    rarity_report, _ = run_rarity_evaluation(
        kb,
        prompts,
        config,
        eval_limit=80 if config.profile == "fast" else None,
    )
    (out_dir / "rarity_eval.json").write_text(
        json.dumps(rarity_report.to_dict(), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    study_dir = output if output is not None else config.repo_root / "docs" / "study"
    write_study_report(
        study_dir / "rarity_editorial_study.md",
        kb,
        corp_report,
        ret_report,
        rarity_report,
    )
    print(f"Rarity evaluation gate passed: {rarity_report.prespecified_gate_passed}")
    for note in rarity_report.gate_notes:
        print(f"  - {note}")
    return 0 if rarity_report.prespecified_gate_passed else 1


def cmd_demo(config: EngineConfig, out_dir: Path) -> int:
    """Integrated demonstration: timed question with two valid surprising answers, probabilities, and adjudication."""
    kb, prompts = _load_or_build_corpus(config)
    parts = partition_by_split(prompts)
    suite = fit_model_suite_for_seed(kb, parts.train, parts.val, seed=config.training_seeds[0])
    policy_engine = RareSignalPolicyEngine(kb, config, suites_by_seed={config.training_seeds[0]: suite})

    demo_prompt_text = "Name a landlocked country in Africa ending in i"
    demo_prompt = next((p for p in prompts if p.prompt_text == demo_prompt_text), None)
    if demo_prompt is None:
        demo_prompt = next(p for p in prompts if p.category == "Geography" and len(p.expected_answer_ids) >= 3)

    rec_top = policy_engine.recommend(
        PolicyRequest(
            prompt_text=demo_prompt.prompt_text,
            objective=ObjectiveMode.TOP_TIER,
            model_name="calibrated_joint",
            seed=config.training_seeds[0],
        )
    )
    rec_exp = policy_engine.recommend(
        PolicyRequest(
            prompt_text=demo_prompt.prompt_text,
            objective=ObjectiveMode.EXPECTED_POINTS,
            risk_aversion=0.35,
            model_name="calibrated_joint",
            seed=config.training_seeds[0],
        )
    )

    game_mgr = ResearchGameManager(kb, prompts, config)
    rnd = game_mgr.start_round(blind_mode=True, prompt_ids=[demo_prompt.prompt_id])
    # Submit surprising valid answer (e.g. second valid answer or Eswatini/Burundi/Malawi)
    ans_cid = demo_prompt.expected_answer_ids[min(1, len(demo_prompt.expected_answer_ids) - 1)]
    ans_name = kb.by_id[ans_cid].display_name
    pre_reveal = game_mgr.submit_answer(rnd.round_id, demo_prompt.prompt_id, ans_name, elapsed_seconds=6.4)
    revealed = game_mgr.reveal_round(rnd.round_id)

    adj_ev = game_mgr.adjudicate_prompt_answer(
        round_id=rnd.round_id,
        prompt_id=demo_prompt.prompt_id,
        canonical_id=ans_cid,
        actor_role=AdjudicationRole.REVIEWER,
        actor_id="demo-reviewer",
        action=AdjudicationAction.OVERRIDE_TIER,
        rationale="Demonstrate independent post-submission adjudication reveal",
        new_tier=5,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    demo_payload = {
        "prompt": {
            "prompt_id": demo_prompt.prompt_id,
            "prompt_text": demo_prompt.prompt_text,
            "category": demo_prompt.category,
        },
        "scoring_assumptions": asdict(config.scoring),
        "ranked_top_tier_mode": rec_top.to_dict(),
        "ranked_expected_points_mode": rec_exp.to_dict(),
        "blind_submission_pre_reveal": pre_reveal,
        "post_reveal_round": revealed.to_public_dict(),
        "independent_adjudication_event": adj_ev.to_dict(),
    }
    (out_dir / "demo_output.json").write_text(
        json.dumps(demo_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    top_cands = [
        f"{c.exact_answer_string} (P(acc)={c.p_accepted:.2f}, P(top|acc)={c.p_top_given_accepted:.2f}, E[pts]={c.expected_points:.1f})"
        for c in rec_top.candidates[:3]
    ]
    print(f"Integrated Demo Prompt: {demo_prompt.prompt_text}")
    print("Top ranked candidates:", " | ".join(top_cands))
    print(f"Submitted '{ans_name}' in 6.4s (blind sealed={pre_reveal['sealed_commitment_hash'][:12]}...)")
    print(f"Revealed & adjudicated score: {revealed.total_points()} pts ({revealed.total_depth_metres()} m depth)")
    print(f"Saved reproducible output to {out_dir / 'demo_output.json'}")
    return 0


def cmd_acceptance(config: EngineConfig, out_dir: Path) -> int:
    kb, prompts = _load_or_build_corpus(config)
    manifest = generate_acceptance_bundle(out_dir, kb, prompts, config)
    print(f"Acceptance bundle written to {out_dir} (files={len(manifest['files'])}, wall={manifest['wall_time_seconds']}s)")
    return 0


def cmd_release(config: EngineConfig, out_dir: Path) -> int:
    acc_dir = config.artifacts_dir / "acceptance"
    verify_dir = config.artifacts_dir / "verify"
    inputs = {
        "acceptance_manifest.json": acc_dir / "manifest.json",
        "evidence_index.json": acc_dir / "evidence_index.json",
        "verify_report.json": verify_dir / "verify_report.json",
        "negative_controls.json": verify_dir / "negative_controls.json",
    }
    missing = [source.name for source in inputs.values() if not source.is_file()]
    if missing:
        print("Missing release inputs: " + ", ".join(missing) +
              "; run make acceptance and make verify first", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, source in inputs.items():
        shutil.copy2(source, out_dir / name)
    print(f"Release evidence assembled in {out_dir}")
    return 0


def cmd_serve(config: EngineConfig, host: str, port: int) -> int:
    from rare_signal.api.routes import AppRuntime
    from rare_signal.api.server import start_server

    kb, prompts = _load_or_build_corpus(config)
    runtime = AppRuntime(kb, prompts, config)
    srv = start_server(runtime, host=host, port=port)
    print(f"Rare Signal server listening on http://{host}:{port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


def cmd_check_prose(config: EngineConfig) -> int:
    """Verify public docs, UI copy, and source comments contain zero em dashes or forbidden claims."""
    violations: list[str] = []
    scan_roots = [
        config.repo_root / "README.md",
        config.repo_root / "BUILD_STATUS.md",
        config.repo_root / "INVENTORY.md",
        config.repo_root / "ENGINE_SPEC.md",
        config.repo_root / "docs",
        config.repo_root / "engine",
        config.repo_root / "verifier",
        config.repo_root / "web" / "src",
    ]
    forbidden_patterns = (
        ("\u2014", "em-dash character U+2014"),
        ("lines of code", "advertised line count"),
        ("commit count", "advertised commit count"),
    )
    exts = {".md", ".py", ".go", ".ts", ".css", ".html", ".dot"}

    def check_file(path: Path) -> None:
        if not path.is_file() or path.suffix not in exts:
            return
        text = path.read_text(encoding="utf-8", errors="replace")
        for idx, line in enumerate(text.splitlines(), start=1):
            if path.name == "cli.py" and (
                "forbidden_patterns" in line
                or "advertised line count" in line
                or "advertised commit count" in line
            ):
                continue
            if path.name == "unicode_fold.py" and "\\u2014" in line:
                continue
            low = line.lower()
            for pat, desc in forbidden_patterns:
                if pat in low:
                    violations.append(f"{path.relative_to(config.repo_root)}:{idx}: {desc}")

    for root in scan_roots:
        if root.is_file():
            check_file(root)
        elif root.is_dir():
            for p in root.rglob("*"):
                check_file(p)

    if violations:
        print("Prose check failed:", file=sys.stderr)
        for v in violations[:20]:
            print("  -", v, file=sys.stderr)
        return 1
    print("Prose check passed: zero em dashes and zero advertised metric claims")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rare-signal")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor")
    for name in ("build-corpus", "benchmark-retrieval", "evaluate-rarity"):
        p = sub.add_parser(name)
        p.add_argument("--profile", choices=("fast", "full"), default="fast")

    p_demo = sub.add_parser("demo")
    p_demo.add_argument("--out", default="artifacts/demo")
    p_demo.add_argument("--profile", choices=("fast", "full"), default="fast")

    p_bench = sub.add_parser("bench")
    p_bench.add_argument("--profile", choices=("fast", "full"), default="fast")
    p_bench.add_argument("--out", type=Path, help="write both reports and the study to this directory")

    p_acc = sub.add_parser("acceptance")
    p_acc.add_argument("--profile", choices=("fast", "full"), default="fast")
    p_acc.add_argument("--out", default="artifacts/acceptance")

    p_rel = sub.add_parser("release")
    p_rel.add_argument("--out", default="artifacts/release")

    p_srv = sub.add_parser("serve")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8421)
    p_srv.add_argument("--profile", choices=("fast", "full"), default="fast")

    sub.add_parser("check-prose")

    args = parser.parse_args(argv)
    profile: ProfileName = getattr(args, "profile", "fast")
    config = EngineConfig.from_repo(profile=profile)

    if args.command == "doctor":
        return cmd_doctor(config)
    if args.command == "build-corpus":
        return cmd_build_corpus(config)
    if args.command == "benchmark-retrieval":
        return cmd_benchmark_retrieval(config)
    if args.command == "evaluate-rarity":
        return cmd_evaluate_rarity(config)
    if args.command == "demo":
        return cmd_demo(config, Path(args.out))
    if args.command == "bench":
        rc = cmd_benchmark_retrieval(config, args.out)
        return rc if rc != 0 else cmd_evaluate_rarity(config, args.out)
    if args.command == "acceptance":
        return cmd_acceptance(config, Path(args.out))
    if args.command == "release":
        return cmd_release(config, Path(args.out))
    if args.command == "serve":
        return cmd_serve(config, args.host, args.port)
    if args.command == "check-prose":
        return cmd_check_prose(config)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
