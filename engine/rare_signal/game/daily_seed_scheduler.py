"""Deterministic UTC daily challenge pack scheduler with holdout-leakage guards."""

from __future__ import annotations

import datetime as dt
import hashlib
from dataclasses import dataclass
from typing import Iterable, Sequence

from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class DailyChallengePack:
    """Reproducible daily challenge slate keyed by ISO UTC date."""

    date_iso: str
    schedule_digest: str
    prompts: tuple[PromptInstance, ...]
    category_counts: dict[str, int]
    excluded_holdout_ids: tuple[str, ...]


def schedule_daily_challenge(
    candidate_prompts: Sequence[PromptInstance],
    *,
    date_iso: str | None = None,
    rounds_per_pack: int = 5,
    holdout_prompt_ids: Iterable[str] = (),
    holdout_family_ids: Iterable[str] = (),
    max_per_category: int = 2,
    salt: str = "rare-signal-daily-v1",
) -> DailyChallengePack:
    """Select a deterministic, leakage-free balanced daily challenge slate."""
    resolved_date = date_iso or dt.datetime.now(dt.timezone.utc).date().isoformat()
    blocked_ids = {pid for pid in holdout_prompt_ids}
    blocked_families = {fid for fid in holdout_family_ids}

    excluded: list[str] = []
    eligible: list[PromptInstance] = []
    for p in candidate_prompts:
        if p.prompt_id in blocked_ids or p.family_id in blocked_families:
            excluded.append(p.prompt_id)
        else:
            eligible.append(p)

    # Order canonically by deterministic SHA-256 key so scheduling is invariant to input list order
    scored = sorted(
        eligible,
        key=lambda p: (
            _deterministic_key(resolved_date, salt, p.prompt_id),
            p.prompt_id,
        ),
    )

    selected: list[PromptInstance] = []
    used_families: set[str] = set()
    cat_counts: dict[str, int] = {}

    for p in scored:
        if len(selected) >= rounds_per_pack:
            break
        if p.family_id in used_families:
            continue
        if cat_counts.get(p.category, 0) >= max(1, max_per_category):
            continue
        selected.append(p)
        used_families.add(p.family_id)
        cat_counts[p.category] = cat_counts.get(p.category, 0) + 1

    # Fallback pass relaxes category cap only if needed to meet requested round count
    if len(selected) < rounds_per_pack:
        selected_ids = {p.prompt_id for p in selected}
        for p in scored:
            if len(selected) >= rounds_per_pack:
                break
            if p.prompt_id in selected_ids:
                continue
            selected.append(p)
            selected_ids.add(p.prompt_id)
            cat_counts[p.category] = cat_counts.get(p.category, 0) + 1

    digest_input = f"{resolved_date}:{salt}:" + ",".join(p.prompt_id for p in selected)
    schedule_digest = hashlib.sha256(digest_input.encode("utf-8")).hexdigest()

    return DailyChallengePack(
        date_iso=resolved_date,
        schedule_digest=schedule_digest,
        prompts=tuple(selected),
        category_counts=dict(sorted(cat_counts.items())),
        excluded_holdout_ids=tuple(sorted(excluded)),
    )


def _deterministic_key(date_iso: str, salt: str, prompt_id: str) -> str:
    payload = f"{salt}|{date_iso}|{prompt_id}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
