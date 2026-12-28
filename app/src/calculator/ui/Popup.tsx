import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef } from 'preact/hooks';
import { Icon } from '../../components';

/** Where a popup opens: the box of what opened it, or a point, in the page's px. */
export interface Anchor { readonly left: number; readonly top: number; readonly right: number; readonly bottom: number }

export const anchorOf = (element: Element): Anchor => {
  const box = element.getBoundingClientRect();
  return { left: box.left, top: box.top, right: box.right, bottom: box.bottom };
};
export const anchorAt = (x: number, y: number): Anchor => ({ left: x, top: y, right: x, bottom: y });

export interface PopupProps {
  readonly anchor: Anchor;
  readonly label: string;
  readonly onClose: () => void;
  readonly children?: ComponentChildren;
  /** Its right edge at the anchor's right edge; by default the left edges meet. */
  readonly end?: boolean;
  readonly class?: string;
}

const GAP = 4;
const EDGE = 6;

/**
 * A small box over the calculator: a menu, or a few controls. It opens under what opened it, or above where there is
 * no room below, and never leaves the calculator's box. A press outside it, Escape or Tab at its end puts it away.
 */
export function Popup({ anchor, label, onClose, children, end = false, class: extra }: PopupProps) {
  const box = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const popup = box.current;
    const root = popup?.offsetParent as HTMLElement | null;
    if (!popup || !root) return;
    const frame = root.getBoundingClientRect();
    const { width, height } = popup.getBoundingClientRect();
    const wanted = end ? anchor.right - width : anchor.left;
    const left = Math.max(EDGE, Math.min(frame.width - width - EDGE, wanted - frame.left));
    const below = anchor.bottom + GAP - frame.top;
    const above = anchor.top - GAP - height - frame.top;
    const top = below + height + EDGE <= frame.height || above < EDGE ? Math.max(EDGE, Math.min(frame.height - height - EDGE, below)) : above;
    popup.style.setProperty('left', `${Math.round(left)}px`);
    popup.style.setProperty('top', `${Math.round(top)}px`);
    popup.style.setProperty('max-height', `${Math.max(80, frame.height - 2 * EDGE)}px`);
    popup.dataset.placed = '';
  });
  // The keys are the popup's once it is placed and can be seen: the first choice of a menu has them, or the box.
  useLayoutEffect(() => {
    const popup = box.current;
    if (!popup || popup.contains(document.activeElement)) return;
    (popup.querySelector<HTMLElement>('[role="menu"] button:not([aria-disabled])') ?? popup).focus({ preventScroll: true });
  }, []);
  useLayoutEffect(() => {
    const popup = box.current;
    if (!popup) return;
    const outside = (event: PointerEvent) => { if (!popup.contains(event.target as Node)) onClose(); };
    // After the press that opened it has finished.
    const timer = setTimeout(() => document.addEventListener('pointerdown', outside, true), 0);
    return () => { clearTimeout(timer); document.removeEventListener('pointerdown', outside, true); };
  }, []);
  return <div ref={box} class={`WkPopup${extra ? ` ${extra}` : ''}`} role="dialog" aria-label={label} tabIndex={-1}
    onKeyDown={event => {
      if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); onClose(); }
    }}>{children}</div>;
}

export interface ChoiceItem {
  readonly id: string;
  readonly label: string;
  readonly checked?: boolean;
  readonly danger?: boolean;
  readonly disabled?: boolean;
  readonly onSelect: () => void;
}

/** A list of things to choose from, one of which may be ticked. Up and Down go between them. */
export function Choices({ items, onDone }: { items: readonly ChoiceItem[]; onDone: () => void }) {
  const list = useRef<HTMLDivElement>(null);
  return <div class="WkChoices" role="menu" ref={list} onKeyDown={event => {
    if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
    event.preventDefault();
    const buttons = [...list.current!.querySelectorAll<HTMLElement>('button:not([aria-disabled])')];
    const at = buttons.indexOf(document.activeElement as HTMLElement);
    buttons[(at + (event.key === 'ArrowDown' ? 1 : buttons.length - 1)) % buttons.length]?.focus();
  }}>
    {items.map(item => <button key={item.id} type="button" role={item.checked === undefined ? 'menuitem' : 'menuitemradio'} class="WkChoice"
      data-choice={item.id} data-danger={item.danger ? '' : undefined} aria-checked={item.checked === undefined ? undefined : item.checked}
      aria-disabled={item.disabled ? 'true' : undefined}
      onClick={() => { if (item.disabled) return; onDone(); item.onSelect(); }}>
      <span class="WkChoice__label">{item.label}</span>
      {item.checked ? <Icon icon="check" class="WkChoice__tick" /> : null}
    </button>)}
  </div>;
}
