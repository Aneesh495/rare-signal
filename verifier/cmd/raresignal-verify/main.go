package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"

	"github.com/Aneesh495/rare-signal/verifier/internal/negctrl"
	"github.com/Aneesh495/rare-signal/verifier/internal/report"
)

func writeJSON(path string, v any) error {
	if err := os.MkdirAll(filepath.Dir(path), 0755); err != nil {
		return err
	}
	raw, err := json.MarshalIndent(v, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, append(raw, '\n'), 0644)
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: raresignal-verify <verify-bundle|negative-controls> --bundle <dir> [--out <file>]")
		os.Exit(2)
	}
	cmd := os.Args[1]
	fs := flag.NewFlagSet(cmd, flag.ExitOnError)
	bundleDir := fs.String("bundle", "artifacts/acceptance", "Path to evidence bundle directory")
	outFile := fs.String("out", "", "Optional output JSON path")
	_ = fs.Parse(os.Args[2:])
	if fs.NArg() > 0 {
		fmt.Fprintf(os.Stderr, "%s: unexpected argument %q\n", cmd, fs.Arg(0))
		os.Exit(2)
	}

	switch cmd {
	case "verify-bundle":
		rep := report.VerifyBundleDir(*bundleDir)
		if *outFile != "" {
			if err := writeJSON(*outFile, rep); err != nil {
				fmt.Fprintf(os.Stderr, "write report: %v\n", err)
				os.Exit(1)
			}
		}
		fmt.Println(report.FormatSummary(rep))
		if !rep.Passed {
			os.Exit(1)
		}
	case "negative-controls":
		sum, err := negctrl.RunNegativeControls(*bundleDir)
		if err != nil {
			fmt.Fprintf(os.Stderr, "negative-controls error: %v\n", err)
			os.Exit(1)
		}
		if *outFile != "" {
			if err := writeJSON(*outFile, sum); err != nil {
				fmt.Fprintf(os.Stderr, "write negative controls: %v\n", err)
				os.Exit(1)
			}
		}
		fmt.Printf("Negative controls passed: %v (%d controls)\n", sum.AllPassed, sum.Total)
		for _, c := range sum.Controls {
			fmt.Printf("  - %s: expected=%s observed=%s ok=%v\n", c.Name, c.ExpectedCode, c.ObservedCode, c.RejectedAsExpected)
		}
		if !sum.AllPassed {
			os.Exit(1)
		}
	default:
		fmt.Fprintf(os.Stderr, "unknown command: %s\n", cmd)
		os.Exit(2)
	}
}
