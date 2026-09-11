"""Deterministic lexical and orthographic rule evaluators."""

from __future__ import annotations

import re

from rare_signal.models_types import ConstraintSpec, EpistemicStatus, EvidenceItem
from rare_signal.normalization.unicode_fold import fold_unicode

_VOWEL_GROUP_RE = re.compile(r"[aeiouy]+", re.IGNORECASE)


def count_syllables(surface: str) -> int:
    """Deterministic English orthographic syllable estimator."""
    folded = fold_unicode(surface).replace(" ", "")
    if not folded:
        return 0
    total = 0
    for word in fold_unicode(surface).split():
        groups = _VOWEL_GROUP_RE.findall(word)
        count = len(groups)
        if word.endswith("e") and count > 1 and not word.endswith(("le", "ye")):
            count -= 1
        total += max(1, count)
    return total


def evaluate_lexical_constraint(
    display_name: str,
    constraint: ConstraintSpec,
    source_ref: str,
) -> tuple[bool, EvidenceItem]:
    """Evaluate one lexical ConstraintSpec against a candidate display name."""
    folded = fold_unicode(display_name)
    compact = folded.replace(" ", "")
    op = constraint.operator
    val = constraint.value

    passed = False
    detail = ""
    if op == "starts_with":
        target = str(val).lower()
        passed = compact.startswith(target)
        detail = f"'{display_name}' normalized '{compact}' starts_with '{target}': {passed}"
    elif op == "ends_with":
        target = str(val).lower()
        passed = compact.endswith(target)
        detail = f"'{display_name}' normalized '{compact}' ends_with '{target}': {passed}"
    elif op == "contains":
        target = str(val).lower()
        passed = target in compact
        detail = f"'{display_name}' normalized '{compact}' contains '{target}': {passed}"
    elif op == "not_contains":
        target = str(val).lower()
        passed = target not in compact
        detail = f"'{display_name}' normalized '{compact}' lacks '{target}': {passed}"
    elif op == "length_exact":
        target_len = int(val)
        passed = len(compact) == target_len
        detail = f"'{display_name}' letter count={len(compact)} == {target_len}: {passed}"
    elif op == "length_min":
        target_len = int(val)
        passed = len(compact) >= target_len
        detail = f"'{display_name}' letter count={len(compact)} >= {target_len}: {passed}"
    elif op == "length_max":
        target_len = int(val)
        passed = len(compact) <= target_len
        detail = f"'{display_name}' letter count={len(compact)} <= {target_len}: {passed}"
    elif op == "word_count":
        target_wc = int(val)
        wc = len(folded.split())
        passed = wc == target_wc
        detail = f"'{display_name}' word count={wc} == {target_wc}: {passed}"
    elif op == "double_letter":
        passed = any(a == b for a, b in zip(compact, compact[1:]))
        detail = f"'{display_name}' has consecutive identical letters: {passed}"
    elif op == "palindrome":
        passed = len(compact) > 1 and compact == compact[::-1]
        detail = f"'{display_name}' is palindrome: {passed}"
    elif op == "syllables_exact":
        syl = count_syllables(display_name)
        target_syl = int(val)
        passed = syl == target_syl
        detail = f"'{display_name}' estimated syllables={syl} == {target_syl}: {passed}"
    else:
        passed = True
        detail = f"Unknown lexical operator '{op}' bypassed"

    if constraint.negated and op != "not_contains":
        passed = not passed
        detail += " (negated)"

    ev = EvidenceItem(
        rule_id=f"lex:{op}",
        direction="for" if passed else "against",
        summary=detail,
        source_ref=source_ref,
        weight=constraint.confidence if passed else -constraint.confidence,
        epistemic_status=EpistemicStatus.EXACT_PROOF,
    )
    return passed, ev
