/** Multi-model Top-Editorial Recall vs Acceptance ECE & Unknown-Gate Accuracy scatter/bar diagnostic SVG. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { escapeHtml, pct } from "../utils/format";

export function renderBrierDecompSvg(ev: EvalSummaryResponseDTO["evaluation"]): string {
  const rows = Object.values(ev.model_summaries);
  if (rows.length === 0) {
    return "";
  }
  const width = 560;
  const height = 240;
  const padL = 62;
  const padR = 24;
  const padT = 26;
  const padB = 40;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const maxEce = Math.max(0.25, ...rows.map((r) => r.acceptance_ece));
  const points = rows
    .map((m) => {
      const x = padL + (m.acceptance_ece / maxEce) * plotW;
      const y = padT + (1.0 - Math.min(1.0, Math.max(0.0, m.top_recall_at_3))) * plotH;
      const isLearned =
        m.model_name === "calibrated_joint" ||
        m.model_name === "ordinal_hierarchical" ||
        m.model_name === "eb_hierarchical";
      const fill = m.model_name === "calibrated_joint" ? "#fbbf24" : isLearned ? "#38bdf8" : "#94a3b8";
      const radius = m.model_name === "calibrated_joint" ? 7 : 5.5;
      return `
        <g>
          <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${radius}" fill="${fill}" stroke="#09111e" stroke-width="1.5" />
          <text x="${(x + 8).toFixed(1)}" y="${(y + 4).toFixed(1)}" fill="${fill}" font-size="10.5" font-family="var(--font-mono)">
            ${escapeHtml(m.model_name.replace("_hierarchical", "_hier").replace("curated_", ""))} (${pct(m.top_recall_at_3)})
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Calibration-Discrimination Trade-off (Top-Left Preferred)</span>
        <span class="rs-badge">Lower ECE + Higher Top-3 Recall</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Calibration versus discrimination chart">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#334155" stroke-width="1.2" />
        <line x1="${padL}" y1="${padT + plotH}" x2="${padL + plotW}" y2="${padT + plotH}" stroke="#334155" stroke-width="1.2" />
        <text x="${padL + plotW / 2}" y="${height - 10}" text-anchor="middle" fill="#94a3b8" font-size="10.5" font-family="var(--font-sans)">
          Acceptance Expected Calibration Error (ECE) -&gt; Lower Better
        </text>
        <text x="16" y="${padT + plotH / 2}" transform="rotate(-90 16 ${padT + plotH / 2})" text-anchor="middle" fill="#94a3b8" font-size="10.5" font-family="var(--font-sans)">
          Top Editorial Recall@3
        </text>
        ${points}
      </svg>
    </div>
  `;
}
