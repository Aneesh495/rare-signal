package schemaaudit

import (
	"fmt"
	"strings"
	"time"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// SchemaAuditStats counts structural hygiene invariants checked across prompts and samples.
type SchemaAuditStats struct {
	UniquePromptIDs int
	UniqueSampleIDs int
	TimestampsValid int
}

// VerifyBundleSchemaHygiene validates ID uniqueness, RFC3339 timestamps, and non-empty labels.
func VerifyBundleSchemaHygiene(b *bundle.Bundle) (SchemaAuditStats, string, error) {
	stats := SchemaAuditStats{}
	seenPrompt := make(map[string]struct{}, len(b.PromptLedger))
	for _, p := range b.PromptLedger {
		if strings.TrimSpace(p.PromptID) == "" || strings.TrimSpace(p.FamilyID) == "" {
			return stats, "BLANK_PROMPT_IDENTIFIER", fmt.Errorf("prompt ledger contains blank prompt_id or family_id")
		}
		if _, dup := seenPrompt[p.PromptID]; dup {
			return stats, "DUPLICATE_PROMPT_ID", fmt.Errorf("duplicate prompt_id %q in ledger", p.PromptID)
		}
		seenPrompt[p.PromptID] = struct{}{}
		if p.CreatedAtUTC != "" {
			if _, err := time.Parse(time.RFC3339, p.CreatedAtUTC); err != nil {
				return stats, "INVALID_TIMESTAMP_FORMAT", fmt.Errorf("prompt %s has invalid RFC3339 timestamp %q", p.PromptID, p.CreatedAtUTC)
			}
			stats.TimestampsValid++
		}
	}
	stats.UniquePromptIDs = len(seenPrompt)

	seenSample := make(map[string]struct{}, len(b.Ranked.Samples))
	for _, s := range b.Ranked.Samples {
		if strings.TrimSpace(s.PromptID) == "" {
			return stats, "BLANK_SAMPLE_PROMPT_ID", fmt.Errorf("ranked sample missing prompt_id")
		}
		if _, dup := seenSample[s.PromptID]; dup {
			return stats, "DUPLICATE_RANKED_SAMPLE_ID", fmt.Errorf("duplicate ranked sample prompt_id %q", s.PromptID)
		}
		seenSample[s.PromptID] = struct{}{}
	}
	stats.UniqueSampleIDs = len(seenSample)
	return stats, "", nil
}
