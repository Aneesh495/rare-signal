/** Popularity-vs-Top-Editorial Miss Case Diff Inspector cards showing rarity paradoxes. */

import type { MissCaseDTO } from "../types/api";
import { escapeHtml, pct } from "../utils/format";

export function renderMissCaseExplorerPanel(cases: MissCaseDTO[]): string {
  const sample = cases.slice(0, 4);
  if (sample.length === 0) {
    return `<p style="color:var(--text-muted);margin:6px 0 0 0;">No popularity miss cases recorded in current run.</p>`;
  }
  const cards = sample
    .map(
      (c) => `
      <article class="rs-miss-card">
        <div class="rs-miss-head">
          <span class="rs-badge mono">${escapeHtml(c.category)}</span>
          <span class="rs-badge rs-badge-warn mono">Pop Pick Realized T${c.popularity_pick_realized_tier} (not T5)</span>
        </div>
        <div class="rs-miss-prompt">${escapeHtml(c.prompt_text)}</div>
        <div class="rs-miss-compare">
          <div>
            <span class="rs-mini-label">Popularity Baseline Pick</span>
            <div><strong>${escapeHtml(c.popularity_pick_name)}</strong></div>
            <div class="mono" style="font-size:0.8rem;color:var(--text-muted);">
              Fam ${pct(c.popularity_pick_familiarity)} | Mem ${pct(c.popularity_pick_memorability)}
            </div>
          </div>
          <div>
            <span class="rs-mini-label">True Top Editorial Answer</span>
            <div style="color:#fbbf24;"><strong>${escapeHtml(c.top_editorial_name)}</strong></div>
            <div class="mono" style="font-size:0.8rem;color:var(--text-muted);">
              Fam ${pct(c.top_editorial_familiarity)} | Mem ${pct(c.top_editorial_memorability)}
            </div>
          </div>
        </div>
        <p style="margin:8px 0 0 0;font-size:0.84rem;color:var(--text-secondary);">${escapeHtml(c.explanation)}</p>
      </article>
    `,
    )
    .join("");

  return `<div class="rs-miss-grid">${cards}</div>`;
}
