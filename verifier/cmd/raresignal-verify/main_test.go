package main

import (
	"os"
	"path/filepath"
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/report"
)

func TestVerifyRejectsEmptyDirectory(t *testing.T) {
	tmp := t.TempDir()
	rep := report.VerifyBundleDir(tmp)
	if rep.Passed {
		t.Fatalf("expected failure on empty directory")
	}
	if rep.FailureCode != "MISSING_MANIFEST" {
		t.Fatalf("expected MISSING_MANIFEST, got %s", rep.FailureCode)
	}
}

func TestVerifyRejectsCorruptManifest(t *testing.T) {
	tmp := t.TempDir()
	if err := os.WriteFile(filepath.Join(tmp, "manifest.json"), []byte("{not-json"), 0644); err != nil {
		t.Fatal(err)
	}
	rep := report.VerifyBundleDir(tmp)
	if rep.Passed || rep.FailureCode != "CORRUPT_MANIFEST" {
		t.Fatalf("expected CORRUPT_MANIFEST, got passed=%v code=%s", rep.Passed, rep.FailureCode)
	}
}
