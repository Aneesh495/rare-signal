/** Structured Query DSL Quick-Builder with domain/lexical/constraint preset chips. */

import { escapeHtml } from "../utils/format";

export interface DslPresetChip {
  label: string;
  query: string;
  note: string;
}

export const DSL_PRESET_CHIPS: readonly DslPresetChip[] = [
  {
    label: "African Nations Starting with M",
    query: "Name a country in Africa starting with M",
    note: "Shows popularity trap (Morocco) vs Top Editorial Tier (Mauritania)",
  },
  {
    label: "Elements Ending in -ium (No e)",
    query: "type:chemical_element ends_with=ium not_contains=e",
    note: "Lexical exclusion + high-rarity chemical suffixes",
  },
  {
    label: "Saturn Moons (Length >= 5)",
    query: "type:natural_satellite parent_planet=saturn length_min=5",
    note: "Attribute filter over outer-planet satellites",
  },
  {
    label: "Zero-Valid Impossible Trap",
    query: "Name a landlocked country in Oceania",
    note: "Verifies calibrated abstention gate on empty valid sets",
  },
  {
    label: "Quetzal Homonym Collision",
    query: "Name a currency or bird called Quetzal",
    note: "Demonstrates disambiguation between bird and Guatemalan currency",
  },
  {
    label: "French Prompt (Pays d'Afrique)",
    query: "Nomme un pays d'Afrique qui commence par B",
    note: "Multilingual weighted grammar normalization",
  },
];

export function renderPromptDslBuilder(currentPrompt: string): string {
  const chips = DSL_PRESET_CHIPS.map(
    (c, idx) => `
      <button
        type="button"
        class="rs-dsl-chip ${currentPrompt === c.query ? "active" : ""}"
        data-dsl-preset="${escapeHtml(c.query)}"
        title="${escapeHtml(c.note)}"
      >
        <span class="rs-dsl-chip-title">${escapeHtml(c.label)}</span>
        <span class="rs-dsl-chip-idx mono">#${idx + 1}</span>
      </button>
    `,
  ).join("");

  return `
    <div class="rs-dsl-builder">
      <div class="rs-dsl-builder-head">
        <span class="rs-chart-title">Query DSL Presets &amp; Challenge Probes</span>
        <span class="rs-badge">Click to populate &amp; run</span>
      </div>
      <div class="rs-dsl-chip-grid">
        ${chips}
      </div>
    </div>
  `;
}
