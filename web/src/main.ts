/** Main Rare Signal TypeScript web application entrypoint and event orchestrator. */

import { ApiError, RareSignalApiClient } from "./api/client";
import { renderEntityInspectorModal } from "./components/entityInspectorModal";
import { renderKeyboardHelpModal } from "./components/keyboardHelpModal";
import { renderNavHeader } from "./components/navHeader";
import { downloadJsonArtifact } from "./components/roundExportPanel";
import { StateStore } from "./state/store";
import type {
  ActiveTab,
  AdjudicationAction,
  AdjudicationRole,
  ObjectiveMode,
} from "./types/domain";
import { onClick, onClickAll, qs } from "./utils/dom";
import { escapeHtml } from "./utils/format";
import { registerGlobalKeyboardShortcuts } from "./utils/keyboard";
import { renderAdjudicationView } from "./views/adjudicationView";
import { renderChallengeView } from "./views/challengeView";
import { renderDatasetEditorView } from "./views/datasetEditorView";
import { renderPromptLabView } from "./views/promptLabView";
import { renderStudyInspectorView } from "./views/studyInspectorView";

const api = new RareSignalApiClient();
const store = new StateStore();
let roundTimerInterval: number | null = null;
let acDebounceTimer: number | null = null;

function showToast(kind: "info" | "error", text: string): void {
  store.set({ toast: { kind, text } });
  window.setTimeout(() => {
    const curr = store.get().toast;
    if (curr && curr.text === text) {
      store.set({ toast: null });
    }
  }, 4500);
}

function stopRoundTimer(): void {
  if (roundTimerInterval !== null) {
    window.clearInterval(roundTimerInterval);
    roundTimerInterval = null;
  }
}

function startRoundTimer(): void {
  stopRoundTimer();
  roundTimerInterval = window.setInterval(() => {
    const st = store.get();
    if (!st.activeRound || st.roundPromptIdx >= st.activeRound.prompts.length) {
      stopRoundTimer();
      return;
    }
    const next = Math.min(st.activeRound.timer_limit_seconds + 1.0, st.roundElapsedSeconds + 0.25);
    store.set({ roundElapsedSeconds: next });
  }, 250);
}

async function refreshOverview(): Promise<void> {
  try {
    const overview = await api.getOverview();
    store.set({ overview });
  } catch (err) {
    showToast("error", err instanceof Error ? err.message : "Failed to load overview");
  }
}

async function refreshDatasetPrompts(): Promise<void> {
  const st = store.get();
  try {
    const res = await api.listDatasetPrompts({
      category: st.datasetCategory,
      split: st.datasetSplit,
      q: st.datasetSearch,
      limit: 40,
    });
    store.set({ datasetRows: res.prompts });
  } catch (err) {
    showToast("error", err instanceof Error ? err.message : "Failed to load dataset prompts");
  }
}

async function refreshAdjudicationAndObs(): Promise<void> {
  try {
    const [evRes, obsRes] = await Promise.all([
      api.listAdjudicationEvents(),
      api.listObservations(),
    ]);
    const st = store.get();
    store.set({
      adjudicationEvents: evRes.events,
      externalObservations: obsRes.external_observations,
      overview: st.overview ? { ...st.overview, observations: obsRes.summary } : st.overview,
    });
  } catch (err) {
    showToast("error", err instanceof Error ? err.message : "Failed to refresh ledger");
  }
}

async function runRecommendation(): Promise<void> {
  const st = store.get();
  if (!st.labPrompt.trim()) {
    showToast("error", "Enter a prompt before ranking.");
    return;
  }
  store.set({ labLoading: true });
  try {
    const resp = await api.recommend({
      prompt_text: st.labPrompt,
      objective: st.labObjective,
      risk_aversion: st.labRiskAversion,
      min_p_accepted: st.labMinPAccepted,
      time_budget_ms: st.labTimeBudgetMs,
      model_name: st.labModel,
      cohort_name: "general_trivia_2026",
      use_cache: st.labUseCache,
    });
    store.set({ labResponse: resp, labLoading: false });
  } catch (err) {
    store.set({ labLoading: false });
    if ((err instanceof ApiError && err.status === 499) || (err instanceof DOMException && err.name === "AbortError")) {
      return;
    }
    showToast("error", err instanceof Error ? err.message : "Ranking request failed");
  }
}

async function submitChallengeAnswer(forcedElapsed?: number): Promise<void> {
  const st = store.get();
  const rnd = st.activeRound;
  if (!rnd || st.roundPromptIdx >= rnd.prompts.length || st.challengeBusy) return;
  const prompt = rnd.prompts[st.roundPromptIdx];
  const elapsed = forcedElapsed ?? st.roundElapsedSeconds;
  store.set({ challengeBusy: true });
  try {
    const sub = await api.submitAnswer({
      round_id: rnd.round_id,
      prompt_id: prompt.prompt_id,
      answer_text: st.roundAnswerDraft,
      elapsed_seconds: elapsed,
    });
    const updatedPrompts = rnd.prompts.map((p, idx) =>
      idx === st.roundPromptIdx
        ? {
            ...p,
            decision_timestamp_utc: sub.decision_timestamp_utc,
            labels_revealed: sub.labels_revealed,
          }
        : p,
    );
    const nextIdx = st.roundPromptIdx + 1;
    const updatedRound = { ...rnd, prompts: updatedPrompts };
    if (nextIdx >= rnd.prompts.length) {
      stopRoundTimer();
    }
    store.set({
      activeRound: updatedRound,
      roundPromptIdx: nextIdx,
      roundAnswerDraft: "",
      roundElapsedSeconds: 0,
      autocompleteItems: [],
      challengeBusy: false,
    });
  } catch (err) {
    store.set({ challengeBusy: false });
    showToast("error", err instanceof Error ? err.message : "Submission failed");
  }
}

function bindEvents(root: HTMLElement): void {
  onClick(root, "#btn-open-help", () => store.set({ helpOpen: true }));
  onClick(root, "#btn-close-help", () => store.set({ helpOpen: false }));
  onClick(root, "#btn-close-entity-modal", () => store.set({ inspectedEntity: null }));
  onClickAll(root, "[data-inspect-entity]", async (el) => {
    const cid = el.getAttribute("data-inspect-entity") ?? "";
    if (!cid) return;
    try {
      const res = await api.getEntity(cid);
      store.set({ inspectedEntity: res.entity });
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Failed to inspect entity");
    }
  });
  onClick(root, "#btn-export-round-json", () => {
    const rnd = store.get().activeRound;
    if (rnd) {
      downloadJsonArtifact(`rare-signal-${rnd.round_id}.json`, rnd);
      showToast("info", `Exported ${rnd.round_id}.json`);
    }
  });

  onClickAll(root, "[data-tab]", (el) => {
    const tab = el.getAttribute("data-tab") as ActiveTab | null;
    if (!tab) return;
    store.set({ activeTab: tab });
    if (tab === "dataset" && store.get().datasetRows.length === 0) {
      void refreshDatasetPrompts();
    } else if (tab === "adjudication") {
      void refreshAdjudicationAndObs();
    }
  });

  // Challenge view bindings
  const catSel = qs<HTMLSelectElement>(root, "#challenge-cat");
  catSel?.addEventListener("change", () => store.set({ roundCategory: catSel.value }));

  const blindSel = qs<HTMLSelectElement>(root, "#challenge-blind");
  blindSel?.addEventListener("change", () =>
    store.set({ roundBlindMode: blindSel.value === "true" }),
  );

  onClick(root, "#btn-start-round", async () => {
    const st = store.get();
    store.set({ challengeBusy: true });
    try {
      const rnd = await api.startGame({
        num_prompts: 7,
        category: st.roundCategory,
        blind_mode: st.roundBlindMode,
      });
      store.set({
        activeRound: rnd,
        roundPromptIdx: 0,
        roundAnswerDraft: "",
        roundElapsedSeconds: 0,
        autocompleteItems: [],
        challengeBusy: false,
      });
      startRoundTimer();
    } catch (err) {
      store.set({ challengeBusy: false });
      showToast("error", err instanceof Error ? err.message : "Unable to start round");
    }
  });

  const ansInput = qs<HTMLInputElement>(root, "#challenge-answer-input");
  if (ansInput) {
    ansInput.focus();
    ansInput.setSelectionRange(ansInput.value.length, ansInput.value.length);
    ansInput.addEventListener("input", () => {
      const val = ansInput.value;
      store.set({ roundAnswerDraft: val });
      if (acDebounceTimer !== null) window.clearTimeout(acDebounceTimer);
      if (val.trim().length >= 2) {
        acDebounceTimer = window.setTimeout(async () => {
          try {
            const ac = await api.autocomplete(val.trim());
            store.set({ autocompleteItems: ac.suggestions });
          } catch {
            // Ignore aborted autocomplete
          }
        }, 120);
      } else {
        store.set({ autocompleteItems: [] });
      }
    });
    ansInput.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") {
        store.set({ roundAnswerDraft: "", autocompleteItems: [] });
      }
    });
  }

  onClickAll(root, "[data-ac-surface]", (el) => {
    const surf = el.getAttribute("data-ac-surface") ?? "";
    store.set({ roundAnswerDraft: surf, autocompleteItems: [] });
  });

  const challengeForm = qs<HTMLFormElement>(root, "#challenge-submit-form");
  challengeForm?.addEventListener("submit", (ev) => {
    ev.preventDefault();
    void submitChallengeAnswer();
  });

  onClick(root, "#btn-skip-timeout", () => {
    void submitChallengeAnswer(26.5);
  });

  onClick(root, "#btn-reveal-round", async () => {
    const rnd = store.get().activeRound;
    if (!rnd) return;
    try {
      const revealed = await api.revealGame(rnd.round_id);
      store.set({ activeRound: revealed });
      void refreshOverview();
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Reveal failed");
    }
  });

  onClick(root, "#btn-new-round-reset", () => {
    stopRoundTimer();
    store.set({
      activeRound: null,
      roundPromptIdx: 0,
      roundAnswerDraft: "",
      roundElapsedSeconds: 0,
      autocompleteItems: [],
    });
  });

  onClickAll(root, "[data-appeal-prompt]", (el) => {
    const pid = el.getAttribute("data-appeal-prompt") ?? "";
    const cid = el.getAttribute("data-appeal-cid") ?? "";
    store.set({
      activeTab: "adjudication",
      adjPromptId: pid,
      adjCanonicalId: cid,
    });
    void refreshAdjudicationAndObs();
  });

  // Prompt Lab bindings
  onClickAll(root, "[data-sample-prompt]", (el) => {
    const text = el.getAttribute("data-sample-prompt") ?? "";
    store.set({ labPrompt: text });
    void runRecommendation();
  });

  onClickAll(root, "[data-dsl-preset]", (el) => {
    const query = el.getAttribute("data-dsl-preset") ?? "";
    store.set({ labPrompt: query });
    void runRecommendation();
  });

  const labInput = qs<HTMLInputElement>(root, "#lab-prompt-input");
  labInput?.addEventListener("input", () => store.set({ labPrompt: labInput.value }));

  const labObj = qs<HTMLSelectElement>(root, "#lab-objective");
  labObj?.addEventListener("change", () =>
    store.set({ labObjective: labObj.value as ObjectiveMode }),
  );

  const labModel = qs<HTMLSelectElement>(root, "#lab-model");
  labModel?.addEventListener("change", () => store.set({ labModel: labModel.value }));

  const labRisk = qs<HTMLInputElement>(root, "#lab-risk");
  labRisk?.addEventListener("input", () =>
    store.set({ labRiskAversion: parseFloat(labRisk.value) }),
  );

  const labMinP = qs<HTMLInputElement>(root, "#lab-minp");
  labMinP?.addEventListener("input", () =>
    store.set({ labMinPAccepted: parseFloat(labMinP.value) }),
  );

  const labBudget = qs<HTMLInputElement>(root, "#lab-budget");
  labBudget?.addEventListener("input", () =>
    store.set({ labTimeBudgetMs: Math.max(1, parseFloat(labBudget.value || "180")) }),
  );

  const labCache = qs<HTMLInputElement>(root, "#lab-use-cache");
  labCache?.addEventListener("change", () => store.set({ labUseCache: labCache.checked }));

  const labForm = qs<HTMLFormElement>(root, "#lab-form");
  labForm?.addEventListener("submit", (ev) => {
    ev.preventDefault();
    void runRecommendation();
  });

  onClick(root, "#btn-cancel-recommend", () => {
    api.cancelChannel("recommend");
    store.set({ labLoading: false });
    showToast("info", "Cancelled active ranking request.");
  });

  onClick(root, "#btn-compare-objectives", async () => {
    const st = store.get();
    try {
      const cmp = await api.compareObjectives({
        prompt_text: st.labPrompt,
        model_name: st.labModel,
        cohort_name: "general_trivia_2026",
      });
      store.set({ labCompareData: cmp });
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Comparison failed");
    }
  });

  onClick(root, "#btn-run-matrix", async () => {
    const st = store.get();
    try {
      const res = await api.getConstraintMatrix({ prompt_text: st.labPrompt });
      store.set({ labMatrixRows: res.matrix });
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Matrix check failed");
    }
  });

  // Dataset Checker & Editor bindings
  const chkPrompt = qs<HTMLInputElement>(root, "#checker-prompt");
  chkPrompt?.addEventListener("input", () => store.set({ checkerPrompt: chkPrompt.value }));

  const chkCand = qs<HTMLInputElement>(root, "#checker-candidate");
  chkCand?.addEventListener("input", () => store.set({ checkerCandidate: chkCand.value }));

  const chkForm = qs<HTMLFormElement>(root, "#checker-form");
  chkForm?.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const st = store.get();
    try {
      const res = await api.checkDataset({
        prompt_text: st.checkerPrompt,
        candidate_text: st.checkerCandidate,
      });
      store.set({ checkerResult: res });
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Eligibility check failed");
    }
  });

  const impForm = qs<HTMLFormElement>(root, "#import-prompt-form");
  impForm?.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const pt = qs<HTMLInputElement>(root, "#import-prompt-text")?.value ?? "";
    const cat = qs<HTMLSelectElement>(root, "#import-prompt-cat")?.value ?? "Geography";
    try {
      const res = await api.importPrompt({ prompt_text: pt, category: cat });
      showToast("info", `Imported prompt ${res.imported_prompt_id} (${res.eligible_count} valid answers)`);
      void refreshDatasetPrompts();
      void refreshOverview();
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Import failed");
    }
  });

  const dsCat = qs<HTMLSelectElement>(root, "#ds-cat-filter");
  dsCat?.addEventListener("change", () => {
    store.set({ datasetCategory: dsCat.value });
    void refreshDatasetPrompts();
  });
  const dsSplit = qs<HTMLSelectElement>(root, "#ds-split-filter");
  dsSplit?.addEventListener("change", () => {
    store.set({ datasetSplit: dsSplit.value });
    void refreshDatasetPrompts();
  });
  const dsSearch = qs<HTMLInputElement>(root, "#ds-search-input");
  dsSearch?.addEventListener("input", () => store.set({ datasetSearch: dsSearch.value }));
  onClick(root, "#btn-ds-refresh", () => void refreshDatasetPrompts());

  const disInput = qs<HTMLInputElement>(root, "#input-disambiguate-surface");
  disInput?.addEventListener("input", () => store.set({ disambiguateQuery: disInput.value }));
  onClick(root, "#btn-disambiguate", async () => {
    const q = store.get().disambiguateQuery.trim();
    if (!q) {
      showToast("error", "Enter an entity or alias surface to trace.");
      return;
    }
    try {
      const res = await api.disambiguateSurface(q);
      store.set({ disambiguateResult: res });
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Disambiguation lookup failed");
    }
  });

  // Adjudication & Observations bindings
  const adjRoleSel = qs<HTMLSelectElement>(root, "#adj-role");
  adjRoleSel?.addEventListener("change", () =>
    store.set({ adjRole: adjRoleSel.value as AdjudicationRole }),
  );
  const adjForm = qs<HTMLFormElement>(root, "#adjudicate-form");
  adjForm?.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const promptId = qs<HTMLInputElement>(root, "#adj-prompt-id")?.value.trim() ?? "";
    const canonicalId = qs<HTMLInputElement>(root, "#adj-canonical-id")?.value.trim() ?? "";
    const role = (qs<HTMLSelectElement>(root, "#adj-role")?.value ?? "curator") as AdjudicationRole;
    const action = (qs<HTMLSelectElement>(root, "#adj-action")?.value ?? "override_tier") as AdjudicationAction;
    const tierVal = parseInt(qs<HTMLInputElement>(root, "#adj-tier")?.value ?? "5", 10);
    const rationale = qs<HTMLInputElement>(root, "#adj-rationale")?.value.trim() ?? "";
    try {
      const res = await api.adjudicate({
        round_id: store.get().activeRound?.round_id ?? null,
        prompt_id: promptId,
        canonical_id: canonicalId,
        actor_role: role,
        actor_id: `ui-${role}`,
        action,
        rationale,
        new_tier: action === "override_tier" || action === "accept" ? tierVal : null,
      });
      showToast("info", `Recorded adjudication ${res.event.event_id}`);
      void refreshAdjudicationAndObs();
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Adjudication failed");
    }
  });

  onClickAll(root, "[data-revert-event]", async (el) => {
    const eid = el.getAttribute("data-revert-event") ?? "";
    const pid = el.getAttribute("data-revert-prompt") ?? "";
    const cid = el.getAttribute("data-revert-cid") ?? "";
    try {
      await api.adjudicate({
        round_id: store.get().activeRound?.round_id ?? null,
        prompt_id: pid,
        canonical_id: cid,
        actor_role: "auditor",
        actor_id: "ui-auditor",
        action: "revert",
        rationale: `Reverted event ${eid} from UI workbench`,
        target_revert_event_id: eid,
      });
      showToast("info", `Reverted ${eid}`);
      void refreshAdjudicationAndObs();
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Revert failed");
    }
  });

  onClick(root, "#btn-refresh-events", () => void refreshAdjudicationAndObs());

  const obsForm = qs<HTMLFormElement>(root, "#observation-form");
  obsForm?.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const pt = qs<HTMLInputElement>(root, "#obs-prompt")?.value.trim() ?? "";
    const ans = qs<HTMLInputElement>(root, "#obs-answer")?.value.trim() ?? "";
    const tierRaw = qs<HTMLInputElement>(root, "#obs-tier")?.value.trim() ?? "";
    const note = qs<HTMLInputElement>(root, "#obs-note")?.value.trim() ?? "";
    try {
      await api.addObservation({
        prompt_text: pt,
        submitted_answer: ans,
        observed_tier: tierRaw ? parseInt(tierRaw, 10) : null,
        provenance_note: note,
      });
      showToast("info", "Logged external observation (official accuracy remains separated)");
      void refreshAdjudicationAndObs();
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Observation log failed");
    }
  });

  // Model & Study Inspector bindings
  onClick(root, "#btn-load-eval", async () => {
    store.set({ evalLoading: true });
    try {
      const summary = await api.getEvalSummary();
      store.set({ evalSummary: summary, evalLoading: false });
    } catch (err) {
      store.set({ evalLoading: false });
      showToast("error", err instanceof Error ? err.message : "Evaluation failed");
    }
  });

  onClick(root, "#btn-run-tournament", async () => {
    store.set({ tournamentLoading: true });
    try {
      const res = await api.runTournament();
      store.set({ tournamentStandings: res.standings, tournamentLoading: false });
    } catch (err) {
      store.set({ tournamentLoading: false });
      showToast("error", err instanceof Error ? err.message : "Tournament failed");
    }
  });

  onClick(root, "#btn-refresh-telemetry", async () => {
    try {
      const res = await api.getTelemetry();
      store.set({ telemetryRoutes: res.routes });
    } catch (err) {
      showToast("error", err instanceof Error ? err.message : "Telemetry fetch failed");
    }
  });
}

let lastStructuralKey = "";

function renderApp(): void {
  const root = document.getElementById("app-root");
  if (!root) return;
  const st = store.get();

  let mainHtml = "";
  if (st.activeTab === "challenge") {
    mainHtml = renderChallengeView(st);
  } else if (st.activeTab === "prompt_lab") {
    mainHtml = renderPromptLabView(st);
  } else if (st.activeTab === "dataset") {
    mainHtml = renderDatasetEditorView(st);
  } else if (st.activeTab === "adjudication") {
    mainHtml = renderAdjudicationView(st);
  } else {
    mainHtml = renderStudyInspectorView(st);
  }

  const toastHtml = st.toast
    ? `<div class="rs-toast ${st.toast.kind === "error" ? "rs-toast-error" : ""}" role="status">${escapeHtml(st.toast.text)}</div>`
    : "";

  const structuralKey = [
    st.activeTab,
    st.activeRound?.round_id ?? "",
    st.roundPromptIdx,
    st.activeRound?.completed ? "1" : "0",
    st.challengeBusy ? "1" : "0",
    st.autocompleteItems.length,
    st.toast?.text ?? "",
    st.helpOpen ? "1" : "0",
    st.inspectedEntity?.canonical_id ?? "",
  ].join("|");

  // Preserve active input focus cleanly only on pure 250ms timer ticks
  const activeEl = document.activeElement;
  const isTypingChallenge =
    activeEl instanceof HTMLInputElement &&
    activeEl.id === "challenge-answer-input" &&
    structuralKey === lastStructuralKey;

  if (isTypingChallenge) {
    const badge = qs<HTMLElement>(root, "#challenge-timer-badge");
    const fill = qs<HTMLElement>(root, ".rs-timer-fill");
    if (badge && fill && st.activeRound) {
      const rem = Math.max(0, st.activeRound.timer_limit_seconds - st.roundElapsedSeconds);
      const pctW = Math.max(0, Math.min(100, (rem / st.activeRound.timer_limit_seconds) * 100));
      badge.textContent = `${rem.toFixed(1)}s left`;
      fill.style.width = `${pctW.toFixed(1)}%`;
      return;
    }
  }

  lastStructuralKey = structuralKey;
  root.innerHTML = `
    ${renderNavHeader(st.activeTab, st.overview)}
    <main class="rs-main">${mainHtml}</main>
    ${renderKeyboardHelpModal(st.helpOpen)}
    ${renderEntityInspectorModal(st.inspectedEntity)}
    ${toastHtml}
  `;
  bindEvents(root);
}

registerGlobalKeyboardShortcuts({
  onSelectTab: (tab) => {
    store.set({ activeTab: tab });
    if (tab === "dataset" && store.get().datasetRows.length === 0) {
      void refreshDatasetPrompts();
    } else if (tab === "adjudication") {
      void refreshAdjudicationAndObs();
    }
  },
  onFocusPrompt: () => {
    const inp =
      document.querySelector<HTMLInputElement>("#challenge-answer-input") ??
      document.querySelector<HTMLInputElement>("#lab-prompt-input") ??
      document.querySelector<HTMLInputElement>("#ds-search-input");
    inp?.focus();
  },
  onToggleHelp: () => store.set({ helpOpen: !store.get().helpOpen }),
  onCloseHelp: () => {
    if (store.get().helpOpen) store.set({ helpOpen: false });
  },
});

store.subscribe(() => renderApp());
window.addEventListener("hashchange", () => {
  const hash = window.location.hash.replace("#", "") as ActiveTab;
  if (hash && hash !== store.get().activeTab) {
    store.set({ activeTab: hash });
  }
});

renderApp();
void refreshOverview();
