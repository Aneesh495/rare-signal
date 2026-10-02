/** Global keyboard shortcuts for fast navigation and timed-round ergonomics. */

import type { ActiveTab } from "../types/domain";

const TAB_BY_KEY: Record<string, ActiveTab> = {
  "1": "challenge",
  "2": "prompt_lab",
  "3": "dataset",
  "4": "adjudication",
  "5": "study",
};

export interface KeyboardShortcutHandlers {
  onSelectTab: (tab: ActiveTab) => void;
  onFocusPrompt: () => void;
  onToggleHelp: () => void;
  onCloseHelp: () => void;
}

export function registerGlobalKeyboardShortcuts(handlers: KeyboardShortcutHandlers): () => void {
  const listener = (ev: KeyboardEvent): void => {
    const target = ev.target as HTMLElement | null;
    const isEditing =
      target instanceof HTMLInputElement ||
      target instanceof HTMLTextAreaElement ||
      target instanceof HTMLSelectElement;

    if (ev.key === "Escape") {
      handlers.onCloseHelp();
      return;
    }

    if (isEditing) {
      return;
    }

    if (ev.key in TAB_BY_KEY) {
      ev.preventDefault();
      handlers.onSelectTab(TAB_BY_KEY[ev.key]);
      return;
    }

    if (ev.key === "/") {
      ev.preventDefault();
      handlers.onFocusPrompt();
      return;
    }

    if (ev.key === "?") {
      ev.preventDefault();
      handlers.onToggleHelp();
    }
  };

  window.addEventListener("keydown", listener);
  return () => window.removeEventListener("keydown", listener);
}
