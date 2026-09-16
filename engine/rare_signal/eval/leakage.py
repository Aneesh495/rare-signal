"""Leakage auditing across paraphrase groups, normalized text, and chronology."""

from __future__ import annotations

from dataclasses import dataclass

from rare_signal.models_types import PromptInstance
from rare_signal.normalization.unicode_fold import fold_unicode


@dataclass(frozen=True)
class LeakageAuditReport:
    """Audit report confirming zero cross-split family, surface, or temporal leakage."""

    passed: bool
    shared_family_ids: tuple[str, ...]
    shared_normalized_prompts: tuple[str, ...]
    chronological_violations: int


def audit_split_leakage(
    train_prompts: list[PromptInstance],
    eval_prompts: list[PromptInstance],
    *,
    enforce_chronology: bool = False,
) -> LeakageAuditReport:
    """Verify zero family overlap, zero prompt-text overlap, and optional chronological ordering."""
    train_fams = {p.family_id for p in train_prompts}
    eval_fams = {p.family_id for p in eval_prompts}
    shared_fams = tuple(sorted(train_fams & eval_fams))

    train_texts = {fold_unicode(p.prompt_text) for p in train_prompts}
    eval_texts = {fold_unicode(p.prompt_text) for p in eval_prompts}
    shared_texts = tuple(sorted(train_texts & eval_texts))

    chrono_violations = 0
    if enforce_chronology and train_prompts and eval_prompts:
        max_train_ts = max(p.created_at_utc for p in train_prompts)
        chrono_violations = sum(1 for p in eval_prompts if p.created_at_utc < max_train_ts)

    passed = (
        len(shared_fams) == 0
        and len(shared_texts) == 0
        and chrono_violations == 0
    )
    return LeakageAuditReport(
        passed=passed,
        shared_family_ids=shared_fams,
        shared_normalized_prompts=shared_texts,
        chronological_violations=chrono_violations,
    )
