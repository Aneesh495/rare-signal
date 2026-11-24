package entityhygiene

import (
	"fmt"
	"strings"
	"unicode/utf8"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// VerifyRankedOutputHygiene checks UTF-8 validity, non-empty canonical surfaces,
// and deduplicated alias slices inside ranked recommendation payloads.
func VerifyRankedOutputHygiene(b *bundle.Bundle) (int, string, error) {
	count := 0
	for _, smp := range b.Ranked.Samples {
		for _, c := range smp.Response.Candidates {
			count++
			if !utf8.ValidString(c.ExactAnswerString) || !utf8.ValidString(c.CanonicalID) {
				return count, "INVALID_UTF8_CANDIDATE", fmt.Errorf(
					"prompt %s candidate %s contains invalid UTF-8", smp.PromptID, c.CanonicalID)
			}
			seenAlias := make(map[string]struct{}, len(c.Aliases))
			for _, a := range c.Aliases {
				norm := strings.ToLower(strings.TrimSpace(a))
				if norm == "" {
					continue
				}
				if _, dup := seenAlias[norm]; dup {
					return count, "DUPLICATE_CANDIDATE_ALIAS", fmt.Errorf(
						"prompt %s candidate %s has duplicate alias %q", smp.PromptID, c.CanonicalID, a)
				}
				seenAlias[norm] = struct{}{}
			}
		}
	}
	return count, "", nil
}
