/** Live Runtime Telemetry & Cache Diagnostics Card for Study & Inspector View. */

import { renderTelemetryLatencySvg, type RouteTelemetryRowDTO } from "../charts/telemetryLatencySvg";
import { escapeHtml } from "../utils/format";

export function renderTelemetryPanel(routes: RouteTelemetryRowDTO[], cacheEntries: number, cacheHits: number, cacheMisses: number): string {
  const totalLookups = cacheHits + cacheMisses;
  const hitRate = totalLookups > 0 ? ((cacheHits / totalLookups) * 100).toFixed(1) : "0.0";

  return `
    <div class="rs-panel">
      <div class="rs-panel-header">
        <div>
          <h3 class="rs-panel-title">Runtime API Telemetry &amp; Anytime Cache Diagnostics</h3>
          <p class="rs-panel-subtitle">Bounded sliding-window route latency and LRU/TTL cache efficiency metrics.</p>
        </div>
        <button id="btn-refresh-telemetry" type="button" class="rs-btn">Refresh Runtime Telemetry</button>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
        <span class="rs-badge mono">Cache Entries: ${cacheEntries}</span>
        <span class="rs-badge rs-badge-ok mono">Cache Hit Rate: ${escapeHtml(hitRate)}% (${cacheHits}/${totalLookups})</span>
        <span class="rs-badge mono">Tracked Routes: ${routes.length}</span>
      </div>
      ${renderTelemetryLatencySvg(routes)}
    </div>
  `;
}
