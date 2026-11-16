/** 7-slot cumulative Krillion bathysphere descent SVG showing trajectory toward 7,000 m cap. */

import type { GameRoundDTO } from "../types/api";
import { fmtMetres } from "../utils/format";

export function renderDepthProgressSvg(round: GameRoundDTO | null): string {
  const slots = 7;
  const width = 460;
  const height = 165;
  const padL = 42;
  const padR = 20;
  const padT = 20;
  const padB = 34;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;
  const maxDepth = 7000;

  let cumDepth = 0;
  const coords: Array<{ x: number; y: number; stepDepth: number; label: string }> = [
    { x: padL, y: padT + plotH, stepDepth: 0, label: "Start" },
  ];

  for (let i = 0; i < slots; i++) {
    const item = round?.prompts[i];
    const revealed = Boolean(item && item.labels_revealed && item.evaluation);
    const d = revealed && item?.evaluation ? item.evaluation.depth_metres : 0;
    cumDepth = Math.min(maxDepth, cumDepth + d);
    const x = padL + ((i + 1) / slots) * plotW;
    const y = padT + (1.0 - cumDepth / maxDepth) * plotH;
    coords.push({
      x,
      y,
      stepDepth: cumDepth,
      label: `P${i + 1}`,
    });
  }

  const polyPoints = coords.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  const markers = coords
    .map(
      (p, idx) => `
      <g>
        <circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${idx === 0 ? 3.5 : 4.5}" fill="${idx > 0 && p.stepDepth > 0 ? "#fbbf24" : "#38bdf8"}" />
        <text x="${p.x.toFixed(1)}" y="${height - 10}" text-anchor="middle" fill="#94a3b8" font-size="10" font-family="var(--font-mono)">${p.label}</text>
      </g>
    `,
    )
    .join("");

  const label = round?.blind_mode && !round?.completed ? "Sealed (Blind)" : fmtMetres(cumDepth);

  return `
    <div class="rs-chart-card" style="margin-top:12px;">
      <div class="rs-chart-header">
        <span class="rs-chart-title">7-Prompt Cumulative Depth Trajectory</span>
        <span class="rs-badge mono">${label} / 7,000 m</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Cumulative depth trajectory toward 7000 metres">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#334155" stroke-width="1" />
        <line x1="${padL}" y1="${padT + plotH}" x2="${padL + plotW}" y2="${padT + plotH}" stroke="#334155" stroke-width="1" />
        <polyline fill="none" stroke="#38bdf8" stroke-width="2.2" points="${polyPoints}" />
        ${markers}
      </svg>
    </div>
  `;
}
