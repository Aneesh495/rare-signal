/** Local Research Game Mastery & Tier Streak Summary inside Timed Challenge Aside. */

import type { GameRoundDTO, OverviewResponseDTO } from "../types/api";
import { fmtMetres } from "../utils/format";

export function renderPlayerMasteryPanel(
  round: GameRoundDTO | null,
  overview: OverviewResponseDTO | null,
): string {
  const revealedItems = (round?.prompts ?? []).filter((p) => p.labels_revealed && p.evaluation);
  const validHits = revealedItems.filter((p) => p.evaluation?.accepted).length;
  const topEditorialHits = revealedItems.filter((p) => p.evaluation?.is_top_editorial).length;
  const roundDepth = round && (!round.blind_mode || round.completed) ? round.total_depth_metres : 0;

  return `
    <div class="rs-mastery-box">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Local Session &amp; Tier Breakdown</span>
        <span class="rs-badge mono">Isolated from External Data</span>
      </div>
      <div class="rs-metric-strip">
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Revealed Hits</span>
          <span class="rs-mini-val mono">${validHits} / ${revealedItems.length}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Top Editorial Hits</span>
          <span class="rs-mini-val mono" style="color:#fbbf24;">${topEditorialHits}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Round Dive</span>
          <span class="rs-mini-val mono">${fmtMetres(roundDepth)}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Local Rounds Logged</span>
          <span class="rs-mini-val mono">${overview?.observations.local_game_rounds ?? 0}</span>
        </div>
      </div>
    </div>
  `;
}
