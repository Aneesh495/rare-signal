package adjudication

import (
	"os"
	"path/filepath"
	"testing"
)

func TestVerifyAdjudicationLedger(t *testing.T) {
	dir := t.TempDir()
	valid := `{
		"adjudication_events": [
			{
				"event_id": "e1",
				"prompt_id": "p1",
				"canonical_id": "country:nauru",
				"actor_role": "curator",
				"actor_id": "u1",
				"action": "override_tier",
				"prev_accepted": true,
				"new_accepted": true,
				"prev_tier": 4,
				"new_tier": 5,
				"rationale": "Strong editorial recall",
				"timestamp_utc": "2026-12-05T12:00:00Z"
			}
		]
	}`
	if err := os.WriteFile(filepath.Join(dir, "round_replay.json"), []byte(valid), 0644); err != nil {
		t.Fatal(err)
	}
	if code, err := VerifyAdjudicationLedger(dir); err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}

	escalated := `{
		"adjudication_events": [
			{
				"event_id": "e2",
				"prompt_id": "p1",
				"canonical_id": "country:nauru",
				"actor_role": "auditor",
				"actor_id": "u2",
				"action": "override_tier",
				"prev_accepted": true,
				"new_accepted": true,
				"prev_tier": 4,
				"new_tier": 5,
				"rationale": "Unauthorized escalate",
				"timestamp_utc": "2026-12-05T12:05:00Z"
			}
		]
	}`
	if err := os.WriteFile(filepath.Join(dir, "round_replay.json"), []byte(escalated), 0644); err != nil {
		t.Fatal(err)
	}
	if code, err := VerifyAdjudicationLedger(dir); err == nil || code != "ADJUDICATION_ROLE_VIOLATION" {
		t.Fatalf("expected ADJUDICATION_ROLE_VIOLATION, got %s: %v", code, err)
	}
}
