"""Blind-mode label sealing ensuring ground-truth labels remain hidden until decision time."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json

from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class SealedPromptView:
    """Blind-mode prompt projection withholding tier/top/answer labels until decision commit."""

    prompt_id: str
    category: str
    prompt_text: str
    language: str
    blind_mode: bool
    labels_revealed: bool
    sealed_commitment_hash: str
    decision_timestamp_utc: str | None
    reveal_timestamp_utc: str | None


def compute_label_commitment_hash(prompt: PromptInstance) -> str:
    """Cryptographic commitment to ground-truth tiers and top picks prior to decision time."""
    payload = json.dumps(
        {
            "prompt_id": prompt.prompt_id,
            "expected_answer_ids": list(prompt.expected_answer_ids),
            "top_editorial_ids": list(prompt.top_editorial_ids),
            "tier_assignments": prompt.tier_assignments,
        },
        sort_keys=True,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def create_sealed_view(prompt: PromptInstance, *, blind_mode: bool) -> SealedPromptView:
    """Return a blind-mode view with labels suppressed until decision_timestamp_utc is recorded."""
    commit = compute_label_commitment_hash(prompt)
    return SealedPromptView(
        prompt_id=prompt.prompt_id,
        category=prompt.category,
        prompt_text=prompt.prompt_text,
        language=prompt.language,
        blind_mode=blind_mode,
        labels_revealed=not blind_mode,
        sealed_commitment_hash=commit,
        decision_timestamp_utc=None,
        reveal_timestamp_utc=None if blind_mode else datetime.now(timezone.utc).isoformat(),
    )


def verify_blind_reveal_order(decision_ts: str | None, reveal_ts: str | None) -> bool:
    """Verify that decision_timestamp_utc strictly precedes or equals reveal_timestamp_utc."""
    if not decision_ts or not reveal_ts:
        return False
    d = datetime.fromisoformat(decision_ts)
    r = datetime.fromisoformat(reveal_ts)
    return d <= r
