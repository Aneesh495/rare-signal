"""Automated prompt-pack quality linter checking ambiguity, duplicates, and pool balance."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.models_types import PromptInstance
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass(frozen=True)
class PackLintIssue:
    """Single quality warning or error discovered in a prompt pack."""

    severity: str  # "error" or "warning"
    prompt_id: str
    code: str
    message: str


@dataclass(frozen=True)
class PackLintReport:
    """Summary of pack-level quality checks."""

    passed: bool
    prompts_checked: int
    error_count: int
    warning_count: int
    issues: tuple[PackLintIssue, ...]


def lint_prompt_pack(
    prompts: list[PromptInstance],
    kb: KnowledgeBase,
) -> PackLintReport:
    """Validate prompt pack invariants including unique texts, valid entities, and tier ranges."""
    issues: list[PackLintIssue] = []
    seen_texts: dict[str, str] = {}

    for p in prompts:
        norm = fold_unicode(p.prompt_text)
        if norm in seen_texts:
            issues.append(
                PackLintIssue(
                    severity="error",
                    prompt_id=p.prompt_id,
                    code="DUPLICATE_PROMPT_SURFACE",
                    message=f"Duplicate prompt text matches {seen_texts[norm]}",
                )
            )
        else:
            seen_texts[norm] = p.prompt_id

        if not p.has_zero_valid_answers and not p.expected_answer_ids:
            issues.append(
                PackLintIssue(
                    severity="error",
                    prompt_id=p.prompt_id,
                    code="EMPTY_EXPECTED_POOL",
                    message="Prompt marked answerable has zero expected_answer_ids",
                )
            )

        for cid, tier in p.tier_assignments.items():
            if tier < 1 or tier > 5:
                issues.append(
                    PackLintIssue(
                        severity="error",
                        prompt_id=p.prompt_id,
                        code="INVALID_TIER",
                        message=f"Tier {tier} for {cid} outside 1..5",
                    )
                )
            if cid not in kb.by_id:
                issues.append(
                    PackLintIssue(
                        severity="error",
                        prompt_id=p.prompt_id,
                        code="UNKNOWN_ENTITY",
                        message=f"Canonical ID '{cid}' missing from KnowledgeBase",
                    )
                )

        if p.expected_answer_ids and not p.top_editorial_ids:
            issues.append(
                PackLintIssue(
                    severity="warning",
                    prompt_id=p.prompt_id,
                    code="NO_TOP_PICK",
                    message="Answerable prompt has no designated top_editorial_ids",
                )
            )

    err_c = sum(1 for i in issues if i.severity == "error")
    warn_c = sum(1 for i in issues if i.severity == "warning")
    return PackLintReport(
        passed=(err_c == 0),
        prompts_checked=len(prompts),
        error_count=err_c,
        warning_count=warn_c,
        issues=tuple(issues[:100]),
    )
