/** Bipartite Alias Collision & Obsolete Redirect Inspector backed by /api/retrieval/disambiguate. */

import { escapeHtml } from "../utils/format";

export interface DisambiguationResponseDTO {
  disambiguation: {
    raw_query: string;
    normalized_query: string;
    matched_entities: string[];
    collision_types: string[];
    is_ambiguous: boolean;
    obsolete_redirects: [string, string][];
    neighborhood_surfaces: string[];
  };
  top_collisions: {
    surface: string;
    candidate_ids: string[];
  }[];
}

export function renderAliasCollisionPanel(
  query: string,
  result: DisambiguationResponseDTO | null,
): string {
  let resultHtml = `<p style="color:var(--text-muted);margin:8px 0 0 0;">Enter a surface such as <code>Quetzal</code>, <code>Siam</code>, <code>Mercury</code>, or <code>Ceylon</code> to trace canonical identity edges and obsolete redirects.</p>`;
  if (result) {
    const d = result.disambiguation;
    const statusBadge = d.is_ambiguous
      ? `<span class="rs-badge rs-badge-warn">Ambiguous Collision (${d.matched_entities.length} entities)</span>`
      : d.matched_entities.length === 1
        ? `<span class="rs-badge rs-badge-ok">Unique Canonical Identity</span>`
        : `<span class="rs-badge rs-badge-bad">Unmapped Surface</span>`;

    const redirHtml =
      d.obsolete_redirects.length > 0
        ? d.obsolete_redirects
            .map(([oldS, newS]) => `<li><code>${escapeHtml(oldS)}</code> -&gt; <strong>${escapeHtml(newS)}</strong></li>`)
            .join("")
        : `<li style="color:var(--text-muted);">No obsolete-name redirects triggered.</li>`;

    const topColRows = result.top_collisions
      .slice(0, 6)
      .map(
        (c) => `
        <tr>
          <td class="mono">${escapeHtml(c.surface)}</td>
          <td class="mono">${escapeHtml(c.candidate_ids.join(", "))}</td>
        </tr>
      `,
      )
      .join("");

    resultHtml = `
      <div style="margin-top:12px;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:8px;">
          ${statusBadge}
          <span class="rs-badge mono">Normalized: ${escapeHtml(d.normalized_query)}</span>
          <span class="rs-badge mono">Types: ${escapeHtml(d.collision_types.join(", ") || "none")}</span>
        </div>
        <p style="margin:4px 0;"><strong>Matched Canonical IDs:</strong> <code class="mono">${escapeHtml(d.matched_entities.join(", ") || "none")}</code></p>
        <p style="margin:4px 0;"><strong>Neighborhood Surfaces:</strong> <span class="mono">${escapeHtml(d.neighborhood_surfaces.join(", ") || "none")}</span></p>
        <div style="margin-top:6px;">
          <strong>Obsolete Name Redirects:</strong>
          <ul style="margin:4px 0 8px 18px;">${redirHtml}</ul>
        </div>
        <table class="rs-table">
          <thead>
            <tr><th>High-Degree Colliding Surface</th><th>Distinct Canonical Entities</th></tr>
          </thead>
          <tbody>${topColRows}</tbody>
        </table>
      </div>
    `;
  }

  return `
    <div class="rs-panel" style="margin-top:14px;">
      <div class="rs-panel-header">
        <div>
          <h3 class="rs-panel-title">Alias Graph &amp; Homonym Disambiguator</h3>
          <p class="rs-panel-subtitle">Inspect colliding answer surfaces, type-disambiguated canonical targets, and historical redirects.</p>
        </div>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <input id="input-disambiguate-surface" type="text" class="rs-input" style="max-width:340px;" placeholder="Try: Quetzal, Siam, Ceylon, Mercury" value="${escapeHtml(query)}" />
        <button id="btn-disambiguate" type="button" class="rs-btn rs-btn-primary">Trace Alias Graph</button>
      </div>
      ${resultHtml}
    </div>
  `;
}
