/** Candidate probability breakdown card with CIs, tier bar, aliases, and evidence. */

import { renderTierDistributionBar } from "../charts/calibrationSvg";
import type { CandidateEstimateDTO } from "../types/domain";
import { escapeHtml, fmtMetres, fmtNum, pct, shortTs } from "../utils/format";

export function renderCandidateCard(
  cand: CandidateEstimateDTO,
  rank: number,
  isRecommended: boolean,
): string {
  const tierBar = renderTierDistributionBar(cand.p_tier_given_accepted);
  const evFor = cand.evidence_for
    .slice(0, 4)
    .map((e) => `<li><span class="rs-badge rs-badge-ok">FOR</span> ${escapeHtml(e.summary)}</li>`)
    .join("");
  const evAgainst = cand.evidence_against
    .slice(0, 4)
    .map((e) => `<li><span class="rs-badge rs-badge-danger">AGAINST</span> ${escapeHtml(e.summary)}</li>`)
    .join("");

  const aliasText = cand.aliases.length > 0 ? cand.aliases.slice(0, 5).join(", ") : "none";
  const recBadge = isRecommended
    ? `<span class="rs-badge rs-badge-ok">Policy Pick</span>`
    : `<span class="rs-badge mono">#${rank}</span>`;

  return `
    <article class="rs-cand-card ${isRecommended ? "is-recommended" : ""}">
      <div class="rs-cand-head">
        <div>
          <span class="rs-cand-name">${escapeHtml(cand.exact_answer_string)}</span>
          <button type="button" class="rs-badge mono" style="margin-left:6px;cursor:pointer;" data-inspect-entity="${escapeHtml(cand.canonical_id)}" title="Inspect entity provenance">
            ${escapeHtml(cand.canonical_id)}
          </button>
        </div>
        <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
          ${recBadge}
          <span class="rs-badge mono">Utility ${fmtNum(cand.policy_utility, 2)}</span>
          <span class="rs-badge mono">${escapeHtml(cand.epistemic_status)}</span>
        </div>
      </div>

      <div class="rs-metrics-grid">
        <div class="rs-metric-box">
          <small>P(accepted) [90% CI]</small>
          <strong>${pct(cand.p_accepted)} <span style="font-size:10px;color:var(--text-muted);">[${pct(cand.p_accepted_ci[0], 0)}..${pct(cand.p_accepted_ci[1], 0)}]</span></strong>
        </div>
        <div class="rs-metric-box">
          <small>P(top | accepted)</small>
          <strong>${pct(cand.p_top_given_accepted)} <span style="font-size:10px;color:var(--text-muted);">[${pct(cand.p_top_ci[0], 0)}..${pct(cand.p_top_ci[1], 0)}]</span></strong>
        </div>
        <div class="rs-metric-box">
          <small>E[Points] / Depth</small>
          <strong>${fmtNum(cand.expected_points, 1)} pts (${fmtMetres(cand.expected_depth_metres)})</strong>
        </div>
        <div class="rs-metric-box">
          <small>CVaR / Cohort Rarity</small>
          <strong>${fmtNum(cand.cvar_points, 1)} / ${pct(cand.cohort_rarity_score, 0)}</strong>
        </div>
      </div>

      <div style="margin:6px 0;">
        <div style="display:flex;justify-content:space-between;font-size:11px;color:var(--text-muted);margin-bottom:4px;">
          <span>P(tier 1..5 | accepted)</span>
          <span class="mono">${cand.p_tier_given_accepted.map((x) => `${Math.round(x * 100)}%`).join(" / ")}</span>
        </div>
        ${tierBar}
      </div>

      <div style="font-size:11.5px;color:var(--text-muted);margin-top:6px;">
        Aliases: <span class="mono">${escapeHtml(aliasText)}</span> | Stages: <span class="mono">${escapeHtml(cand.retrieval_stages.join(", "))}</span> | Decoded: ${escapeHtml(shortTs(cand.decision_timestamp_utc))}
      </div>

      <ul class="rs-evidence-list">
        ${evFor}
        ${evAgainst}
      </ul>
    </article>
  `;
}
