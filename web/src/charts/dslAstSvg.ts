/** Typed Query DSL visual AST inspector card. */

import type { QueryDSLSpecDTO } from "../types/domain";
import { escapeHtml, pct } from "../utils/format";

export function renderDslAstCard(spec: QueryDSLSpecDTO): string {
  const typesHtml =
    spec.type_constraints.length > 0
      ? spec.type_constraints
          .map((t) => `<span class="rs-badge rs-badge-ok">type:${escapeHtml(t)}</span>`)
          .join(" ")
      : `<span class="rs-badge rs-badge-warn">open-type</span>`;

  const qualsHtml =
    spec.qualifiers.length > 0
      ? spec.qualifiers
          .map(
            (q) =>
              `<span class="rs-badge mono">${escapeHtml(q.field)} ${escapeHtml(q.operator)} ${escapeHtml(String(q.value))}</span>`,
          )
          .join(" ")
      : `<span class="rs-badge">no qualifiers</span>`;

  const timeStr =
    spec.timeframe_start !== null || spec.timeframe_end !== null
      ? `${spec.timeframe_start ?? "-inf"} .. ${spec.timeframe_end ?? "+inf"}`
      : "unconstrained";

  const notesHtml =
    spec.ambiguity_notes.length > 0
      ? `<div style="margin-top:8px;color:var(--accent-amber);font-size:12px;">Notes: ${spec.ambiguity_notes.map(escapeHtml).join(" | ")}</div>`
      : "";

  return `
    <div style="background:var(--bg-panel);border:1px solid var(--border-subtle);border-radius:10px;padding:12px;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;margin-bottom:8px;">
        <strong>Parsed Typed Query DSL</strong>
        <span class="rs-badge mono">lang=${escapeHtml(spec.language)} | conf=${pct(spec.parse_confidence, 0)} | fmt=${escapeHtml(spec.answer_format)}</span>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:6px;">
        <span style="font-size:12px;color:var(--text-muted);">Types:</span> ${typesHtml}
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:6px;">
        <span style="font-size:12px;color:var(--text-muted);">Qualifiers:</span> ${qualsHtml}
      </div>
      <div style="font-size:12px;color:var(--text-secondary);">
        Timeframe: <span class="mono">${escapeHtml(timeStr)}</span> | Grammar rule: <span class="mono">${escapeHtml(spec.grammar_rule_id)}</span>
      </div>
      ${notesHtml}
    </div>
  `;
}
