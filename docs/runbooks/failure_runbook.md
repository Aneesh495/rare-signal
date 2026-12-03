# Rare Signal Failure & Verification Runbook

## Common Triage Commands
- Check environment toolchains (`python3`, `go`, `bun`, `dot`, Playwright):
  `make doctor`
- Run static prose hygiene gate (verifies formatting and policy rules):
  `make check-prose`
- Re-run all unit tests (Python + Go):
  `make test`
- Verify acceptance bundle and all 20 semantic negative controls:
  `PROFILE=fast make acceptance && make verify`

## Failure Modes & Resolutions

### 1. `check-prose` fails on `EM_DASH_DETECTED`
- Cause: A Unicode `\u2014` character entered a Markdown, code, diagram, or UI string file.
- Fix: Replace with commas, colons, parentheses, or ASCII `-` / `--`, then re-run `make check-prose`.

### 2. Go Verifier Reports `MANIFEST_HASH_MISMATCH` or `MISSING_FILE`
- Cause: Files in `artifacts/acceptance/` were modified manually after Python wrote `manifest.json`, or a stale artifact directory was partially overwritten.
- Fix: Run `rm -rf artifacts/acceptance && PROFILE=fast make acceptance && make verify`.

### 3. Go Verifier Rejects `UNSUPPORTED_EXTERNAL_CLAIM`
- Cause: `observations_report.json` marked `official_krillion_accuracy_status` as verified while `representative_external_count < 30`.
- Fix: Ensure synthetic or local play data never writes representative counts without true `is_representative_ground_truth=true` logs.

### 4. Playwright / Chromium Launch Failure on Headless Host
- Cause: Cached `chromium` executable missing or stale server process holding port `8765`.
- Fix: Inspect `npx playwright install --dry-run chromium` or launch `make serve PORT=8789` against a free ephemeral port during automated E2E runs.

### 5. Web Assets Not Reflected After Editing `web/src/`
- Cause: Serving stale `web/dist/` bundle.
- Fix: Run `make build` (`tsc` + `bun build` + stylesheet sync to `web/dist/styles`) before restarting `make serve`.
