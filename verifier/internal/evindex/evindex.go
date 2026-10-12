package evindex

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
)

type RequirementItem struct {
	ID             string   `json:"id"`
	Description    string   `json:"description"`
	Implementation []string `json:"implementation"`
	Tests          []string `json:"tests"`
	RawEvidence    []string `json:"raw_evidence"`
	Outcome        string   `json:"outcome"`
	Status         string   `json:"status"`
}

type EvidenceIndex struct {
	GeneratedAtUTC string            `json:"generated_at_utc"`
	Profile        string            `json:"profile"`
	Requirements   []RequirementItem `json:"requirements"`
}

var allowedStatus = map[string]bool{
	"passed":     true,
	"failed":     true,
	"blocked":    true,
	"unverified": true,
}

func VerifyEvidenceIndex(bundleDir string) (string, error) {
	raw, err := os.ReadFile(filepath.Join(bundleDir, "evidence_index.json"))
	if err != nil {
		return "MISSING_EVIDENCE_INDEX", err
	}
	var idx EvidenceIndex
	if err := json.Unmarshal(raw, &idx); err != nil {
		return "CORRUPT_EVIDENCE_INDEX", err
	}
	if len(idx.Requirements) < 4 {
		return "INCOMPLETE_EVIDENCE_INDEX", fmt.Errorf("only %d requirements indexed (< 4)", len(idx.Requirements))
	}
	for _, req := range idx.Requirements {
		if !allowedStatus[req.Status] {
			return "INVALID_REQUIREMENT_STATUS", fmt.Errorf("requirement %s has invalid status '%s'", req.ID, req.Status)
		}
		if req.Status == "failed" {
			return "REQUIREMENT_FAILED", fmt.Errorf("requirement %s reported status=failed (%s)", req.ID, req.Outcome)
		}
		if len(req.RawEvidence) == 0 {
			return "MISSING_RAW_EVIDENCE_REF", fmt.Errorf("requirement %s lists zero raw_evidence files", req.ID)
		}
		for _, rel := range req.RawEvidence {
			full := filepath.Join(bundleDir, filepath.FromSlash(rel))
			info, err := os.Stat(full)
			if err != nil || info.Size() == 0 {
				return "MISSING_RAW_EVIDENCE_FILE", fmt.Errorf("requirement %s raw evidence '%s' missing or empty", req.ID, rel)
			}
		}
	}
	return "", nil
}
