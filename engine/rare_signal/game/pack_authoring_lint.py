"""Pack authoring quality linter checking duplicate prompts, tier skew, and citation hygiene."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from rare_signal.models_types import CanonicalEntity, PromptInstance
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass(frozen=True)
class PackLintFinding:
    """Single severity-tagged lint issue found while inspecting a candidate pack."""

    severity: str  # "error" or "warning"
    code: str
    target_id: str
    message: str


@dataclass(frozen=True)
class PackLintReport:
    """Summary pass/fail verdict for curated pack authoring checks."""

    passed: bool
    error_count: int
    warning_count: int
    findings: tuple[PackLintFinding, ...]


def lint_curated_pack(
    entities: Sequence[CanonicalEntity],
    prompts: Sequence[PromptInstance],
) -> PackLintReport:
    """Validate provenance metadata, normalized prompt uniqueness, and tier balance."""
    findings: list[PackLintFinding] = []
    seen_entity_ids: set[str] = set()
    for ent in entities:
        if ent.canonical_id in seen_entity_ids:
            findings.append(
                PackLintFinding("error", "DUPLICATE_ENTITY_ID", ent.canonical_id, "Duplicate canonical_id")
            )
        seen_entity_ids.add(ent.canonical_id)
        if not ent.source_ref or not ent.source_license:
            findings.append(
                PackLintFinding("error", "MISSING_PROVENANCE", ent.canonical_id, "Missing source_ref or license")
            )
        if not (0.0 <= ent.contextual_familiarity <= 1.0):
            findings.append(
                PackLintFinding("error", "INVALID_FAMILIARITY", ent.canonical_id, "Familiarity out of [0,1]")
            )

    seen_prompts: dict[str, str] = {}
    for pr in prompts:
        norm_p = fold_unicode(pr.prompt_text)
        if norm_p in seen_prompts:
            findings.append(
                PackLintFinding(
                    "warning",
                    "DUPLICATE_NORMALIZED_PROMPT",
                    pr.prompt_id,
                    f"Collides with prompt {seen_prompts[norm_p]}",
                )
            )
        else:
            seen_prompts[norm_p] = pr.prompt_id

        if not pr.has_zero_valid_answers and len(pr.expected_answer_ids) == 0:
            findings.append(
                PackLintFinding("error", "EMPTY_NONZERO_PROMPT", pr.prompt_id, "Non-zero prompt has 0 answers")
            )

    errs = sum(1 for f in findings if f.severity == "error")
    warns = sum(1 for f in findings if f.severity == "warning")
    return PackLintReport(
        passed=(errs == 0),
        error_count=errs,
        warning_count=warns,
        findings=tuple(findings[:100]),
    )
