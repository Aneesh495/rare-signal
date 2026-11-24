/** Per-stage timing funnel and retrieval attribution summary for Prompt Lab responses. */

import type { PolicyResponseDTO } from "../types/domain";
import { escapeHtml } from "../utils/format";

export function renderRetrievalStageInspector(resp: PolicyResponseDTO): string {
  const timings = Object.entries(resp.stage_timings_ms ?? {});
  const stageBadges = timings
    .map(
      ([stage, ms]) => `
      <div class="rs-mini-kpi">
        <span class="rs-mini-label">${escapeHtml(stage)}</span>
        <span class="rs-mini-val mono">${Number(ms).toFixed(2)} ms</span>
      </div>
    `,
    )
    .join("");

  const stageCounts = new Map<string, number>();
  for (const c of resp.candidates) {
    for (const s of c.retrieval_stages ?? []) {
      stageCounts.set(s, (stageCounts.get(s) ?? 0) + 1);
    }
  }
  const attrChips = Array.from(stageCounts.entries())
    .sort((a, b) => b[1] - a[1])
    .map(([s, cnt]) => `<span class="rs-badge mono">${escapeHtml(s)}: ${cnt}</span>`)
    .join("");

  return `
    <div class="rs-wb-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Anytime Stage Timing &amp; Retriever Attribution</span>
        <span class="rs-badge mono">Total: ${resp.elapsed_ms.toFixed(2)} ms (${resp.candidates.length} candidates)</span>
      </div>
      <div class="rs-metric-strip">${stageBadges || `<span style="color:var(--text-muted);">No stage breakdown recorded.</span>`}</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">
        ${attrChips}
      </div>
    </div>
  `;
}
