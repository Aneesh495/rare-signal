# Walkthrough 3: Reversible Role-Based Adjudication and Audit Rollback

This walkthrough traces how disagreements or newly discovered ambiguity in entity eligibility are adjudicated transparently with role separation and one-click rollback.

## Source Code Links
- Append-only adjudication ledger: [`engine/rare_signal/game/adjudication.py`](../../engine/rare_signal/game/adjudication.py)
- Replay consistency auditor: [`engine/rare_signal/game/replay_auditor.py`](../../engine/rare_signal/game/replay_auditor.py)
- Web Adjudication view: [`web/src/views/adjudicationView.ts`](../../web/src/views/adjudicationView.ts)
- Independent Go ledger check: [`verifier/internal/adjudication/adjudication.go`](../../verifier/internal/adjudication/adjudication.go)

## Step-by-Step Execution
1. **Proposal by Reviewer**: A `reviewer` actor submits `action="propose"` proposing `new_accepted` and `new_tier` (1..5) with a mandatory non-empty `rationale` for a `(prompt_id, canonical_id)` pair. The event appends to the JSONL adjudication log without changing active acceptance state yet.
2. **RBAC Enforcement**: Attempting to `approve`, `reject`, or `revert` as `reviewer` fails immediately with HTTP 403; `verifier/internal/adjudication` similarly rejects mutated bundles under `ADJUDICATION_ROLE_VIOLATION` (`nc8_adjudication_role_escalation`).
3. **Editor Approval**: An `editor` issues `action="approve"`, activating the proposed tier/acceptance override and emitting an immutable approval event referencing prior state (`prev_accepted`, `prev_tier`).
4. **One-Click Revert**: Clicking **Revert** issues `action="revert"` pointing `reverted_event_id` back to the approved event, restoring `(prev_accepted, prev_tier)` deterministically when replaying the ledger from top to bottom.
