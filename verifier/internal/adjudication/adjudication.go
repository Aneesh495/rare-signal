package adjudication

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

type AdjudicationEvent struct {
	EventID         string `json:"event_id"`
	PromptID        string `json:"prompt_id"`
	CanonicalID     string `json:"canonical_id"`
	ActorRole       string `json:"actor_role"`
	ActorID         string `json:"actor_id"`
	Action          string `json:"action"`
	PrevAccepted    bool   `json:"prev_accepted"`
	NewAccepted     bool   `json:"new_accepted"`
	PrevTier        int    `json:"prev_tier"`
	NewTier         int    `json:"new_tier"`
	Rationale       string `json:"rationale"`
	RevertedEventID string `json:"reverted_event_id"`
	TimestampUTC    string `json:"timestamp_utc"`
}

type roundReplayEvents struct {
	AdjudicationEvents []AdjudicationEvent `json:"adjudication_events"`
}

var allowedByRole = map[string]map[string]bool{
	"curator":  {"accept": true, "reject": true, "override_tier": true},
	"reviewer": {"accept": true, "reject": true, "override_tier": true, "revert": true},
	"auditor":  {"revert": true},
}

func VerifyAdjudicationLedger(bundleDir string) (string, error) {
	raw, err := os.ReadFile(filepath.Join(bundleDir, "round_replay.json"))
	if err != nil {
		return "CORRUPT_ROUND_REPLAY", err
	}
	var doc roundReplayEvents
	if err := json.Unmarshal(raw, &doc); err != nil {
		return "CORRUPT_ROUND_REPLAY", err
	}

	seen := make(map[string]AdjudicationEvent)
	for _, ev := range doc.AdjudicationEvents {
		if strings.TrimSpace(ev.Rationale) == "" {
			return "ADJUDICATION_MISSING_RATIONALE", fmt.Errorf("event %s missing rationale", ev.EventID)
		}
		perms, ok := allowedByRole[ev.ActorRole]
		if !ok || !perms[ev.Action] {
			return "ADJUDICATION_ROLE_VIOLATION", fmt.Errorf("role '%s' not permitted to execute '%s' (%s)", ev.ActorRole, ev.Action, ev.EventID)
		}
		if ev.Action == "revert" {
			target, found := seen[ev.RevertedEventID]
			if !found {
				return "ADJUDICATION_INVALID_REVERT", fmt.Errorf("revert event %s references missing event %s", ev.EventID, ev.RevertedEventID)
			}
			if ev.NewAccepted != target.PrevAccepted || ev.NewTier != target.PrevTier {
				return "ADJUDICATION_REVERT_MISMATCH", fmt.Errorf("revert event %s did not restore prior state (%v, T%d)", ev.EventID, target.PrevAccepted, target.PrevTier)
			}
		}
		seen[ev.EventID] = ev
	}
	return "", nil
}
