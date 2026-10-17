/** Constraint-by-candidate pass/fail satisfaction matrix table renderer. */

import { escapeHtml } from "../utils/format";

export interface ConstraintMatrixRowDTO {
  canonical_id: string;
  display_name: string;
  is_eligible: boolean;
  deterministic_score: number;
  rule_statuses: Record<string, boolean>;
}

export function renderConstraintMatrixPanel(rows: ConstraintMatrixRowDTO[]): string {
  if (rows.length === 0) {
    return `<p style="font-size:12px;color:var(--text-muted);">Run Constraint Matrix to inspect per-predicate pass/fail flags across candidate entities.</p>`;
  }

  const ruleKeys = Array.from(
    new Set(rows.flatMap((r) => Object.keys(r.rule_statuses))),
  ).sort();

  const headerCols = ruleKeys
    .map((rk) => `<th class="mono">${escapeHtml(rk)}</th>`)
    .join("");

  const bodyRows = rows
    .slice(0, 14)
    .map((r) => {
      const cells = ruleKeys
        .map((rk) => {
          const val = r.rule_statuses[rk];
          if (val === undefined) return `<td class="mono" style="color:var(--text-muted);">-</td>`;
          return val
            ? `<td><span class="rs-badge rs-badge-ok">PASS</span></td>`
            : `<td><span class="rs-badge rs-badge-danger">FAIL</span></td>`;
        })
        .join("");

      return `
        <tr>
          <td>
            <button type="button" class="rs-btn" style="padding:3px 8px;font-size:11.5px;" data-inspect-entity="${escapeHtml(r.canonical_id)}">
              ${escapeHtml(r.display_name)}
            </button>
          </td>
          <td><span class="rs-badge ${r.is_eligible ? "rs-badge-ok" : "rs-badge-danger"}">${r.is_eligible ? "VALID" : "INVALID"}</span></td>
          <td class="mono">${r.deterministic_score.toFixed(2)}</td>
          ${cells}
        </tr>
      `;
    })
    .join("");

  return `
    <div class="rs-table-wrap">
      <table class="rs-table">
        <thead>
          <tr>
            <th>Candidate</th>
            <th>Verdict</th>
            <th>Det Score</th>
            ${headerCols}
          </tr>
        </thead>
        <tbody>${bodyRows}</tbody>
      </table>
    </div>
  `;
}
