"""JSONL import and export utilities for rights-cleared evaluation prompt packs."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.dsl.compiler import DSLCompiler
from rare_signal.eligibility.evaluator import EligibilityEvaluator
from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class PackExportStats:
    """Summary of exported prompt pack records."""

    path: str
    prompt_count: int
    categories: tuple[str, ...]


def export_prompts_jsonl(
    prompts: list[PromptInstance],
    out_path: Path,
) -> PackExportStats:
    """Write prompt instances to deterministic JSONL."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cats: set[str] = set()
    with out_path.open("w", encoding="utf-8") as fh:
        for p in prompts:
            cats.add(p.category)
            fh.write(json.dumps(p.to_dict(), sort_keys=True) + "\n")
    return PackExportStats(
        path=str(out_path),
        prompt_count=len(prompts),
        categories=tuple(sorted(cats)),
    )


def import_evaluation_pack_jsonl(
    path: Path,
    kb: KnowledgeBase,
    *,
    revision_id: str = "imported-pack-r1",
    max_prompts: int = 5000,
) -> list[PromptInstance]:
    """Import manually supplied or rights-cleared prompt specifications into PromptInstance objects."""
    if not path.is_file():
        raise FileNotFoundError(f"Prompt pack file not found: {path}")
    compiler = DSLCompiler()
    evaluator = EligibilityEvaluator(kb.normalizer)
    imported: list[PromptInstance] = []

    with path.open("r", encoding="utf-8") as fh:
        for idx, raw_line in enumerate(fh, start=1):
            if len(imported) >= max_prompts:
                break
            line = raw_line.strip()
            if not line:
                continue
            obj = json.loads(line)
            prompt_text = str(obj["prompt_text"]).strip()
            comp = compiler.compile(prompt_text)
            if not comp.is_valid:
                continue

            provided_tiers = obj.get("tier_assignments")
            if isinstance(provided_tiers, dict) and provided_tiers:
                tier_map = {str(k): int(v) for k, v in provided_tiers.items() if str(k) in kb.by_id}
                expected_ids = tuple(sorted(tier_map.keys()))
            else:
                eligible_ids: list[str] = []
                tier_map = {}
                for ent in kb.entities:
                    if evaluator.evaluate(ent, comp.spec).is_eligible:
                        eligible_ids.append(ent.canonical_id)
                        tier_map[ent.canonical_id] = max(
                            1, min(5, int(round(1.0 + 4.0 * (1.0 - ent.contextual_familiarity))))
                        )
                expected_ids = tuple(sorted(eligible_ids))

            top_ids = tuple(
                str(x) for x in obj.get("top_editorial_ids", []) if str(x) in tier_map
            )
            if not top_ids and expected_ids:
                best = max(expected_ids, key=lambda cid: (tier_map[cid], kb.by_id[cid].editorial_memorability))
                top_ids = (best,)

            imported.append(
                PromptInstance(
                    prompt_id=str(obj.get("prompt_id", f"imp-{idx:04d}")),
                    family_id=str(obj.get("family_id", f"imp_fam_{idx:04d}")),
                    category=str(obj.get("category", "General")),
                    prompt_text=prompt_text,
                    language=str(obj.get("language", comp.spec.language)),
                    dsl_spec=comp.spec,
                    split=str(obj.get("split", "test")),
                    revision_id=str(obj.get("revision_id", revision_id)),
                    created_at_utc=str(obj.get("created_at_utc", "2026-12-01T00:00:00+00:00")),
                    expected_answer_ids=expected_ids,
                    top_editorial_ids=top_ids,
                    tier_assignments=tier_map,
                    annotator_judgments={},
                    cohort_response_counts={},
                    volunteered_attempt_counts={},
                    is_ambiguous=bool(obj.get("is_ambiguous", False)),
                    is_multilingual_challenge=bool(obj.get("is_multilingual_challenge", False)),
                    has_zero_valid_answers=(len(expected_ids) == 0),
                )
            )
    return imported
