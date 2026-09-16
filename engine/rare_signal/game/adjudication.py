"""Role-based reversible answer adjudication ledger."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import uuid

from rare_signal.models_types import AdjudicationAction, AdjudicationRole

_ROLE_PERMISSIONS: dict[AdjudicationRole, frozenset[AdjudicationAction]] = {
    AdjudicationRole.CURATOR: frozenset({
        AdjudicationAction.ACCEPT,
        AdjudicationAction.REJECT,
        AdjudicationAction.OVERRIDE_TIER,
    }),
    AdjudicationRole.REVIEWER: frozenset({
        AdjudicationAction.ACCEPT,
        AdjudicationAction.REJECT,
        AdjudicationAction.OVERRIDE_TIER,
        AdjudicationAction.REVERT,
    }),
    AdjudicationRole.AUDITOR: frozenset({
        AdjudicationAction.REVERT,
    }),
}


@dataclass(frozen=True)
class AdjudicationEvent:
    """Immutable audit record for one adjudication or reversal."""

    event_id: str
    prompt_id: str
    canonical_id: str
    actor_role: AdjudicationRole
    actor_id: str
    action: AdjudicationAction
    prev_accepted: bool
    new_accepted: bool
    prev_tier: int
    new_tier: int
    rationale: str
    reverted_event_id: str | None
    timestamp_utc: str

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["actor_role"] = self.actor_role.value
        d["action"] = self.action.value
        return d


@dataclass(frozen=True)
class AdjudicatedState:
    """Effective adjudication state for a (prompt_id, canonical_id) pair."""

    prompt_id: str
    canonical_id: str
    accepted: bool
    tier: int
    last_event_id: str | None


class AdjudicationLedger:
    """Append-only role-gated adjudication log supporting exact state reversal."""

    def __init__(self) -> None:
        self.events: list[AdjudicationEvent] = []
        self._state: dict[tuple[str, str], AdjudicatedState] = {}
        self._event_by_id: dict[str, AdjudicationEvent] = {}

    def get_state(
        self,
        prompt_id: str,
        canonical_id: str,
        *,
        default_accepted: bool = False,
        default_tier: int = 0,
    ) -> AdjudicatedState:
        return self._state.get(
            (prompt_id, canonical_id),
            AdjudicatedState(
                prompt_id=prompt_id,
                canonical_id=canonical_id,
                accepted=default_accepted,
                tier=default_tier,
                last_event_id=None,
            ),
        )

    def apply(
        self,
        *,
        prompt_id: str,
        canonical_id: str,
        actor_role: AdjudicationRole,
        actor_id: str,
        action: AdjudicationAction,
        rationale: str,
        new_tier: int | None = None,
        current_accepted: bool = False,
        current_tier: int = 0,
        target_revert_event_id: str | None = None,
    ) -> AdjudicationEvent:
        if action not in _ROLE_PERMISSIONS[actor_role]:
            raise PermissionError(
                f"Role '{actor_role.value}' is not authorized to perform '{action.value}'"
            )
        if not rationale.strip():
            raise ValueError("Adjudication rationale must be non-empty")

        existing = self.get_state(
            prompt_id,
            canonical_id,
            default_accepted=current_accepted,
            default_tier=current_tier,
        )
        prev_acc = existing.accepted
        prev_tier = existing.tier

        if action == AdjudicationAction.ACCEPT:
            next_acc = True
            next_tier = new_tier if (new_tier is not None and 1 <= new_tier <= 5) else max(1, prev_tier or 3)
            rev_id = None
        elif action == AdjudicationAction.REJECT:
            next_acc = False
            next_tier = 0
            rev_id = None
        elif action == AdjudicationAction.OVERRIDE_TIER:
            if new_tier is None or not (1 <= new_tier <= 5):
                raise ValueError("OVERRIDE_TIER requires new_tier in 1..5")
            next_acc = True
            next_tier = new_tier
            rev_id = None
        elif action == AdjudicationAction.REVERT:
            ref_id = target_revert_event_id or existing.last_event_id
            if not ref_id or ref_id not in self._event_by_id:
                raise ValueError("No valid prior adjudication event found to revert")
            target_ev = self._event_by_id[ref_id]
            if target_ev.prompt_id != prompt_id or target_ev.canonical_id != canonical_id:
                raise ValueError("Target revert event does not match prompt/candidate")
            next_acc = target_ev.prev_accepted
            next_tier = target_ev.prev_tier
            rev_id = ref_id
        else:
            raise ValueError(f"Unsupported adjudication action: {action}")

        ev = AdjudicationEvent(
            event_id=f"adj-{uuid.uuid4().hex[:10]}",
            prompt_id=prompt_id,
            canonical_id=canonical_id,
            actor_role=actor_role,
            actor_id=actor_id,
            action=action,
            prev_accepted=prev_acc,
            new_accepted=next_acc,
            prev_tier=prev_tier,
            new_tier=next_tier,
            rationale=rationale.strip(),
            reverted_event_id=rev_id,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
        )
        self.events.append(ev)
        self._event_by_id[ev.event_id] = ev
        self._state[(prompt_id, canonical_id)] = AdjudicatedState(
            prompt_id=prompt_id,
            canonical_id=canonical_id,
            accepted=next_acc,
            tier=next_tier,
            last_event_id=ev.event_id,
        )
        return ev
