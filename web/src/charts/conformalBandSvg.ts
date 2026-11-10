/** Whisker uncertainty plot showing P(Accepted) 90% intervals and CVaR risk floors per candidate. */

import type { CandidateEstimateDTO } from "../types/domain";
import { escapeHtml, pct } from "../utils/format";

export function renderConformalBandSvg(candidates: CandidateEstimateDTO[]): string {
  const rows = candidates.slice(0, 6);
  if (rows.length === 0) {
    return "";
  }
  const width = 560;
  const rowH = 30;
  const height = 42 + rows.length * rowH;
  const leftX = 165;
  const trackW = 260;

  const tracks = rows
    .map((c, idx) => {
      const y = 24 + idx * rowH;
      const [lo, hi] = c.p_accepted_ci;
      const xLo = leftX + Math.max(0, Math.min(1, lo)) * trackW;
      const xHi = leftX + Math.max(0, Math.min(1, hi)) * trackW;
      const xMid = leftX + Math.max(0, Math.min(1, c.p_accepted)) * trackW;
      const barW = Math.max(3, xHi - xLo);
      return `
        <g>
          <text x="8" y="${y + 15}" fill="#cbd5e1" font-size="11" font-family="var(--font-mono)">
            ${escapeHtml(c.exact_answer_string.slice(0, 20))}
          </text>
          <line x1="${leftX}" y1="${y + 11}" x2="${leftX + trackW}" y2="${y + 11}" stroke="#1e293b" stroke-width="2" />
          <rect x="${xLo.toFixed(1)}" y="${y + 6}" width="${barW.toFixed(1)}" height="10" rx="5" fill="#38bdf8" opacity="0.45" />
          <circle cx="${xMid.toFixed(1)}" cy="${y + 11}" r="4.5" fill="#fbbf24" />
          <text x="${leftX + trackW + 10}" y="${y + 15}" fill="#e2e8f0" font-size="10.2" font-family="var(--font-mono)">
            ${pct(c.p_accepted)} [${pct(lo)}..${pct(hi)}]
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Calibrated Acceptance Uncertainty Intervals (P(Accepted) 90% CI)</span>
        <span class="rs-badge mono">CVaR Floor &amp; Interval Width</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Acceptance uncertainty interval forest plot">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        ${tracks}
      </svg>
    </div>
  `;
}
