/** Safe HTML escaping and numeric/timestamp formatting helpers. */

export function escapeHtml(raw: string): string {
  return raw
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function pct(val: number, digits = 1): string {
  return `${(val * 100).toFixed(digits)}%`;
}

export function fmtNum(val: number, digits = 2): string {
  return val.toFixed(digits);
}

export function fmtMetres(metres: number): string {
  return `${metres.toLocaleString()} m`;
}

export function shortTs(iso: string | null | undefined): string {
  if (!iso) return "unrecorded";
  return iso.replace("T", " ").slice(0, 19) + " UTC";
}

export function tierColor(tier: number): string {
  switch (tier) {
    case 5:
      return "var(--tier-5)";
    case 4:
      return "var(--tier-4)";
    case 3:
      return "var(--tier-3)";
    case 2:
      return "var(--tier-2)";
    default:
      return "var(--tier-1)";
  }
}
