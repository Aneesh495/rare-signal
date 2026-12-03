/** Real-browser Chromium Playwright end-to-end verification across desktop & mobile viewports. */

import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { chromium } from "playwright";

const REPO_ROOT = path.resolve(import.meta.dir, "../..");
const CAPTURES_DIR = path.join(REPO_ROOT, "artifacts", "captures");
const PORT = process.env.RARE_SIGNAL_E2E_PORT || "8789";
const BASE_URL = `http://127.0.0.1:${PORT}`;

async function waitForServer(url, timeoutMs = 150000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(`${url}/api/health`);
      if (res.ok) return;
    } catch {
      // retry until server listens
    }
    await new Promise((r) => setTimeout(r, 350));
  }
  throw new Error(`Timed out waiting for server at ${url}`);
}

function startLocalServer() {
  const proc = spawn(
    "python3",
    ["-m", "rare_signal.cli", "serve", "--host", "127.0.0.1", "--port", PORT],
    {
      cwd: REPO_ROOT,
      env: { ...process.env, PYTHONPATH: path.join(REPO_ROOT, "engine") },
      stdio: ["ignore", "pipe", "pipe"],
    },
  );
  proc.stdout.on("data", (chunk) => {
    process.stdout.write(`[server] ${chunk}`);
  });
  proc.stderr.on("data", (chunk) => {
    process.stderr.write(`[server] ${chunk}`);
  });
  return proc;
}

async function assertNoHorizontalOverflow(page, label) {
  const dims = await page.evaluate(() => ({
    scrollW: document.documentElement.scrollWidth,
    innerW: window.innerWidth,
  }));
  assert.ok(
    dims.scrollW <= dims.innerW + 2,
    `${label}: horizontal overflow detected scrollWidth=${dims.scrollW} > innerWidth=${dims.innerW}`,
  );
}

async function runDesktopWorkflows(browser) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();

  const consoleErrors = [];
  const pageErrors = [];
  const serverErrors = [];
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("pageerror", (err) => pageErrors.push(String(err)));
  page.on("response", (res) => {
    if (res.status() >= 500) serverErrors.push(`${res.status()} ${res.url()}`);
  });

  await page.goto(BASE_URL, { waitUntil: "networkidle" });
  await page.waitForSelector(".rs-header");
  await page.waitForFunction(() => document.body.innerText.includes("External: unverified"));
  await assertNoHorizontalOverflow(page, "Desktop initial Challenge view");

  // 1. Help shortcut (?) and Escape dismiss
  await page.keyboard.press("?");
  await page.waitForSelector("#rs-help-backdrop");
  await page.keyboard.press("Escape");
  await page.waitForTimeout(150);
  const modalCount = await page.locator("#rs-help-backdrop").count();
  assert.equal(modalCount, 0, "Help modal should close on Escape");

  // 2. Navigate to Prompt Lab via hotkey '2'
  await page.keyboard.press("2");
  await page.waitForSelector("#lab-prompt-input");

  // Pre-flight contradiction banner verification (dispatch input event for reactive state)
  await page.fill("#lab-prompt-input", "country length_min=10 length_max=4");
  await page.waitForFunction(() => document.body.innerText.includes("INVERTED_LENGTH_RANGE"));

  // Run sample prompt (triggers recommendation automatically) + objective comparison + matrix
  await page.click('button[data-sample-prompt="Name a landlocked country in Africa ending in i"]');
  await page.waitForSelector(".rs-cert-card", { timeout: 20000 });
  await page.click("#btn-compare-objectives");
  await page.waitForFunction(() => document.body.innerText.includes("Expected Points (Risk-Adjusted)") && document.body.innerText.includes("Top-3:"));
  await page.click("#btn-run-matrix");
  await page.waitForTimeout(400);
  await page.screenshot({ path: path.join(CAPTURES_DIR, "02_prompt_lab_desktop.png"), fullPage: true });
  await assertNoHorizontalOverflow(page, "Desktop Prompt Lab view");

  // Request cancellation check using a deliberately delayed route so AbortController cancels deterministically
  let cancelInterceptActive = true;
  await page.route("**/api/recommend", async (route) => {
    if (!cancelInterceptActive) {
      await route.continue();
      return;
    }
    await new Promise((r) => setTimeout(r, 1500));
    try {
      await route.abort();
    } catch {
      // already aborted by client AbortController
    }
  });
  await page.fill("#lab-prompt-input", "Name a chemical element discovered after 1900");
  await page.click("#btn-run-recommend");
  await page.waitForSelector("#btn-cancel-recommend:not([disabled])", { timeout: 5000 });
  await page.click("#btn-cancel-recommend");
  await page.waitForFunction(() => document.body.innerText.includes("Cancelled active ranking request"), undefined, { timeout: 8000 });
  cancelInterceptActive = false;
  await page.unroute("**/api/recommend");

  // Restore clean sample query for reload persistence check
  await page.click('button[data-sample-prompt="Name a landlocked country in Africa ending in i"]');
  await page.waitForSelector(".rs-cert-card", { timeout: 20000 });
  await page.reload({ waitUntil: "networkidle" });
  await page.waitForSelector("#lab-prompt-input");
  const persistedVal = await page.inputValue("#lab-prompt-input");
  assert.ok(persistedVal.includes("landlocked country in Africa"), "Prompt Lab state must persist in localStorage");

  // 3. Dataset Checker (click nav tab) and capture a valid prompt ID
  await page.click('button[data-tab="dataset"]');
  await page.waitForSelector("#checker-candidate");
  await page.click("#btn-ds-refresh");
  await page.waitForSelector("tbody tr td.mono", { timeout: 10000 });
  const validPromptId = (await page.locator("tbody tr td.mono").first().innerText()).trim();
  await page.fill("#checker-prompt", "Name an island nation");
  await page.fill("#checker-candidate", "Ceylon");
  await page.click("#btn-run-check");
  await page.waitForFunction(() => (document.body.textContent || "").includes("DSL Valid:"), undefined, { timeout: 15000 });
  await page.screenshot({ path: path.join(CAPTURES_DIR, "03_dataset_checker_desktop.png"), fullPage: true });
  await assertNoHorizontalOverflow(page, "Desktop Dataset view");

  // 4. Timed Blind Challenge + 7 prompts + Timeout branch + Explicit Reveal
  await page.click('button[data-tab="challenge"]');
  await page.waitForSelector("#btn-start-round");
  await page.selectOption("#challenge-blind", "true");
  await page.click("#btn-start-round");
  await page.waitForSelector("#challenge-submit-form", { timeout: 15000 });

  for (let step = 0; step < 7; step++) {
    await page.waitForFunction(
      (idx) => (document.body.textContent || "").includes(`Prompt ${idx} /`),
      step + 1,
      { timeout: 15000 },
    );
    await page.waitForSelector("#btn-submit-answer:not([disabled])", { timeout: 15000 });
    if (step === 6) {
      await page.click("#btn-skip-timeout");
    } else {
      await page.fill("#challenge-answer-input", "Burundi");
      await page.waitForSelector("#btn-submit-answer:not([disabled])", { timeout: 5000 });
      await page.click("#btn-submit-answer");
    }
  }

  await page.waitForSelector("#btn-reveal-round", { timeout: 15000 });
  const blindKpiText = await page.locator(".rs-kpi-row").innerText();
  assert.ok(blindKpiText.includes("Sealed"), "Points/depth KPIs must remain Sealed prior to reveal");
  await page.click("#btn-reveal-round");
  await page.waitForFunction(() => document.body.innerText.includes("Round Complete"), undefined, { timeout: 15000 });
  await page.screenshot({ path: path.join(CAPTURES_DIR, "01_challenge_revealed_desktop.png"), fullPage: true });
  await assertNoHorizontalOverflow(page, "Desktop Challenge revealed");

  // 5. Adjudication Workbench: Curator accept -> Reviewer revert -> validation toast on empty rationale
  await page.click('button[data-tab="adjudication"]');
  await page.waitForSelector("#adjudicate-form");
  await page.selectOption("#adj-role", "curator");
  await page.waitForTimeout(100);
  await page.fill("#adj-prompt-id", validPromptId);
  await page.fill("#adj-canonical-id", "country:burundi");
  await page.selectOption("#adj-action", "accept");
  await page.fill("#adj-rationale", "E2E automated verification override");
  await page.click("#btn-apply-adjudication");
  await page.waitForFunction(() => document.body.innerText.includes("E2E automated verification override"), undefined, { timeout: 10000 });

  // Switch role to reviewer so revert succeeds
  await page.selectOption("#adj-role", "reviewer");
  await page.waitForTimeout(100);
  const revertBtn = page.locator("button[data-revert-event]").first();
  await revertBtn.click();
  await page.waitForFunction(() => (document.body.textContent || "").includes("reverted"), undefined, { timeout: 10000 });
  await page.screenshot({ path: path.join(CAPTURES_DIR, "04_adjudication_desktop.png"), fullPage: true });
  await assertNoHorizontalOverflow(page, "Desktop Adjudication view");

  // Trigger validation error gracefully without crash
  await page.fill("#adj-rationale", "");
  await page.click("#btn-apply-adjudication");
  await page.waitForTimeout(300);

  // 6. Study Inspector: load eval study, SVG charts, seed ablation table, tournament
  await page.click('button[data-tab="study"]');
  await page.waitForSelector("#btn-load-eval");
  await page.click("#btn-load-eval");
  await page.waitForFunction(() => (document.body.textContent || "").includes("Paired Model Lift"), undefined, { timeout: 140000 });
  await page.click("#btn-run-tournament");
  await page.waitForFunction(() => (document.body.textContent || "").includes("Head-to-Head Strategy Tournament") && !document.body.innerText.includes("Running..."), undefined, { timeout: 90000 });
  const svgCount = await page.locator("main svg").count();
  assert.ok(svgCount >= 5, `Expected multiple rendered SVG charts in Study view, got ${svgCount}`);
  await page.screenshot({ path: path.join(CAPTURES_DIR, "05_study_inspector_desktop.png"), fullPage: true });
  await assertNoHorizontalOverflow(page, "Desktop Study Inspector view");

  assert.equal(pageErrors.length, 0, `Uncaught page errors: ${pageErrors.join("; ")}`);
  assert.equal(serverErrors.length, 0, `HTTP 5xx errors: ${serverErrors.join("; ")}`);
  // Ignore expected 4xx from deliberate validation test while rejecting console crashes
  const unexpectedConsole = consoleErrors.filter((msg) => !msg.includes("400") && !msg.includes("422"));
  assert.equal(unexpectedConsole.length, 0, `Unexpected console errors: ${unexpectedConsole.join("; ")}`);

  await context.close();
}

async function runMobileWorkflows(browser) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await context.newPage();
  const pageErrors = [];
  page.on("pageerror", (err) => pageErrors.push(String(err)));

  await page.goto(BASE_URL, { waitUntil: "networkidle" });
  await page.waitForSelector(".rs-header");
  await assertNoHorizontalOverflow(page, "Mobile Challenge view");
  await page.screenshot({ path: path.join(CAPTURES_DIR, "06_mobile_challenge_390.png"), fullPage: true });

  await page.click('button[data-tab="prompt_lab"]');
  await page.waitForSelector("#lab-prompt-input");
  await assertNoHorizontalOverflow(page, "Mobile Prompt Lab view");
  await page.screenshot({ path: path.join(CAPTURES_DIR, "07_mobile_prompt_lab_390.png"), fullPage: true });

  await page.click('button[data-tab="study"]');
  await page.waitForSelector(".rs-panel");
  await assertNoHorizontalOverflow(page, "Mobile Study view");

  assert.equal(pageErrors.length, 0, `Mobile uncaught page errors: ${pageErrors.join("; ")}`);
  await context.close();
}

async function main() {
  for (const key of ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]) {
    delete process.env[key];
  }
  process.env.NO_PROXY = "127.0.0.1,localhost";
  fs.mkdirSync(CAPTURES_DIR, { recursive: true });
  const useExternalServer = process.env.RARE_SIGNAL_NO_SPAWN === "1";
  const serverProc = useExternalServer ? null : startLocalServer();
  let browser = null;

  try {
    await waitForServer(BASE_URL, 120000);
    browser = await chromium.launch({ headless: true, args: ["--no-proxy-server"] });
    await runDesktopWorkflows(browser);
    await runMobileWorkflows(browser);
    console.log("Playwright E2E desktop (1280x800) and mobile (390x844) checks passed cleanly.");
  } finally {
    if (browser) await browser.close();
    if (serverProc && !serverProc.killed) {
      serverProc.kill("SIGTERM");
    }
  }
}

await main();
