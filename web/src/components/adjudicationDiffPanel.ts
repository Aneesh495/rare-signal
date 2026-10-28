/** Role-permission matrix and reversible tier transition inspector for Adjudication Workbench. */

import type { AdjudicationEventDTO } from "../types/api";
import type { AdjudicationRole } from "../types/domain";
import { escapeHtml } from "../utils/format";

const ROLE_CAPABILITIES: Record<AdjudicationRole, { actions: string; guard: string }> = {
  curator: {
    actions: "accept, reject, override_tier",
    guard: "Can propose tier/acceptance adjustments with required rationale; cannot unilaterally revert peers.",
  },
  reviewer: {
    actions: "accept, reject, override_tier, revert",
    guard: "Full editorial moderation authority including rolling back contested curator decisions.",
  },
  auditor: {
    actions: "revert (read-mostly oversight)",
    guard: "Can revert flawed events via explicit revert_event_id; forbidden from introducing new overrides.",
  },
};

export function renderAdjudicationDiffPanel(
  role: AdjudicationRole,
  events: AdjudicationEventDTO[],
): string {
  const cap = ROLE_CAPABILITIES[role];
  const revertedIds = new Set(events.map((e) => e.reverted_event_id).filter(Boolean));
  const netTierOverrides = events.filter((e) => e.action === "override_tier" && !revertedIds.has(e.event_id)).length;
  const revertsCount = events.filter((e) => e.action === "revert").length;

  return `
    <div class="rs-role-matrix">
      <div class="rs-role-row">
        <div>
          <span class="rs-badge rs-badge-ok">Active Role: ${escapeHtml(role)}</span>
          <span class="rs-badge mono" style="margin-left:6px;">Permitted Actions: ${escapeHtml(cap.actions)}</span>
        </div>
        <div class="mono" style="font-size:0.85rem;color:var(--text-muted);">
          Active Overrides: ${netTierOverrides} | Reverts Logged: ${revertsCount}
        </div>
      </div>
      <p style="margin:6px 0 0 0;color:var(--text-muted);font-size:0.9rem;">${escapeHtml(cap.guard)}</p>
    </div>
  `;
}
