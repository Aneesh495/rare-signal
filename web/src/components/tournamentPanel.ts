/** Strategy Tournament table panel comparing policies across timed 7-prompt rounds. */

import { escapeHtml, fmtMetres } from "../utils/format";

export interface TournamentStandingDTO {
  model_name: string;
  objective: string;
  rounds_played: number;
  mean_round_points: number;
  mean_depth_metres: number;
  top_tier_hits: number;
  abstentions: number;
}

export function renderTournamentPanel(standings: TournamentStandingDTO[]): string {
  if (standings.length === 0) {
    return `<p style="font-size:12px;color:var(--text-muted);">Run Strategy Tournament to play identical 7-prompt rounds across learned and baseline policies.</p>`;
  }

  const rows = standings
    .map(
      (s, idx) => `
      <tr>
        <td class="mono">#${idx + 1}</td>
        <td class="mono"><strong>${escapeHtml(s.model_name)}</strong></td>
        <td class="mono">${escapeHtml(s.objective)}</td>
        <td class="mono">${s.mean_round_points.toFixed(1)} pts</td>
        <td class="mono">${fmtMetres(s.mean_depth_metres)}</td>
        <td class="mono">${s.top_tier_hits}</td>
        <td class="mono">${s.abstentions}</td>
      </tr>
    `,
    )
    .join("");

  return `
    <div class="rs-table-wrap">
      <table class="rs-table">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Model</th>
            <th>Objective</th>
            <th>Mean Round Pts</th>
            <th>Mean Depth</th>
            <th>Top-Tier Hits</th>
            <th>Abstentions</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
  `;
}
