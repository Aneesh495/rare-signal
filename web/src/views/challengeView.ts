/** Timed 25-second Rarity Challenge view with blind mode, autocomplete, and post-round dive chart. */

import { renderBathymetrySvg } from "../charts/bathymetrySvg";
import { renderDepthProgressSvg } from "../charts/depthProgressSvg";
import { renderPlayerMasteryPanel } from "../components/playerMasteryPanel";
import type { AppState } from "../state/store";
import { escapeHtml, fmtMetres, shortTs } from "../utils/format";

export function renderChallengeView(state: AppState): string {
  const categories = ["All", ...(state.overview?.corpus.categories ?? [])];
  const catOptions = categories
    .map(
      (c) =>
        `<option value="${escapeHtml(c)}" ${state.roundCategory === c ? "selected" : ""}>${escapeHtml(c)}</option>`,
    )
    .join("");

  const rnd = state.activeRound;
  const activePrompt = rnd && state.roundPromptIdx < rnd.prompts.length ? rnd.prompts[state.roundPromptIdx] : null;
  const allSubmitted = Boolean(rnd && rnd.prompts.every((p) => p.decision_timestamp_utc !== null));
  const timerPct = rnd
    ? Math.max(0, Math.min(100, ((rnd.timer_limit_seconds - state.roundElapsedSeconds) / rnd.timer_limit_seconds) * 100))
    : 100;

  let activeCardHtml = `
    <div class="rs-panel">
      <div class="rs-panel-header">
        <div>
          <h2 class="rs-panel-title">Start an Offline Research Game Round</h2>
          <p class="rs-panel-subtitle">7 prompts, 25-second timer per prompt, optional blind mode sealing ground-truth labels until reveal.</p>
        </div>
      </div>
      <div class="rs-form-row">
        <div class="rs-field">
          <label class="rs-label" for="challenge-cat">Category Scope</label>
          <select id="challenge-cat" class="rs-select">${catOptions}</select>
        </div>
        <div class="rs-field">
          <label class="rs-label" for="challenge-blind">Label Blind Mode</label>
          <select id="challenge-blind" class="rs-select">
            <option value="true" ${state.roundBlindMode ? "selected" : ""}>Enabled (Reveal After Decisions)</option>
            <option value="false" ${!state.roundBlindMode ? "selected" : ""}>Disabled (Immediate Feedback)</option>
          </select>
        </div>
      </div>
      <button id="btn-start-round" type="button" class="rs-btn rs-btn-primary" ${state.challengeBusy ? "disabled" : ""}>
        Start 7-Prompt Timed Challenge
      </button>
    </div>
  `;

  if (rnd && activePrompt && !allSubmitted) {
    const acHtml =
      state.autocompleteItems.length > 0
        ? `
          <div class="rs-autocomplete-list" role="listbox" aria-label="Autocomplete suggestions">
            ${state.autocompleteItems
              .map(
                (item) => `
                <button type="button" class="rs-autocomplete-item" data-ac-surface="${escapeHtml(item.surface)}">
                  <span>${escapeHtml(item.surface)}</span>
                  <span class="mono" style="font-size:11px;color:var(--text-muted);">${escapeHtml(item.canonical_id)}</span>
                </button>
              `,
              )
              .join("")}
          </div>
        `
        : "";

    const rem = Math.max(0, rnd.timer_limit_seconds - state.roundElapsedSeconds);
    activeCardHtml = `
      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <span class="rs-badge">Prompt ${state.roundPromptIdx + 1} / ${rnd.prompts.length}</span>
            <span class="rs-badge" style="margin-left:6px;">${escapeHtml(activePrompt.category)}</span>
            ${
              rnd.blind_mode
                ? `<span class="rs-badge rs-badge-warn" style="margin-left:6px;">Blind Sealed</span>`
                : `<span class="rs-badge rs-badge-ok" style="margin-left:6px;">Open Feedback</span>`
            }
          </div>
          <span class="rs-badge mono" id="challenge-timer-badge">${rem.toFixed(1)}s left</span>
        </div>

        <div class="rs-timer-bar" aria-hidden="true">
          <div class="rs-timer-fill" style="width:${timerPct.toFixed(1)}%;"></div>
        </div>

        <h2 style="margin:6px 0 14px;font-size:20px;">${escapeHtml(activePrompt.prompt_text)}</h2>

        <form id="challenge-submit-form">
          <div class="rs-field">
            <label class="rs-label" for="challenge-answer-input">Your Answer (Enter to submit, Esc to clear)</label>
            <input
              id="challenge-answer-input"
              class="rs-input"
              type="text"
              autocomplete="off"
              placeholder="Type a rare valid entity or alias..."
              value="${escapeHtml(state.roundAnswerDraft)}"
            />
            ${acHtml}
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <button id="btn-submit-answer" type="submit" class="rs-btn rs-btn-primary" ${state.challengeBusy ? "disabled" : ""}>
              Submit Answer
            </button>
            <button id="btn-skip-timeout" type="button" class="rs-btn" ${state.challengeBusy ? "disabled" : ""}>
              Simulate Timeout (26s)
            </button>
            <button id="btn-new-round-reset" type="button" class="rs-btn">
              Abandon &amp; Restart
            </button>
          </div>
        </form>
      </div>
    `;
  } else if (rnd && allSubmitted) {
    const canReveal = rnd.blind_mode && !rnd.completed;
    const rowsHtml = rnd.prompts
      .map((p, idx) => {
        const ev = p.labels_revealed ? p.evaluation : undefined;
        const exp = p.labels_revealed ? p.explanation : undefined;
        const canAppeal = Boolean(ev && ev.resolved_canonical_id);
        return `
          <div class="rs-cand-card">
            <div class="rs-cand-head">
              <strong>#${idx + 1}: ${escapeHtml(p.prompt_text)}</strong>
              ${
                ev
                  ? `<span class="rs-badge ${ev.accepted ? "rs-badge-ok" : "rs-badge-danger"} mono">${ev.points} pts (${fmtMetres(ev.depth_metres)})</span>`
                  : `<span class="rs-badge rs-badge-warn mono">Blind Committed (${escapeHtml(p.sealed_commitment_hash.slice(0, 10))}...)</span>`
              }
            </div>
            <div style="font-size:12px;color:var(--text-secondary);margin-top:6px;">
              ${
                ev && exp
                  ? `${escapeHtml(exp.explanation_prose)}`
                  : `Decision committed at ${escapeHtml(shortTs(p.decision_timestamp_utc))}. Reveal labels to inspect scores and top editorial picks.`
              }
            </div>
            ${
              canAppeal && ev?.resolved_canonical_id
                ? `<div style="margin-top:8px;">
                    <button type="button" class="rs-btn" data-appeal-prompt="${escapeHtml(p.prompt_id)}" data-appeal-cid="${escapeHtml(ev.resolved_canonical_id)}">
                      Adjudicate / Appeal Answer
                    </button>
                  </div>`
                : ""
            }
          </div>
        `;
      })
      .join("");

    activeCardHtml = `
      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h2 class="rs-panel-title">${canReveal ? "Blind Decisions Committed" : "Round Complete: Depth & Score Summary"}</h2>
            <p class="rs-panel-subtitle">Round ID: <span class="mono">${escapeHtml(rnd.round_id)}</span></p>
          </div>
          <div style="display:flex;gap:8px;">
            ${
              canReveal
                ? `<button id="btn-reveal-round" type="button" class="rs-btn rs-btn-primary">Reveal Blind Labels</button>`
                : `<button id="btn-export-round-json" type="button" class="rs-btn">Export JSON</button>`
            }
            <button id="btn-new-round-reset" type="button" class="rs-btn">Play New Round</button>
          </div>
        </div>
        ${rowsHtml}
      </div>
    `;
  }

  return `
    <section aria-label="Timed Rarity Challenge">
      <div class="rs-kpi-row">
        <div class="rs-kpi">
          <div class="rs-kpi-label">Current Round Points</div>
          <div class="rs-kpi-val">${rnd ? (rnd.blind_mode && !rnd.completed ? "Sealed" : `${rnd.total_points} pts`) : "0 pts"}</div>
        </div>
        <div class="rs-kpi">
          <div class="rs-kpi-label">Ocean Depth Reached</div>
          <div class="rs-kpi-val">${rnd ? (rnd.blind_mode && !rnd.completed ? "Sealed" : fmtMetres(rnd.total_depth_metres)) : "0 m"}</div>
        </div>
        <div class="rs-kpi">
          <div class="rs-kpi-label">Local Game Avg</div>
          <div class="rs-kpi-val">${state.overview ? `${state.overview.observations.local_game_mean_points.toFixed(1)} pts` : "0.0 pts"}</div>
        </div>
        <div class="rs-kpi">
          <div class="rs-kpi-label">External Krillion Status</div>
          <div class="rs-kpi-val" style="font-size:15px;color:var(--accent-amber);">
            ${escapeHtml(state.overview?.observations.official_krillion_accuracy_status ?? "unverified")}
          </div>
        </div>
      </div>

      <div class="rs-grid-2">
        <div>${activeCardHtml}</div>
        <aside class="rs-panel">
          <div class="rs-panel-header">
            <div>
              <h3 class="rs-panel-title">Bathymetry Descent Profile</h3>
              <p class="rs-panel-subtitle">1 point = 10 metres depth (max 7,000 m across 7 prompts)</p>
            </div>
          </div>
          ${renderBathymetrySvg(rnd)}
          ${renderDepthProgressSvg(rnd)}
          ${renderPlayerMasteryPanel(rnd, state.overview)}
        </aside>
      </div>
    </section>
  `;
}
