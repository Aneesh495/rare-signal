package manifest

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"sort"
)

type FileRecord struct {
	SHA256 string `json:"sha256"`
	Bytes  int64  `json:"bytes"`
}

type Manifest struct {
	BundleVersion   string                `json:"bundle_version"`
	Profile         string                `json:"profile"`
	CorpusRevision  string                `json:"corpus_revision"`
	RulesetVersion  string                `json:"ruleset_version"`
	Seeds           []int                 `json:"seeds"`
	WallTimeSeconds float64               `json:"wall_time_seconds"`
	GitCommit       string                `json:"git_commit"`
	CreatedAtUTC    string                `json:"created_at_utc"`
	Files           map[string]FileRecord `json:"files"`
}

func FileSHA256(path string) (string, int64, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", 0, err
	}
	defer f.Close()
	h := sha256.New()
	n, err := io.Copy(h, f)
	if err != nil {
		return "", 0, err
	}
	return hex.EncodeToString(h.Sum(nil)), n, nil
}

func VerifyDirectory(bundleDir string) (*Manifest, string, error) {
	mPath := filepath.Join(bundleDir, "manifest.json")
	raw, err := os.ReadFile(mPath)
	if err != nil {
		return nil, "MISSING_MANIFEST", fmt.Errorf("read manifest.json: %w", err)
	}
	var m Manifest
	if err := json.Unmarshal(raw, &m); err != nil {
		return nil, "CORRUPT_MANIFEST", fmt.Errorf("parse manifest.json: %w", err)
	}
	if len(m.Files) == 0 {
		return nil, "EMPTY_MANIFEST", fmt.Errorf("manifest lists zero files")
	}

	keys := make([]string, 0, len(m.Files))
	for k := range m.Files {
		keys = append(keys, k)
	}
	sort.Strings(keys)

	for _, rel := range keys {
		rec := m.Files[rel]
		full := filepath.Join(bundleDir, filepath.FromSlash(rel))
		info, err := os.Stat(full)
		if err != nil {
			return nil, "MISSING_FILE", fmt.Errorf("missing manifested file %s: %w", rel, err)
		}
		if info.Size() != rec.Bytes {
			return nil, "SIZE_MISMATCH", fmt.Errorf("size mismatch on %s: got %d want %d", rel, info.Size(), rec.Bytes)
		}
		gotHash, _, err := FileSHA256(full)
		if err != nil {
			return nil, "READ_ERROR", fmt.Errorf("hash %s: %w", rel, err)
		}
		if gotHash != rec.SHA256 {
			return nil, "MANIFEST_HASH_MISMATCH", fmt.Errorf("sha256 mismatch on %s: got %s want %s", rel, gotHash, rec.SHA256)
		}
	}
	return &m, "", nil
}

func RecomputeAndWriteManifest(bundleDir string) error {
	mPath := filepath.Join(bundleDir, "manifest.json")
	raw, err := os.ReadFile(mPath)
	if err != nil {
		return err
	}
	var m Manifest
	if err := json.Unmarshal(raw, &m); err != nil {
		return err
	}
	newFiles := make(map[string]FileRecord)
	err = filepath.Walk(bundleDir, func(path string, info os.FileInfo, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if info.IsDir() || info.Name() == "manifest.json" {
			return nil
		}
		rel, err := filepath.Rel(bundleDir, path)
		if err != nil {
			return err
		}
		h, sz, err := FileSHA256(path)
		if err != nil {
			return err
		}
		newFiles[filepath.ToSlash(rel)] = FileRecord{SHA256: h, Bytes: sz}
		return nil
	})
	if err != nil {
		return err
	}
	m.Files = newFiles
	out, err := json.MarshalIndent(&m, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(mPath, append(out, '\n'), 0644)
}
