/** Category Familiarity vs Editorial Memorability Bubble Map across 12 trivia domains. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

export function renderCategoryPriorBubbleSvg(
  priors: EvalSummaryResponseDTO["category_priors"],
): string {
  const entries = Object.entries(priors);
  if (entries.length === 0) {
    return "";
  }
  const width = 560;
  const height = 220;
  const padL = 56;
  const padR = 26;
  const padT = 24;
  const padB = 38;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const maxCnt = Math.max(20, ...entries.map(([, v]) => v.count));

  const bubbles = entries
    .map(([cat, v]) => {
      const x = padL + Math.max(0.05, Math.min(0.95, v.mean_familiarity)) * plotW;
      const y = padT + (1.0 - Math.max(0.05, Math.min(0.95, v.mean_memorability))) * plotH;
      const radius = 5 + 9 * Math.sqrt(v.count / maxCnt);
      return `
        <g>
          <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${radius.toFixed(1)}" fill="#38bdf8" fill-opacity="0.35" stroke="#38bdf8" stroke-width="1.3" />
          <text x="${(x + radius + 3).toFixed(1)}" y="${(y + 3).toFixed(1)}" fill="#e2e8f0" font-size="9.5" font-family="var(--font-sans)">
            ${escapeHtml(cat.split(" ")[0])} (${v.count})
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">12-Domain Familiarity vs Memorability Sweet-Spot Landscape</span>
        <span class="rs-badge mono">Radius = Entity Count</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Domain familiarity versus memorability bubble map">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#334155" stroke-width="1" />
        <line x1="${padL}" y1="${padT + plotH}" x2="${padL + plotW}" y2="${padT + plotH}" stroke="#334155" stroke-width="1" />
        <text x="${padL + plotW / 2}" y="${height - 10}" text-anchor="middle" fill="#94a3b8" font-size="10.2" font-family="var(--font-sans)">
          Mean Contextual Familiarity (0..1)
        </text>
        <text x="16" y="${padT + plotH / 2}" transform="rotate(-90 16 ${padT + plotH / 2})" text-anchor="middle" fill="#94a3b8" font-size="10.2" font-family="var(--font-sans)">
          Mean Editorial Memorability
        </text>
        ${bubbles}
      </svg>
    </div>
  `;
}
