package hashaudit

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

type fileRecord struct {
	SHA256 string `json:"sha256"`
	Bytes  int64  `json:"bytes"`
}

type rawManifest struct {
	Files map[string]fileRecord `json:"files"`
}

func isLowerHex64(s string) bool {
	if len(s) != 64 {
		return false
	}
	for i := 0; i < len(s); i++ {
		c := s[i]
		isHex := (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f')
		if !isHex {
			return false
		}
	}
	return true
}

// AuditManifestSafety checks relative path safety (forbidding path traversal) and
// canonical lowercase 64-character SHA-256 hex digest formatting across manifest entries.
func AuditManifestSafety(bundleDir string) (int, string, error) {
	raw, err := os.ReadFile(filepath.Join(bundleDir, "manifest.json"))
	if err != nil {
		return 0, "MISSING_MANIFEST", err
	}
	var m rawManifest
	if err := json.Unmarshal(raw, &m); err != nil {
		return 0, "CORRUPT_MANIFEST", err
	}
	for relPath, rec := range m.Files {
		cleaned := filepath.Clean(relPath)
		if filepath.IsAbs(relPath) || strings.HasPrefix(cleaned, "..") || strings.Contains(relPath, "..") {
			return 0, "MANIFEST_PATH_TRAVERSAL", fmt.Errorf(
				"manifest rel_path %q escapes bundle root", relPath)
		}
		if !isLowerHex64(rec.SHA256) {
			return 0, "INVALID_SHA256_FORMAT", fmt.Errorf(
				"manifest entry %q has malformed sha256 %q", relPath, rec.SHA256)
		}
		if rec.Bytes <= 0 {
			return 0, "ZERO_BYTE_MANIFEST_ENTRY", fmt.Errorf(
				"manifest entry %q declares non-positive bytes=%d", relPath, rec.Bytes)
		}
	}
	return len(m.Files), "", nil
}
