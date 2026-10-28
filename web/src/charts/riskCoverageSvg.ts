/** Unknown-prediction accuracy vs validity precision horizontal profile SVG across 7 models. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { escapeHtml, pct } from "../utils/format";

export function renderRiskCoverageSvg(ev: EvalSummaryResponseDTO["evaluation"]): string {
  const rows = Object.values(ev.model_summaries).sort(
    (a, b) => b.unknown_prediction_accuracy - a.unknown_prediction_accuracy,
  );
  if (rows.length === 0) {
    return "";
  }
  const width = 560;
  const barAreaW = 240;
  const leftX = 180;
  const rowH = 27;
  const height = 38 + rows.length * rowH;

  const bars = rows
    .map((m, idx) => {
      const y = 24 + idx * rowH;
      const wVal = Math.max(2, Math.min(1, m.validity_precision) * barAreaW);
      const wUnk = Math.max(2, Math.min(1, m.unknown_prediction_accuracy) * barAreaW);
      return `
        <g>
          <text x="10" y="${y + 14}" fill="#cbd5e1" font-size="11" font-family="var(--font-mono)">${escapeHtml(m.model_name)}</text>
          <rect x="${leftX}" y="${y + 2}" width="${wVal.toFixed(1)}" height="8" rx="3" fill="#2dd4bf" />
          <rect x="${leftX}" y="${y + 12}" width="${wUnk.toFixed(1)}" height="8" rx="3" fill="#a78bfa" />
          <text x="${leftX + barAreaW + 10}" y="${y + 15}" fill="#e2e8f0" font-size="10.5" font-family="var(--font-mono)">
            Val ${pct(m.validity_precision)} | Unk ${pct(m.unknown_prediction_accuracy)}
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Validity Precision vs Zero-Valid Abstention Accuracy</span>
        <span class="rs-badge mono">Teal: Validity | Violet: Unknown Gate</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Validity precision versus unknown abstention bar chart">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        ${bars}
      </svg>
    </div>
  `;
}
