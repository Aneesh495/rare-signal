/** Epistemic provenance & eligibility certificate panel for the recommended candidate. */

import type { PolicyResponseDTO } from "../types/domain";
import { escapeHtml, fmtNum, pct } from "../utils/format";

export function renderProofCertificatePanel(resp: PolicyResponseDTO): string {
  const rec = resp.recommended_answer;
  if (!rec) {
    return `
      <div class="rs-cert-card rs-cert-unknown">
        <div class="rs-cert-header">
          <span class="rs-badge rs-badge-warn">No Recommendation</span>
          <strong>Eligibility Proof Certificate: Abstention Verified</strong>
        </div>
        <p class="rs-cert-note">
          Objective <code>${escapeHtml(resp.objective)}</code> abstained cleanly under deterministic constraints
          and minimum acceptance probability thresholds.
        </p>
      </div>
    `;
  }

  const tierProbs = rec.p_tier_given_accepted ?? [];
  const expectedTier = tierProbs.reduce((acc, p, idx) => acc + (idx + 1) * p, 0);
  const forCount = rec.evidence_for?.length ?? 0;
  const againstCount = rec.evidence_against?.length ?? 0;
  const aliasPreview = (rec.aliases ?? []).slice(0, 6);

  const evidenceRows = (rec.evidence_for ?? [])
    .slice(0, 5)
    .map(
      (ev) => `
      <li>
        <span class="mono">${escapeHtml(ev.rule_id)}</span>
        <span class="rs-badge">${escapeHtml(ev.epistemic_status)}</span>
        <span>${escapeHtml(ev.summary)}</span>
      </li>
    `,
    )
    .join("");

  return `
    <div class="rs-cert-card">
      <div class="rs-cert-header">
        <div>
          <span class="rs-badge rs-badge-ok">${escapeHtml(rec.epistemic_status)}</span>
          <strong style="margin-left:8px;">Candidate Proof Certificate: ${escapeHtml(rec.exact_answer_string)}</strong>
        </div>
        <span class="mono rs-cert-cid">${escapeHtml(rec.canonical_id)}</span>
      </div>

      <div class="rs-cert-grid">
        <div class="rs-cert-metric">
          <span>P(accepted)</span>
          <strong class="mono">${pct(rec.p_accepted, 1)}</strong>
        </div>
        <div class="rs-cert-metric">
          <span>E[Tier | acc]</span>
          <strong class="mono">${fmtNum(expectedTier, 2)}</strong>
        </div>
        <div class="rs-cert-metric">
          <span>Expected Depth</span>
          <strong class="mono">${rec.expected_depth_metres} m</strong>
        </div>
        <div class="rs-cert-metric">
          <span>CVaR Points</span>
          <strong class="mono">${fmtNum(rec.cvar_points, 1)}</strong>
        </div>
        <div class="rs-cert-metric">
          <span>Evidence Rules (+/-)</span>
          <strong class="mono">${forCount} / ${againstCount}</strong>
        </div>
      </div>

      ${
        aliasPreview.length > 0
          ? `<div class="rs-cert-aliases">
               Canonical Aliases: ${aliasPreview.map((a) => `<span class="rs-badge">${escapeHtml(a)}</span>`).join(" ")}
             </div>`
          : ""
      }

      ${
        evidenceRows
          ? `<ul class="rs-cert-evidence-list">${evidenceRows}</ul>`
          : `<p class="rs-cert-note">No rule-level trace items attached to this response.</p>`
      }
    </div>
  `;
}
