package hashaudit

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestAuditManifestSafety(t *testing.T) {
	dir := t.TempDir()
	hex64 := strings.Repeat("a", 64)
	good := `{"files":{"corpus_report.json":{"sha256":"` + hex64 + `","bytes":42}}}`
	if err := os.WriteFile(filepath.Join(dir, "manifest.json"), []byte(good), 0644); err != nil {
		t.Fatal(err)
	}
	cnt, code, err := AuditManifestSafety(dir)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if cnt != 1 {
		t.Fatalf("expected count=1, got %d", cnt)
	}

	bad := `{"files":{"../etc/passwd":{"sha256":"` + hex64 + `","bytes":42}}}`
	if err := os.WriteFile(filepath.Join(dir, "manifest.json"), []byte(bad), 0644); err != nil {
		t.Fatal(err)
	}
	_, code, err = AuditManifestSafety(dir)
	if err == nil || code != "MANIFEST_PATH_TRAVERSAL" {
		t.Fatalf("expected MANIFEST_PATH_TRAVERSAL, got %s: %v", code, err)
	}
}
