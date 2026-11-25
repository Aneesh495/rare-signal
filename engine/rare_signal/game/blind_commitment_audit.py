"""Cryptographic SHA-256 commit-reveal verifier for Blind Research Game mode."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class BlindRevealVerification:
    """Audit result verifying that revealed labels match the sealed pre-decision hash."""

    prompt_id: str
    expected_commitment_hash: str
    recomputed_hash: str
    hash_matched: bool
    reveal_after_decision: bool
    valid: bool


def compute_blind_seal_hash(
    prompt_id: str,
    expected_answer_ids: tuple[str, ...],
    tier_assignments: dict[str, int],
) -> str:
    """Compute canonical SHA-256 over prompt ground-truth labels prior to decision entry."""
    payload = {
        "prompt_id": prompt_id,
        "expected_answer_ids": list(sorted(expected_answer_ids)),
        "tier_assignments": {k: tier_assignments[k] for k in sorted(tier_assignments)},
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def verify_blind_reveal(
    *,
    prompt_id: str,
    committed_hash: str,
    expected_answer_ids: tuple[str, ...],
    tier_assignments: dict[str, int],
    decision_ts_utc: str | None,
    reveal_ts_utc: str | None,
) -> BlindRevealVerification:
    """Verify hash equality and strict temporal ordering (reveal_ts >= decision_ts)."""
    recomputed = compute_blind_seal_hash(prompt_id, expected_answer_ids, tier_assignments)
    hash_ok = (recomputed == committed_hash)
    order_ok = bool(decision_ts_utc and reveal_ts_utc and reveal_ts_utc >= decision_ts_utc)
    return BlindRevealVerification(
        prompt_id=prompt_id,
        expected_commitment_hash=committed_hash,
        recomputed_hash=recomputed,
        hash_matched=hash_ok,
        reveal_after_decision=order_ok,
        valid=(hash_ok and order_ok),
    )
