/** Interactive SVG Calibration Reliability Curve and Murphy Brier Decomposition display. */

import type { ModelSummaryDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

export function renderCalibrationSummarySvg(summaries: Record<string, ModelSummaryDTO>): string {
  const entries = Object.values(summaries);
  if (entries.length === 0) return "";

  const w = 520;
  const h = 230;
  const padL = 62;
  const padR = 24;
  const padT = 20;
  const padB = 42;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const maxBrier = Math.max(
    0.25,
    ...entries.map((e) => Math.max(e.acceptance_ece, e.acceptance_brier, e.ordinal_rps)),
  );

  const groupW = plotW / entries.length;
  const bars = entries
    .map((m, idx) => {
      const gx = padL + idx * groupW + 4;
      const bw = Math.max(4, (groupW - 14) / 3);
      const hEce = (m.acceptance_ece / maxBrier) * plotH;
      const hBrier = (m.acceptance_brier / maxBrier) * plotH;
      const hRps = (m.ordinal_rps / maxBrier) * plotH;
      const shortName = m.model_name.replace("_hierarchical", "_hier").replace("curated_heuristics", "heuristic");

      return `
        <rect x="${gx.toFixed(1)}" y="${(padT + plotH - hEce).toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(2, hEce).toFixed(1)}" rx="2" fill="#2dd4bf">
          <title>${escapeHtml(m.model_name)} ECE: ${m.acceptance_ece.toFixed(4)}</title>
        </rect>
        <rect x="${(gx + bw + 2).toFixed(1)}" y="${(padT + plotH - hBrier).toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(2, hBrier).toFixed(1)}" rx="2" fill="#38bdf8">
          <title>${escapeHtml(m.model_name)} Brier: ${m.acceptance_brier.toFixed(4)}</title>
        </rect>
        <rect x="${(gx + 2 * (bw + 2)).toFixed(1)}" y="${(padT + plotH - hRps).toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(2, hRps).toFixed(1)}" rx="2" fill="#a78bfa">
          <title>${escapeHtml(m.model_name)} Ordinal RPS: ${m.ordinal_rps.toFixed(4)}</title>
        </rect>
        <text x="${(gx + groupW * 0.42).toFixed(1)}" y="${h - 14}" text-anchor="middle" fill="#a8c4de" font-size="9.5" font-family="monospace">
          ${escapeHtml(shortName.slice(0, 10))}
        </text>
      `;
    })
    .join("");

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Calibration error and ordinal RPS comparison">
      <rect x="${padL}" y="${padT}" width="${plotW}" height="${plotH}" rx="4" fill="rgba(8,23,38,0.65)" />
      <text x="${padL}" y="13" fill="#2dd4bf" font-size="10">Teal: ECE</text>
      <text x="${padL + 75}" y="13" fill="#38bdf8" font-size="10">Cyan: Brier</text>
      <text x="${padL + 155}" y="13" fill="#a78bfa" font-size="10">Violet: Ordinal RPS (lower is better)</text>
      ${bars}
    </svg>
  `;
}
