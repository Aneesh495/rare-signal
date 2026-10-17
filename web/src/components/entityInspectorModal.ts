/** Entity Provenance Inspector modal displaying canonical attributes, aliases, and source licenses. */

import { escapeHtml } from "../utils/format";

export interface EntityRecordDTO {
  canonical_id: string;
  display_name: string;
  normalized_name: string;
  entity_type: string;
  categories: string[];
  aliases: Array<{
    surface: string;
    language: string;
    is_obsolete: boolean;
    valid_until_year: number | null;
  }>;
  attributes: Record<string, unknown>;
  corpus_frequency_pmw: number;
  contextual_familiarity: number;
  editorial_memorability: number;
  source_ref: string;
  source_license: string;
  revision_id: string;
  first_attested_year: number | null;
}

export function renderEntityInspectorModal(entity: EntityRecordDTO | null): string {
  if (!entity) return "";
  const aliasItems = entity.aliases
    .map(
      (a) =>
        `<span class="rs-badge ${a.is_obsolete ? "rs-badge-warn" : ""} mono">${escapeHtml(a.surface)} (${escapeHtml(a.language)}${a.is_obsolete ? ", obsolete" : ""})</span>`,
    )
    .join(" ");
  const attrRows = Object.entries(entity.attributes)
    .map(
      ([k, v]) =>
        `<tr><td class="mono">${escapeHtml(k)}</td><td class="mono">${escapeHtml(String(v))}</td></tr>`,
    )
    .join("");

  return `
    <div
      id="rs-entity-modal-backdrop"
      role="dialog"
      aria-modal="true"
      aria-labelledby="rs-entity-modal-title"
      style="position:fixed;inset:0;z-index:85;background:rgba(3,10,18,0.78);display:grid;place-items:center;padding:18px;"
    >
      <div class="rs-panel" style="max-width:640px;width:100%;max-height:86vh;overflow-y:auto;margin:0;">
        <div class="rs-panel-header">
          <div>
            <h2 id="rs-entity-modal-title" class="rs-panel-title">${escapeHtml(entity.display_name)}</h2>
            <p class="rs-panel-subtitle mono">${escapeHtml(entity.canonical_id)} | ${escapeHtml(entity.entity_type)} | ${escapeHtml(entity.source_license)}</p>
          </div>
          <button id="btn-close-entity-modal" type="button" class="rs-btn">Close</button>
        </div>
        <div class="rs-metrics-grid">
          <div class="rs-metric-box"><small>Freq (PMW)</small><strong>${entity.corpus_frequency_pmw.toFixed(2)}</strong></div>
          <div class="rs-metric-box"><small>Familiarity</small><strong>${(entity.contextual_familiarity * 100).toFixed(0)}%</strong></div>
          <div class="rs-metric-box"><small>Memorability</small><strong>${(entity.editorial_memorability * 100).toFixed(0)}%</strong></div>
          <div class="rs-metric-box"><small>Attested Year</small><strong>${entity.first_attested_year ?? "n/a"}</strong></div>
        </div>
        <div style="margin:10px 0;">
          <div style="font-size:12px;color:var(--text-muted);margin-bottom:6px;">Aliases &amp; Historical Variants</div>
          <div style="display:flex;flex-wrap:wrap;gap:6px;">${aliasItems}</div>
        </div>
        <div class="rs-table-wrap" style="margin-top:10px;">
          <table class="rs-table">
            <thead><tr><th>Attribute</th><th>Value</th></tr></thead>
            <tbody>${attrRows}</tbody>
          </table>
        </div>
        <p style="font-size:11.5px;color:var(--text-muted);margin-bottom:0;">
          Source: <span class="mono">${escapeHtml(entity.source_ref)}</span> | Revision: <span class="mono">${escapeHtml(entity.revision_id)}</span>
        </p>
      </div>
    </div>
  `;
}
