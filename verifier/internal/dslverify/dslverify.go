package dslverify

import (
	"fmt"
	"regexp"
	"strings"
	"unicode"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

var (
	endsWithRe   = regexp.MustCompile(`(?i)\b(?:ending|ends)\s+(?:in|with)\s+(?:the\s+letters?\s+)?([a-z]{1,6})\b`)
	startsWithRe = regexp.MustCompile(`(?i)\b(?:starting|starts|beginning|begins)\s+with\s+(?:the\s+letters?\s+)?([a-z]{1,6})\b`)
)

func foldASCII(s string) string {
	var b strings.Builder
	for _, r := range strings.ToLower(s) {
		if unicode.IsLetter(r) || unicode.IsDigit(r) {
			b.WriteRune(r)
		}
	}
	return b.String()
}

func VerifyLexicalEligibility(b *bundle.Bundle) (string, error) {
	for _, sample := range b.Ranked.Samples {
		if sample.HasZeroValidAnswers || sample.Response.RecommendedAnswer == nil {
			continue
		}
		rec := sample.Response.RecommendedAnswer
		if len(rec.EvidenceAgainst) > 0 {
			continue
		}
		compact := foldASCII(rec.ExactAnswerString)
		// Strip trailing homonym tag like "(country)" if present
		if idx := strings.Index(rec.ExactAnswerString, " ("); idx > 0 {
			compact = foldASCII(rec.ExactAnswerString[:idx])
		}

		if m := endsWithRe.FindStringSubmatch(sample.Response.PromptText); len(m) == 2 {
			suf := strings.ToLower(m[1])
			if !strings.HasSuffix(compact, suf) {
				return "LEXICAL_CONSTRAINT_VIOLATION", fmt.Errorf("recommended '%s' fails ends_with '%s' for prompt '%s'", rec.ExactAnswerString, suf, sample.Response.PromptText)
			}
		}
		if m := startsWithRe.FindStringSubmatch(sample.Response.PromptText); len(m) == 2 {
			pre := strings.ToLower(m[1])
			if !strings.HasPrefix(compact, pre) {
				return "LEXICAL_CONSTRAINT_VIOLATION", fmt.Errorf("recommended '%s' fails starts_with '%s' for prompt '%s'", rec.ExactAnswerString, pre, sample.Response.PromptText)
			}
		}
	}
	return "", nil
}
