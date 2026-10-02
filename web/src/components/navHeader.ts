/** Persistent sticky navigation header and corpus/observation telemetry strip. */

import type { ActiveTab } from "../types/domain";
import type { OverviewResponseDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

const TABS: Array<{ id: ActiveTab; label: string }> = [
  { id: "challenge", label: "Timed Challenge" },
  { id: "prompt_lab", label: "Prompt Lab" },
  { id: "dataset", label: "Dataset & Checker" },
  { id: "adjudication", label: "Adjudication" },
  { id: "study", label: "Model & Study" },
];

export function renderNavHeader(activeTab: ActiveTab, overview: OverviewResponseDTO | null): string {
  const buttons = TABS.map(
    (t) => `
      <button
        type="button"
        class="rs-nav-btn"
        role="tab"
        data-tab="${t.id}"
        aria-selected="${activeTab === t.id ? "true" : "false"}"
      >${escapeHtml(t.label)}</button>
    `,
  ).join("");

  const corpusBadge = overview
    ? `<span class="rs-badge rs-badge-ok mono">${overview.corpus.prompt_count} prompts / ${overview.corpus.category_count} cats</span>`
    : `<span class="rs-badge">connecting...</span>`;

  const extStatus = overview?.observations.official_krillion_accuracy_status ?? "unverified";
  const extBadge = `<span class="rs-badge rs-badge-warn" title="External krillion.io accuracy status">External: ${escapeHtml(extStatus)}</span>`;

  return `
    <header class="rs-header">
      <div class="rs-brand">
        <div class="rs-brand-mark" aria-hidden="true">RS</div>
        <div>
          <h1 class="rs-brand-title">Rare Signal</h1>
          <p class="rs-brand-sub">Calibrated Rarity Trivia Engine &amp; Offline Research Game</p>
        </div>
      </div>
      <nav class="rs-nav" role="tablist" aria-label="Rare Signal Workspaces">
        ${buttons}
      </nav>
      <div class="rs-status-strip">
        ${corpusBadge}
        ${extBadge}
        <button id="btn-open-help" type="button" class="rs-btn" title="Keyboard shortcuts and rules (?)" aria-label="Help">?</button>
      </div>
    </header>
  `;
}
