/** Curated Dataset Checker, Corpus Browser, and Custom Prompt Pack Editor. */

import { renderAliasCollisionPanel } from "../components/aliasCollisionPanel";
import { renderCorpusOverviewStrip } from "../components/corpusOverviewStrip";
import type { AppState } from "../state/store";
import { escapeHtml } from "../utils/format";

export function renderDatasetEditorView(state: AppState): string {
  const categories = ["All", ...(state.overview?.corpus.categories ?? [])];
  const catOpts = categories
    .map(
      (c) =>
        `<option value="${escapeHtml(c)}" ${state.datasetCategory === c ? "selected" : ""}>${escapeHtml(c)}</option>`,
    )
    .join("");

  const splits = ["All", "train", "val", "test", "untouched_holdout", "custom_imported"];
  const splitOpts = splits
    .map(
      (s) =>
        `<option value="${escapeHtml(s)}" ${state.datasetSplit === s ? "selected" : ""}>${escapeHtml(s)}</option>`,
    )
    .join("");

  const rowsHtml = state.datasetRows
    .map(
      (r) => `
      <tr>
        <td class="mono">${escapeHtml(r.prompt_id)}</td>
        <td>${escapeHtml(r.category)}</td>
        <td><span class="rs-badge mono">${escapeHtml(r.split)}</span></td>
        <td>${escapeHtml(r.prompt_text)}</td>
        <td class="mono">${r.eligible_count}</td>
        <td>${escapeHtml(r.top_editorial_names.join(", ") || "none")}</td>
      </tr>
    `,
    )
    .join("");

  const chk = state.checkerResult;
  const chkHtml = chk
    ? `
      <div style="margin-top:12px;background:var(--bg-panel);border:1px solid var(--border-subtle);border-radius:10px;padding:12px;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
          <span class="rs-badge ${chk.dsl_valid ? "rs-badge-ok" : "rs-badge-danger"}">DSL Valid: ${chk.dsl_valid}</span>
          <span class="rs-badge mono">Folded: '${escapeHtml(chk.normalization.folded)}'</span>
          ${chk.normalization.obsolete_matched ? `<span class="rs-badge rs-badge-warn">Obsolete Alias</span>` : ""}
          ${chk.normalization.alias_collision ? `<span class="rs-badge rs-badge-warn">Alias Collision (${chk.normalization.collision_ids.length})</span>` : ""}
          ${chk.normalization.has_confusable_homoglyphs ? `<span class="rs-badge rs-badge-danger">Confusable Homoglyphs</span>` : ""}
        </div>
        ${
          chk.normalization.obsolete_caveat
            ? `<p style="font-size:12px;color:var(--accent-amber);margin:4px 0;">${escapeHtml(chk.normalization.obsolete_caveat)}</p>`
            : ""
        }
        ${
          chk.entity_checks.length > 0
            ? chk.entity_checks
                .map(
                  (ec) => `
                <div style="border-top:1px solid var(--border-subtle);padding-top:8px;margin-top:8px;">
                  <strong>${escapeHtml(ec.display_name)}</strong>
                  <span class="rs-badge mono">${escapeHtml(ec.canonical_id)}</span>
                  <span class="rs-badge ${ec.is_eligible ? "rs-badge-ok" : "rs-badge-danger"}">Eligible: ${ec.is_eligible}</span>
                  <ul class="rs-evidence-list">
                    ${ec.evidence_for.map((e) => `<li>FOR: ${escapeHtml(e.summary)}</li>`).join("")}
                    ${ec.evidence_against.map((e) => `<li>AGAINST: ${escapeHtml(e.summary)}</li>`).join("")}
                  </ul>
                </div>
              `,
                )
                .join("")
            : `<p style="font-size:12px;color:var(--text-muted);">No matching entity surface found in curated registry.</p>`
        }
      </div>
    `
    : "";

  return `
    <section aria-label="Curated Dataset Checker and Editor">
      ${renderCorpusOverviewStrip(state.overview)}
      <div class="rs-grid-equal">
        <div class="rs-panel">
          <div class="rs-panel-header">
            <div>
              <h2 class="rs-panel-title">Curated Eligibility &amp; Alias Checker</h2>
              <p class="rs-panel-subtitle">Test obsolete names (e.g. Ceylon, Quicksilver), homoglyphs, and alias collisions.</p>
            </div>
          </div>
          <form id="checker-form">
            <div class="rs-field">
              <label class="rs-label" for="checker-prompt">Prompt Constraint</label>
              <input id="checker-prompt" class="rs-input" type="text" value="${escapeHtml(state.checkerPrompt)}" />
            </div>
            <div class="rs-field">
              <label class="rs-label" for="checker-candidate">Candidate Answer String</label>
              <input id="checker-candidate" class="rs-input" type="text" value="${escapeHtml(state.checkerCandidate)}" />
            </div>
            <button id="btn-run-check" type="submit" class="rs-btn rs-btn-primary">Check Eligibility &amp; Aliases</button>
          </form>
          ${chkHtml}
        </div>

        <div class="rs-panel">
          <div class="rs-panel-header">
            <div>
              <h2 class="rs-panel-title">Prompt Pack Editor &amp; Importer</h2>
              <p class="rs-panel-subtitle">Author or import a rights-cleared prompt and compile its deterministic pool.</p>
            </div>
          </div>
          <form id="import-prompt-form">
            <div class="rs-field">
              <label class="rs-label" for="import-prompt-text">New Prompt Text</label>
              <input id="import-prompt-text" class="rs-input" type="text" placeholder="e.g. Name a chemical element ending in on" />
            </div>
            <div class="rs-field">
              <label class="rs-label" for="import-prompt-cat">Category</label>
              <select id="import-prompt-cat" class="rs-select">
                ${(state.overview?.corpus.categories ?? ["Geography", "Science & Chemistry"])
                  .map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`)
                  .join("")}
              </select>
            </div>
            <button id="btn-import-prompt" type="submit" class="rs-btn rs-btn-primary">Compile &amp; Add Prompt to Pack</button>
          </form>
        </div>
      </div>

      <div class="rs-panel">
        ${renderAliasCollisionPanel(state.disambiguateQuery, state.disambiguateResult)}
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h2 class="rs-panel-title">Annotated Corpus Explorer</h2>
            <p class="rs-panel-subtitle">Filter by category, isolated family split, or keyword.</p>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <select id="ds-cat-filter" class="rs-select" style="width:auto;">${catOpts}</select>
            <select id="ds-split-filter" class="rs-select" style="width:auto;">${splitOpts}</select>
            <input id="ds-search-input" class="rs-input" style="width:200px;" type="search" placeholder="Search prompt text..." value="${escapeHtml(state.datasetSearch)}" />
            <button id="btn-ds-refresh" type="button" class="rs-btn">Search</button>
          </div>
        </div>
        <div class="rs-table-wrap">
          <table class="rs-table">
            <thead>
              <tr>
                <th>Prompt ID</th>
                <th>Category</th>
                <th>Split</th>
                <th>Prompt Text</th>
                <th>Valid Pool</th>
                <th>Top Editorial Picks</th>
              </tr>
            </thead>
            <tbody>
              ${rowsHtml || `<tr><td colspan="6" style="color:var(--text-muted);">No prompts matched filters.</td></tr>`}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  `;
}
