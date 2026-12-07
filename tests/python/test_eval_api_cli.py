"""Integration tests for evaluation, leakage checks, evidence bundle, API routes, and CLI."""

from pathlib import Path

from rare_signal.api.routes import AppRuntime, dispatch_api_request
from rare_signal.cli import main as cli_main
from rare_signal.config import EngineConfig
from rare_signal.corpus import KnowledgeBase, build_annotated_prompt_pack
from rare_signal.eval import audit_split_leakage, build_chronological_split, partition_by_split


def test_leakage_auditor_and_chronological_split() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    parts = partition_by_split(prompts)
    audit = audit_split_leakage(parts.train + parts.val, parts.test + parts.untouched_holdout)
    assert audit.passed is True
    assert len(audit.shared_family_ids) == 0

    early, late = build_chronological_split(prompts, cutoff_fraction=0.75)
    chrono_audit = audit_split_leakage(early, late, enforce_chronology=False)
    assert chrono_audit.passed is True


def test_api_routes_end_to_end() -> None:
    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb, profile="fast")
    cfg = EngineConfig.from_repo(profile="fast")
    runtime = AppRuntime(kb, prompts, cfg)

    st, health = dispatch_api_request(runtime, "GET", "/api/health", {}, None)
    assert st == 200
    assert health["status"] == "ok"

    st, rec = dispatch_api_request(
        runtime,
        "POST",
        "/api/recommend",
        {},
        {"prompt_text": "Name a country ending in ia", "objective": "top_tier"},
    )
    assert st == 200
    assert rec["unknown_prediction"] is False
    assert len(rec["candidates"]) > 0

    st, bad = dispatch_api_request(runtime, "POST", "/api/recommend", {}, {"prompt_text": ""})
    assert st == 400
    assert "error" in bad

    st, chk = dispatch_api_request(
        runtime,
        "POST",
        "/api/dataset/check",
        {},
        {"prompt_text": "Name a country in Asia", "candidate_text": "Ceylon"},
    )
    assert st == 200
    assert chk["normalization"]["obsolete_matched"] is True

    st, imp = dispatch_api_request(
        runtime,
        "POST",
        "/api/dataset/import",
        {},
        {"prompt_text": "Name a chemical element ending in on", "category": "Science & Chemistry"},
    )
    assert st == 200
    assert imp["eligible_count"] >= 5

    st, cmp_obj = dispatch_api_request(
        runtime,
        "POST",
        "/api/compare-objectives",
        {},
        {"prompt_text": "Name a country ending in ia"},
    )
    assert st == 200
    assert set(cmp_obj["objectives"].keys()) == {"top_tier", "expected_points", "cohort_rarity"}

    st, mat = dispatch_api_request(
        runtime,
        "POST",
        "/api/matrix",
        {},
        {"prompt_text": "Name a country ending in ia"},
    )
    assert st == 200
    assert len(mat["matrix"]) > 0

    st, ent = dispatch_api_request(
        runtime,
        "GET",
        "/api/entity",
        {"canonical_id": ["country:burundi"]},
        None,
    )
    assert st == 200
    assert ent["entity"]["display_name"] == "Burundi"


def test_cli_doctor_reports_every_missing_tool(monkeypatch, capsys) -> None:
    import rare_signal.cli as cli

    present = {"go", "dot"}
    monkeypatch.setattr(cli.shutil, "which", lambda t: f"/bin/{t}" if t in present else None)
    assert cli_main(["doctor"]) == 1
    out = capsys.readouterr()
    for tool in ("tsc", "bun", "git"):
        assert f"Tool {tool}: MISSING" in out.out
    assert "Missing tools: tsc, bun, git" in out.err

    monkeypatch.setattr(cli.shutil, "which", lambda t: f"/bin/{t}")
    assert cli_main(["doctor"]) == 0


def test_cli_demo_and_check_prose(tmp_path: Path) -> None:
    assert cli_main(["demo", "--out", str(tmp_path / "demo")]) == 0
    assert (tmp_path / "demo" / "demo_output.json").exists()
    assert cli_main(["check-prose"]) == 0
