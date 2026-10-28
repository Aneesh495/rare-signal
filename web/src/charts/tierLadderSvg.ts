/** SVG Tier Ladder & Depth Trajectory showing 5-tier Krillion distribution and cumulative depth progress. */

import type { CandidateEstimateDTO } from "../types/domain";
import { escapeHtml, pct } from "../utils/format";

const TIER_META = [
  { tier: 1, label: "Common", pts: 10, color: "#64748b" },
  { tier: 2, label: "Uncommon", pts: 25, color: "#38bdf8" },
  { tier: 3, label: "Rare", pts: 50, color: "#2dd4bf" },
  { tier: 4, label: "Deep Cut", pts: 75, color: "#a78bfa" },
  { tier: 5, label: "Top Editorial", pts: 100, color: "#fbbf24" },
];

export function renderTierLadderSvg(candidate: CandidateEstimateDTO | null): string {
  if (!candidate) {
    return "";
  }
  const width = 560;
  const height = 210;
  const leftPad = 128;
  const maxBarWidth = 310;
  const rowH = 30;
  const startY = 24;

  const probs = candidate.p_tier_given_accepted;
  const bars = TIER_META.map((meta, idx) => {
    const prob = probs[idx] ?? 0;
    const barW = Math.max(2, prob * maxBarWidth);
    const y = startY + idx * rowH;
    const textX = leftPad + barW + 8;
    return `
      <g>
        <text x="8" y="${y + 16}" fill="#cbd5e1" font-size="11.5" font-family="var(--font-mono)">T${meta.tier} ${escapeHtml(meta.label)} (${meta.pts}p)</text>
        <rect x="${leftPad}" y="${y + 3}" width="${maxBarWidth}" height="18" rx="4" fill="#0f172a" stroke="#1e293b" />
        <rect x="${leftPad}" y="${y + 3}" width="${barW.toFixed(1)}" height="18" rx="4" fill="${meta.color}" opacity="0.88" />
        <text x="${textX.toFixed(1)}" y="${y + 16}" fill="#f8fafc" font-size="11" font-family="var(--font-mono)">${pct(prob)}</text>
      </g>
    `;
  }).join("");

  const evDepth = Math.round(candidate.expected_points * 10);
  const cvarDepth = Math.round(candidate.cvar_points * 10);

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Conditional Tier Distribution P(Tier | Accepted): ${escapeHtml(candidate.exact_answer_string)}</span>
        <span class="rs-badge mono">E[Depth]=${evDepth}m | CVaR=${cvarDepth}m</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Tier probability distribution ladder">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        ${bars}
        <text x="${leftPad}" y="${height - 12}" fill="#94a3b8" font-size="10.5" font-family="var(--font-sans)">
          P(Accepted)=${pct(candidate.p_accepted)} | P(Top Editorial | Accepted)=${pct(candidate.p_top_given_accepted)}
        </text>
      </svg>
    </div>
  `;
}
