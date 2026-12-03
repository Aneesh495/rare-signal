/** Diverging horizontal SVG bar chart showing score and calibration lift vs raw_frequency. */

import type { ModelSummaryDTO } from "../types/api";
import { escapeHtml, fmtNum } from "../utils/format";

export function renderAblationLiftSvg(summaries: Record<string, ModelSummaryDTO>): string {
  const baseline = summaries["raw_frequency"];
  const models = Object.values(summaries);
  if (!baseline || models.length === 0) {
    return "";
  }

  const ordered = [...models].sort((a, b) => b.mean_realized_score - a.mean_realized_score);
  const width = 680;
  const rowH = 34;
  const padTop = 36;
  const height = padTop + ordered.length * rowH + 28;
  const centerX = 360;
  const halfSpan = 210;

  const deltas = ordered.map((m) => m.mean_realized_score - baseline.mean_realized_score);
  const maxAbs = Math.max(5, ...deltas.map((d) => Math.abs(d)));

  const bars = ordered
    .map((m, idx) => {
      const y = padTop + idx * rowH;
      const delta = deltas[idx];
      const barW = Math.max(2, (Math.abs(delta) / maxAbs) * halfSpan);
      const barX = delta >= 0 ? centerX : centerX - barW;
      const fill = delta >= 0 ? "#38bdf8" : "#fb7185";
      const textX = delta >= 0 ? barX + barW + 8 : barX - 8;
      const anchor = delta >= 0 ? "start" : "end";

      return `
        <g>
          <text x="16" y="${y + 18}" fill="#cbd5e1" font-size="12" font-family="ui-monospace, monospace">${escapeHtml(m.model_name)}</text>
          <rect x="${barX.toFixed(1)}" y="${y + 5}" width="${barW.toFixed(1)}" height="18" rx="4" fill="${fill}" opacity="0.88" />
          <text x="${textX.toFixed(1)}" y="${y + 18}" text-anchor="${anchor}" fill="#e2e8f0" font-size="11.5" font-family="ui-monospace, monospace">${delta >= 0 ? "+" : ""}${fmtNum(delta, 2)}</text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-title">Realized Score Lift Relative to Raw Frequency Baseline</div>
      <svg viewBox="0 0 ${width} ${height}" class="rs-svg" role="img" aria-label="Realized Score Lift Chart">
        <line x1="${centerX}" y1="${padTop - 8}" x2="${centerX}" y2="${height - 16}" stroke="#64748b" stroke-dasharray="3 3" />
        <text x="${centerX}" y="20" text-anchor="middle" fill="#94a3b8" font-size="11">0.0 Baseline (raw_frequency)</text>
        ${bars}
      </svg>
    </div>
  `;
}
