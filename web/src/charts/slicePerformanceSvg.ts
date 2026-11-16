/** Grouped category score comparison SVG contrasting calibrated_joint vs popularity vs raw_frequency. */

import type { ModelSummaryDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

export function renderSlicePerformanceSvg(
  joint: ModelSummaryDTO | undefined,
  pop: ModelSummaryDTO | undefined,
  rawFreq: ModelSummaryDTO | undefined,
): string {
  if (!joint) {
    return "";
  }
  const cats = Object.keys(joint.per_category_realized_score).sort().slice(0, 8);
  if (cats.length === 0) {
    return "";
  }
  const width = 560;
  const rowH = 26;
  const height = 42 + cats.length * rowH;
  const leftX = 185;
  const trackW = 240;

  const bars = cats
    .map((cat, idx) => {
      const y = 24 + idx * rowH;
      const sJoint = joint.per_category_realized_score[cat] ?? 0;
      const sPop = pop?.per_category_realized_score[cat] ?? 0;
      const sRaw = rawFreq?.per_category_realized_score[cat] ?? 0;
      const wJoint = Math.max(2, Math.min(1, sJoint / 100) * trackW);
      const wPop = Math.max(2, Math.min(1, sPop / 100) * trackW);
      const wRaw = Math.max(2, Math.min(1, sRaw / 100) * trackW);
      return `
        <g>
          <text x="8" y="${y + 15}" fill="#cbd5e1" font-size="10.5" font-family="var(--font-sans)">${escapeHtml(cat.slice(0, 22))}</text>
          <rect x="${leftX}" y="${y + 1}" width="${wJoint.toFixed(1)}" height="6" rx="2" fill="#fbbf24" />
          <rect x="${leftX}" y="${y + 8}" width="${wPop.toFixed(1)}" height="5" rx="2" fill="#38bdf8" />
          <rect x="${leftX}" y="${y + 14}" width="${wRaw.toFixed(1)}" height="5" rx="2" fill="#64748b" />
          <text x="${leftX + trackW + 8}" y="${y + 14}" fill="#e2e8f0" font-size="10" font-family="var(--font-mono)">
            ${sJoint.toFixed(1)} vs ${sPop.toFixed(1)}
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Domain Realized Points: Calibrated Joint (Gold) vs Popularity (Teal) vs Raw Freq (Slate)</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Per category realized score comparison">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        ${bars}
      </svg>
    </div>
  `;
}
