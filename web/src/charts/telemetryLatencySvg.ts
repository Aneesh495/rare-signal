/** Live API Endpoint Latency Waterfall SVG rendered from /api/diagnostics/telemetry. */

import { escapeHtml } from "../utils/format";

export interface RouteTelemetryRowDTO {
  route: string;
  requests: number;
  errors: number;
  mean_ms: number;
  p95_ms: number;
  max_ms: number;
}

export function renderTelemetryLatencySvg(routes: RouteTelemetryRowDTO[]): string {
  const rows = routes.slice(0, 10);
  if (rows.length === 0) {
    return `<p style="color:var(--text-muted);margin:6px 0 0 0;">No API telemetry collected yet; click Refresh Runtime Telemetry.</p>`;
  }
  const width = 560;
  const rowH = 26;
  const height = 34 + rows.length * rowH;
  const leftX = 215;
  const maxMs = Math.max(25, ...rows.map((r) => r.p95_ms));
  const barW = 210;

  const bars = rows
    .map((r, idx) => {
      const y = 20 + idx * rowH;
      const wMean = Math.max(2, (r.mean_ms / maxMs) * barW);
      const wP95 = Math.max(2, (r.p95_ms / maxMs) * barW);
      return `
        <g>
          <text x="8" y="${y + 14}" fill="#cbd5e1" font-size="10.5" font-family="var(--font-mono)">${escapeHtml(r.route.slice(0, 28))}</text>
          <rect x="${leftX}" y="${y + 4}" width="${wP95.toFixed(1)}" height="12" rx="3" fill="#a78bfa" opacity="0.45" />
          <rect x="${leftX}" y="${y + 6}" width="${wMean.toFixed(1)}" height="8" rx="3" fill="#2dd4bf" />
          <text x="${leftX + barW + 8}" y="${y + 14}" fill="#e2e8f0" font-size="10.2" font-family="var(--font-mono)">
            ${r.mean_ms.toFixed(1)}ms / p95 ${r.p95_ms.toFixed(1)}ms (${r.requests}x)
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Endpoint Mean vs P95 Latency Waterfall</span>
        <span class="rs-badge mono">Teal: Mean ms | Violet: P95 ms</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="API latency telemetry waterfall chart">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        ${bars}
      </svg>
    </div>
  `;
}
