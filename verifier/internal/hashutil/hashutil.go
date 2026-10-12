package hashutil

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
)

func CanonicalJSONSHA256(v any) (string, error) {
	raw, err := json.Marshal(v)
	if err != nil {
		return "", err
	}
	sum := sha256.Sum256(raw)
	return hex.EncodeToString(sum[:]), nil
}
