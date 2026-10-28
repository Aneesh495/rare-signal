/** Role-based Reversible Answer Adjudication Workbench & Separated External Observations. */

import { renderAdjudicationDiffPanel } from "../components/adjudicationDiffPanel";
import type { AppState } from "../state/store";
import { escapeHtml, shortTs } from "../utils/format";

export function renderAdjudicationView(state: AppState): string {
  const obsSummary = state.overview?.observations;
  const eventRows = state.adjudicationEvents
    .map(
      (e) => `
      <tr>
        <td class="mono">${escapeHtml(e.event_id)}</td>
        <td class="mono">${escapeHtml(e.prompt_id)}</td>
        <td class="mono">${escapeHtml(e.canonical_id)}</td>
        <td><span class="rs-badge">${escapeHtml(e.actor_role)}</span></td>
        <td><span class="rs-badge rs-badge-ok">${escapeHtml(e.action)}</span></td>
        <td class="mono">${e.prev_accepted ? `T${e.prev_tier}` : "REJ"} -&gt; ${e.new_accepted ? `T${e.new_tier}` : "REJ"}</td>
        <td>${escapeHtml(e.rationale)}</td>
        <td>
          ${
            e.action !== "revert"
              ? `<button type="button" class="rs-btn" data-revert-event="${escapeHtml(e.event_id)}" data-revert-prompt="${escapeHtml(e.prompt_id)}" data-revert-cid="${escapeHtml(e.canonical_id)}">Revert</button>`
              : `<span class="rs-badge mono">reverted ${escapeHtml(e.reverted_event_id ?? "")}</span>`
          }
        </td>
      </tr>
    `,
    )
    .join("");

  const extRows = state.externalObservations
    .map(
      (o) => `
      <tr>
        <td class="mono">${escapeHtml(o.obs_id)}</td>
        <td>${escapeHtml(o.prompt_text)}</td>
        <td><strong>${escapeHtml(o.submitted_answer)}</strong></td>
        <td class="mono">${o.observed_tier !== null ? `Tier ${o.observed_tier}` : "n/a"}</td>
        <td>${escapeHtml(o.provenance_note)}</td>
        <td>${escapeHtml(shortTs(o.observed_at_utc))}</td>
      </tr>
    `,
    )
    .join("");

  return `
    <section aria-label="Reversible Adjudication and External Observations">
      <div class="rs-grid-equal">
        <div class="rs-panel">
          <div class="rs-panel-header">
            <div>
              <h2 class="rs-panel-title">Role-Based Answer Adjudication</h2>
              <p class="rs-panel-subtitle">Curators and Reviewers may accept, reject, or override tiers; Auditors and Reviewers may revert.</p>
            </div>
          </div>
          ${renderAdjudicationDiffPanel(state.adjRole, state.adjudicationEvents)}
          <form id="adjudicate-form">
            <div class="rs-form-row">
              <div class="rs-field">
                <label class="rs-label" for="adj-prompt-id">Prompt ID</label>
                <input id="adj-prompt-id" class="rs-input" type="text" value="${escapeHtml(state.adjPromptId)}" placeholder="rs-p-0001-..." />
              </div>
              <div class="rs-field">
                <label class="rs-label" for="adj-canonical-id">Canonical Entity ID</label>
                <input id="adj-canonical-id" class="rs-input" type="text" value="${escapeHtml(state.adjCanonicalId)}" placeholder="country:burundi" />
              </div>
            </div>
            <div class="rs-form-row">
              <div class="rs-field">
                <label class="rs-label" for="adj-role">Actor Role</label>
                <select id="adj-role" class="rs-select">
                  <option value="curator" ${state.adjRole === "curator" ? "selected" : ""}>Curator (accept / reject / override)</option>
                  <option value="reviewer" ${state.adjRole === "reviewer" ? "selected" : ""}>Reviewer (all actions + revert)</option>
                  <option value="auditor" ${state.adjRole === "auditor" ? "selected" : ""}>Auditor (revert only)</option>
                </select>
              </div>
              <div class="rs-field">
                <label class="rs-label" for="adj-action">Action</label>
                <select id="adj-action" class="rs-select">
                  <option value="override_tier">Override Tier</option>
                  <option value="accept">Accept Answer</option>
                  <option value="reject">Reject Answer</option>
                  <option value="revert">Revert Prior Event</option>
                </select>
              </div>
              <div class="rs-field">
                <label class="rs-label" for="adj-tier">New Tier (1..5)</label>
                <input id="adj-tier" class="rs-input" type="number" min="1" max="5" value="5" />
              </div>
            </div>
            <div class="rs-field">
              <label class="rs-label" for="adj-rationale">Audit Rationale (required)</label>
              <input id="adj-rationale" class="rs-input" type="text" placeholder="Document factual or editorial reason..." />
            </div>
            <button id="btn-apply-adjudication" type="submit" class="rs-btn rs-btn-primary">Apply Adjudication</button>
          </form>
        </div>

        <div class="rs-panel">
          <div class="rs-panel-header">
            <div>
              <h2 class="rs-panel-title">Authorized External Krillion Observations</h2>
              <p class="rs-panel-subtitle">Strictly isolated from local game scores. Official accuracy stays unverified without representative ground truth.</p>
            </div>
            <span class="rs-badge rs-badge-warn mono">${escapeHtml(obsSummary?.official_krillion_accuracy_status ?? "unverified")}</span>
          </div>
          <p style="font-size:12px;color:var(--text-secondary);margin-top:0;">
            ${escapeHtml(obsSummary?.status_explanation ?? "No representative ground-truth sample imported.")}
          </p>
          <form id="observation-form">
            <div class="rs-form-row">
              <div class="rs-field">
                <label class="rs-label" for="obs-prompt">Observed Prompt</label>
                <input id="obs-prompt" class="rs-input" type="text" placeholder="Name a country ending in ia" />
              </div>
              <div class="rs-field">
                <label class="rs-label" for="obs-answer">Submitted Answer</label>
                <input id="obs-answer" class="rs-input" type="text" placeholder="Estonia" />
              </div>
            </div>
            <div class="rs-form-row">
              <div class="rs-field">
                <label class="rs-label" for="obs-tier">Observed Tier (optional)</label>
                <input id="obs-tier" class="rs-input" type="number" min="1" max="5" placeholder="3" />
              </div>
              <div class="rs-field">
                <label class="rs-label" for="obs-note">Provenance Note</label>
                <input id="obs-note" class="rs-input" type="text" value="Manual user-logged observation" />
              </div>
            </div>
            <button id="btn-add-observation" type="submit" class="rs-btn">Log Authorized Observation</button>
          </form>
        </div>
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h3 class="rs-panel-title">Immutable Adjudication Audit Trail</h3>
            <p class="rs-panel-subtitle">Append-only log supporting reversible state transitions.</p>
          </div>
          <button id="btn-refresh-events" type="button" class="rs-btn">Refresh Ledger</button>
        </div>
        <div class="rs-table-wrap">
          <table class="rs-table">
            <thead>
              <tr>
                <th>Event ID</th>
                <th>Prompt ID</th>
                <th>Entity</th>
                <th>Role</th>
                <th>Action</th>
                <th>Transition</th>
                <th>Rationale</th>
                <th>Reverse</th>
              </tr>
            </thead>
            <tbody>
              ${eventRows || `<tr><td colspan="8" style="color:var(--text-muted);">No adjudication events recorded yet.</td></tr>`}
            </tbody>
          </table>
        </div>
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <h3 class="rs-panel-title">Logged External Observations (${state.externalObservations.length})</h3>
        </div>
        <div class="rs-table-wrap">
          <table class="rs-table">
            <thead>
              <tr>
                <th>Obs ID</th>
                <th>Prompt</th>
                <th>Answer</th>
                <th>Observed Tier</th>
                <th>Provenance</th>
                <th>Logged At</th>
              </tr>
            </thead>
            <tbody>
              ${extRows || `<tr><td colspan="6" style="color:var(--text-muted);">No external observations logged.</td></tr>`}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  `;
}
