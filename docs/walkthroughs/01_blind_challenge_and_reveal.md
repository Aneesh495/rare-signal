# Walkthrough 1: Timed Blind Challenge and Commit-Reveal Scoring

This walkthrough traces a full offline research round from prompt commitment through timed answer submission, explicit reveal, and replay auditing.

## Source Code Links
- Game session state machine: [`engine/rare_signal/game/session.py`](../../engine/rare_signal/game/session.py)
- Blind commitment sealing: [`engine/rare_signal/game/blind_mode.py`](../../engine/rare_signal/game/blind_mode.py)
- Deterministic grading rules: [`engine/rare_signal/game/rules.py`](../../engine/rare_signal/game/rules.py)
- Web timed challenge view: [`web/src/views/challengeView.ts`](../../web/src/views/challengeView.ts)
- Go blind timing & bounds check: [`verifier/internal/blindseal/blindseal.go`](../../verifier/internal/blindseal/blindseal.go)

## Step-by-Step Execution
1. **Start Blind Round**: Sending `POST /api/game/start` calls `GameSessionManager.start_round`, selecting prompts (via `schedule_daily_challenge` or seeded sampling) while sealing editorial tier assignments under `sealed_commitment_hash` with `labels_revealed=false`.
2. **Scoped Autocomplete**: Typing into the answer box queries `GET /api/autocomplete`, powered by `TrieAutocomplete` over folded aliases without leaking hidden tier values.
3. **Timed Submission**: Submitting an answer sends `elapsed_seconds` to `grade_submission`. Answers exceeding `timer_limit_seconds + 0.05` (25.0s nominal) are recorded as `timed_out=true`, `accepted=false`, and `points=0`.
4. **Canonical Alias Resolution**: Accepted answers map surfaces to one `canonical_id` (`normalized_name` + Unicode fold + exonyms) and check deterministic constraint eligibility via `EligibilityEvaluator`.
5. **Explicit Reveal & Conservation Audit**: Invoking reveal transitions `labels_revealed=true` (`reveal_timestamp_utc >= decision_timestamp_utc`), exposing top-editorial examples and computing `depth_metres = points * depth_metres_per_point`.
6. **Verify via Go**: Running `make verify` confirms in `blindseal` and `timing` that no pre-reveal tier leakage or timeout score tampering occurred.
