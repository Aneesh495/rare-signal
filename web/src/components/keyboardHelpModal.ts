/** Accessible keyboard shortcut and Krillion-family rule reference modal. */

export function renderKeyboardHelpModal(isOpen: boolean): string {
  if (!isOpen) return "";
  return `
    <div
      id="rs-help-backdrop"
      role="dialog"
      aria-modal="true"
      aria-labelledby="rs-help-title"
      style="position:fixed;inset:0;z-index:80;background:rgba(3,10,18,0.78);display:grid;place-items:center;padding:18px;"
    >
      <div class="rs-panel" style="max-width:560px;width:100%;margin:0;">
        <div class="rs-panel-header">
          <h2 id="rs-help-title" class="rs-panel-title">Keyboard Shortcuts &amp; Scoring Rules</h2>
          <button id="btn-close-help" type="button" class="rs-btn">Close (Esc)</button>
        </div>
        <div style="display:grid;gap:8px;font-size:13px;color:var(--text-secondary);">
          <div><span class="rs-badge mono">1 .. 5</span> Switch between Challenge, Prompt Lab, Dataset, Adjudication, and Study tabs</div>
          <div><span class="rs-badge mono">/</span> Focus the active prompt or answer input</div>
          <div><span class="rs-badge mono">?</span> Toggle this reference modal</div>
          <div><span class="rs-badge mono">Enter</span> Submit timed answer or run candidate ranking</div>
          <div><span class="rs-badge mono">Esc</span> Clear answer draft or close overlay</div>
        </div>
        <hr style="border:none;border-top:1px solid var(--border-subtle);margin:14px 0;" />
        <p style="font-size:12.5px;color:var(--text-muted);margin:0;">
          Scoring ladder: Tier 1 Common (10 pts / 100 m), Tier 2 Uncommon (25 pts / 250 m),
          Tier 3 Rare (50 pts / 500 m), Tier 4 Deep Cut (75 pts / 750 m), Tier 5 Top Editorial Tier (100 pts / 1,000 m).
          Submissions exceeding 25.0s score 0 points.
        </p>
      </div>
    </div>
  `;
}
