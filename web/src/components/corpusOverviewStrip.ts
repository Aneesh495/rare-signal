/** Dataset Corpus Health, Leakage Integrity, and Special Challenge Probe Strip. */

import type { OverviewResponseDTO } from "../types/api";

export function renderCorpusOverviewStrip(overview: OverviewResponseDTO | null): string {
  if (!overview) {
    return "";
  }
  const c = overview.corpus;
  const splitTags = Object.entries(c.split_counts)
    .map(([sp, cnt]) => `<span class="rs-badge mono">${sp}: ${cnt}</span>`)
    .join("");

  return `
    <div class="rs-wb-card" style="margin-bottom:14px;">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Curated Corpus Health &amp; Isolated Family Split Summary</span>
        <span class="rs-badge ${c.cross_split_family_leaks === 0 ? "rs-badge-ok" : "rs-badge-bad"} mono">
          Family Leaks: ${c.cross_split_family_leaks}
        </span>
      </div>
      <div class="rs-metric-strip">
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Curated Entities</span>
          <span class="rs-mini-val mono">${c.entity_count}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Annotated Prompts</span>
          <span class="rs-mini-val mono">${c.prompt_count}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Zero-Valid Probes</span>
          <span class="rs-mini-val mono">${c.zero_valid_prompt_count}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Multilingual / Ambiguous</span>
          <span class="rs-mini-val mono">${c.multilingual_prompt_count} / ${c.ambiguous_prompt_count}</span>
        </div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">
        ${splitTags}
      </div>
    </div>
  `;
}
