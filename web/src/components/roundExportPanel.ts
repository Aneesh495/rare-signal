/** Client-side JSON/CSV export helper for round replays and ranked suggestions. */

import type { GameRoundDTO } from "../types/api";
import type { PolicyResponseDTO } from "../types/domain";

export function downloadJsonArtifact(filename: string, data: unknown): void {
  const blob = new Blob([JSON.stringify(data, null, 2) + "\n"], {
    type: "application/json;charset=utf-8",
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export function exportRoundSummaryCsv(round: GameRoundDTO): string {
  const header = "prompt_id,category,prompt_text,submitted,accepted,tier,points,depth_metres";
  const rows = round.prompts.map((p) => {
    const ev = p.labels_revealed ? p.evaluation : undefined;
    const vals = [
      p.prompt_id,
      p.category,
      `"${p.prompt_text.replaceAll('"', '""')}"`,
      `"${(ev?.submitted_raw ?? "").replaceAll('"', '""')}"`,
      String(ev?.accepted ?? false),
      String(ev?.tier ?? 0),
      String(ev?.points ?? 0),
      String(ev?.depth_metres ?? 0),
    ];
    return vals.join(",");
  });
  return [header, ...rows].join("\n") + "\n";
}

export function formatPolicyClipboardSummary(resp: PolicyResponseDTO): string {
  const pick = resp.recommended_answer;
  if (!pick) {
    return `Prompt: ${resp.prompt_text}\nResult: UNKNOWN / ABSTAINED (${resp.unknown_reason ?? "none"})`;
  }
  return (
    `Prompt: ${resp.prompt_text}\n` +
    `Objective: ${resp.objective} (${resp.model_name})\n` +
    `Recommended: ${pick.exact_answer_string} [${pick.canonical_id}]\n` +
    `P(accepted)=${(pick.p_accepted * 100).toFixed(1)}% | E[pts]=${pick.expected_points.toFixed(1)} (${pick.expected_depth_metres} m)`
  );
}
