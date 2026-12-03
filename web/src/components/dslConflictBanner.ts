/** Real-time client-side Query DSL syntax & contradiction preview banner. */

import { escapeHtml } from "../utils/format";

export interface DslConflictNotice {
  code: string;
  severity: "warning" | "error";
  message: string;
  suggestion: string;
}

const LENGTH_MIN_RE = /\blength_min\s*[:=]\s*(\d+)/i;
const LENGTH_MAX_RE = /\blength_max\s*[:=]\s*(\d+)/i;
const LENGTH_EXACT_RE = /\blength_exact\s*[:=]\s*(\d+)/i;
const YEAR_AFTER_RE = /\bafter\s+(\d{3,4})/i;
const YEAR_BEFORE_RE = /\bbefore\s+(\d{3,4})/i;
const CONTAINS_RE = /\bcontains\s*[:=]\s*([a-z0-9]+)/gi;
const NOT_CONTAINS_RE = /\bnot_contains\s*[:=]\s*([a-z0-9]+)/gi;

export function detectClientDslConflicts(promptText: string): DslConflictNotice[] {
  const notices: DslConflictNotice[] = [];
  const text = promptText.trim();
  if (!text) {
    return notices;
  }

  const minMatch = LENGTH_MIN_RE.exec(text);
  const maxMatch = LENGTH_MAX_RE.exec(text);
  const exactMatch = LENGTH_EXACT_RE.exec(text);
  const minVal = minMatch ? Number(minMatch[1]) : null;
  const maxVal = maxMatch ? Number(maxMatch[1]) : null;
  const exactVal = exactMatch ? Number(exactMatch[1]) : null;

  if (minVal !== null && maxVal !== null && minVal > maxVal) {
    notices.push({
      code: "INVERTED_LENGTH_RANGE",
      severity: "error",
      message: `Minimum surface length (${minVal}) exceeds maximum length (${maxVal}).`,
      suggestion: `Raise length_max to at least ${minVal} or reduce length_min.`,
    });
  }

  if (exactVal !== null && minVal !== null && exactVal < minVal) {
    notices.push({
      code: "EXACT_BELOW_MIN_LENGTH",
      severity: "error",
      message: `Exact length ${exactVal} violates length_min=${minVal}.`,
      suggestion: `Remove length_exact=${exactVal} or adjust length_min.`,
    });
  }

  if (exactVal !== null && maxVal !== null && exactVal > maxVal) {
    notices.push({
      code: "EXACT_ABOVE_MAX_LENGTH",
      severity: "error",
      message: `Exact length ${exactVal} exceeds length_max=${maxVal}.`,
      suggestion: `Raise length_max to ${exactVal} or relax exact length.`,
    });
  }

  const afterMatch = YEAR_AFTER_RE.exec(text);
  const beforeMatch = YEAR_BEFORE_RE.exec(text);
  if (afterMatch && beforeMatch) {
    const startYear = Number(afterMatch[1]);
    const endYear = Number(beforeMatch[1]);
    if (startYear > endYear) {
      notices.push({
        code: "INVERTED_TIMEFRAME",
        severity: "error",
        message: `Timeframe window is inverted: after ${startYear} and before ${endYear}.`,
        suggestion: `Swap years so the earliest boundary precedes the latest boundary.`,
      });
    }
  }

  const required: string[] = [];
  for (const m of text.matchAll(CONTAINS_RE)) {
    required.push(m[1].toLowerCase());
  }
  const excluded: string[] = [];
  for (const m of text.matchAll(NOT_CONTAINS_RE)) {
    excluded.push(m[1].toLowerCase());
  }
  for (const exc of excluded) {
    for (const req of required) {
      if (exc.length > 0 && req.includes(exc)) {
        notices.push({
          code: "CONFLICTING_SUBSTRING",
          severity: "error",
          message: `Required fragment "${req}" includes excluded substring "${exc}".`,
          suggestion: `Remove not_contains=${exc} or widen the substring constraint.`,
        });
      }
    }
  }

  if (/\blandlocked\b/i.test(text) && /\boceania\b/i.test(text) && /\bcountry\b/i.test(text)) {
    notices.push({
      code: "KNOWN_EMPTY_INTERSECTION",
      severity: "warning",
      message: "Oceania contains no sovereign landlocked countries; calibrated ranker should abstain.",
      suggestion: "Submit to inspect Unknown/Abstention handling, or switch continent constraint.",
    });
  }

  return notices;
}

export function renderDslConflictBanner(promptText: string): string {
  const notices = detectClientDslConflicts(promptText);
  if (notices.length === 0) {
    return "";
  }

  const rows = notices
    .map(
      (n) => `
      <div class="rs-conflict-item rs-conflict-${n.severity}">
        <div class="rs-conflict-head">
          <span class="rs-badge mono">${escapeHtml(n.code)}</span>
          <strong>${escapeHtml(n.message)}</strong>
        </div>
        <div class="rs-conflict-hint">Repair hint: ${escapeHtml(n.suggestion)}</div>
      </div>
    `,
    )
    .join("");

  return `
    <div class="rs-conflict-banner" role="status" aria-live="polite">
      <div class="rs-conflict-title">Pre-flight DSL Constraint Guard (${notices.length})</div>
      ${rows}
    </div>
  `;
}
