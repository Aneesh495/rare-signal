/** Interactive SVG ocean-bathymetry depth dive chart (0 m to 7,000 m). */

import type { GameRoundDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

export function renderBathymetrySvg(round: GameRoundDTO | null): string {
  const w = 520;
  const h = 250;
  const padL = 56;
  const padR = 20;
  const padT = 22;
  const padB = 34;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;
  const maxDepth = 7000;

  const prompts = round?.prompts ?? [];
  const totalSteps = Math.max(7, prompts.length);

  let cumDepth = 0;
  const pts: Array<{ x: number; y: number; depth: number; label: string; revealed: boolean }> = [
    { x: padL, y: padT, depth: 0, label: "Surface", revealed: true },
  ];

  prompts.forEach((p, idx) => {
    const ev = p.labels_revealed ? p.evaluation : undefined;
    if (ev) {
      cumDepth += ev.depth_metres;
    }
    const x = padL + ((idx + 1) / totalSteps) * plotW;
    const y = padT + (Math.min(maxDepth, cumDepth) / maxDepth) * plotH;
    pts.push({
      x,
      y,
      depth: cumDepth,
      label: ev ? `${ev.depth_metres} m` : p.decision_timestamp_utc ? "Sealed" : "Pending",
      revealed: Boolean(ev),
    });
  });

  const depthTicks = [0, 1750, 3500, 5250, 7000];
  const gridLines = depthTicks
    .map((d) => {
      const y = padT + (d / maxDepth) * plotH;
      return `
        <line x1="${padL}" y1="${y.toFixed(1)}" x2="${w - padR}" y2="${y.toFixed(1)}"
              stroke="rgba(120,153,184,0.2)" stroke-dasharray="3,4" />
        <text x="${padL - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end"
              fill="#7899b8" font-size="10" font-family="monospace">${d}m</text>
      `;
    })
    .join("");

  const polyPoints = pts.map((pt) => `${pt.x.toFixed(1)},${pt.y.toFixed(1)}`).join(" ");
  const areaPoints = `${padL},${padT} ${polyPoints} ${pts[pts.length - 1].x.toFixed(1)},${padT}`;

  const markers = pts
    .map((pt, idx) => {
      const fill = idx === 0 ? "#38bdf8" : pt.revealed ? "#2dd4bf" : "#f59e0b";
      return `
        <circle cx="${pt.x.toFixed(1)}" cy="${pt.y.toFixed(1)}" r="4.5" fill="${fill}" stroke="#07131f" stroke-width="1.5">
          <title>Step ${idx}: ${escapeHtml(pt.label)} (Cumulative ${pt.depth} m)</title>
        </circle>
      `;
    })
    .join("");

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Ocean bathymetry depth trajectory">
      <defs>
        <linearGradient id="rsDepthGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.28" />
          <stop offset="100%" stop-color="#0d9488" stop-opacity="0.06" />
        </linearGradient>
      </defs>
      <rect x="${padL}" y="${padT}" width="${plotW}" height="${plotH}" rx="6" fill="rgba(8,23,38,0.75)" />
      ${gridLines}
      <polygon points="${areaPoints}" fill="url(#rsDepthGrad)" />
      <polyline points="${polyPoints}" fill="none" stroke="#2dd4bf" stroke-width="2.5" stroke-linejoin="round" />
      ${markers}
      <text x="${padL + plotW / 2}" y="${h - 8}" text-anchor="middle" fill="#a8c4de" font-size="11">
        Round Prompt Progression (${cumDepth} m / ${maxDepth} m max depth)
      </text>
    </svg>
  `;
}
