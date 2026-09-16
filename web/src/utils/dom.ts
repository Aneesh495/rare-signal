/** Typed DOM query and event-binding helpers. */

export function qs<T extends Element>(root: ParentNode, selector: string): T | null {
  return root.querySelector(selector) as T | null;
}

export function onClick(
  root: ParentNode,
  selector: string,
  handler: (el: HTMLElement, ev: MouseEvent) => void,
): void {
  const el = root.querySelector(selector);
  if (el instanceof HTMLElement) {
    el.addEventListener("click", (ev) => handler(el, ev));
  }
}

export function onClickAll(
  root: ParentNode,
  selector: string,
  handler: (el: HTMLElement, ev: MouseEvent) => void,
): void {
  root.querySelectorAll(selector).forEach((node) => {
    if (node instanceof HTMLElement) {
      node.addEventListener("click", (ev) => handler(node, ev));
    }
  });
}
