/**
 * Where the calculator panel sits in the exam frame (#350): docked at the right of the content band, which then
 * narrows by the panel's width so nothing is covered (#347's dock, the default), or floating over the band at a box
 * the student chose by dragging, resizing or the arrow keys. Every box is in CSS px from the top left of the content
 * band, the area the panel may use, and is kept inside it: the panel can never be dragged off screen or under the
 * header or the footer, and a band that shrinks (a smaller window, the timer's five-minute notice) pulls it back in.
 *
 * This is the window's view of the panel, like an open menu: it is never saved with the attempt, so the profile's
 * reset rule (`onEnter`) and the panel's place and visibility stay separate.
 */

export interface PanelRect {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}

/** The area the panel may use: the content band's size. */
export interface PanelBounds {
  readonly width: number;
  readonly height: number;
}

export type PanelPlacement = { readonly docked: true } | { readonly docked: false; readonly rect: PanelRect };

export const DOCKED: PanelPlacement = Object.freeze({ docked: true });

/** The smallest a floating panel is made by resizing: room for the toolbar and one row of keypad keys. */
export const PANEL_MIN: PanelBounds = Object.freeze({ width: 320, height: 240 });

/** One arrow key moves or resizes the panel this far; with Shift, `PANEL_STEP_LARGE`. */
export const PANEL_STEP = 16;
export const PANEL_STEP_LARGE = 64;

/** The edges a pointer drag moves: the left (-1) or right (1) edge or neither, and the bottom (1) edge or not. */
export interface PanelEdges {
  readonly x: -1 | 0 | 1;
  readonly y: 0 | 1;
}

const within = (value: number, low: number, high: number) => Math.min(Math.max(value, low), Math.max(low, high));
const finite = (value: number) => (Number.isFinite(value) ? value : 0);

/**
 * `rect` kept inside `bounds`: no smaller than `PANEL_MIN` (unless the band is), no larger than the band, and moved
 * the least distance that puts it wholly inside. The browser applies the same rule as the band changes size
 * (`CalcPanel--floating` in Workspace.css), so a box chosen in a large window comes back when the window does.
 */
export function clampRect(rect: PanelRect, bounds: PanelBounds): PanelRect {
  const room = { width: Math.max(0, finite(bounds.width)), height: Math.max(0, finite(bounds.height)) };
  const width = within(finite(rect.width), Math.min(PANEL_MIN.width, room.width), room.width);
  const height = within(finite(rect.height), Math.min(PANEL_MIN.height, room.height), room.height);
  return {
    x: within(finite(rect.x), 0, room.width - width),
    y: within(finite(rect.y), 0, room.height - height),
    width, height
  };
}

/** `rect` moved by `dx` and `dy`, stopping at the band's edges. */
export const moveRect = (rect: PanelRect, dx: number, dy: number, bounds: PanelBounds): PanelRect =>
  clampRect({ ...rect, x: rect.x + dx, y: rect.y + dy }, bounds);

/**
 * `rect` resized by dragging `edges` by `dx` and `dy`: the opposite edges stay where they are, and the dragged ones stop
 * at the band's edges and at the smallest size.
 */
export function resizeRect(rect: PanelRect, dx: number, dy: number, edges: PanelEdges, bounds: PanelBounds): PanelRect {
  const start = clampRect(rect, bounds);
  let { x, width, height } = start;
  const minWidth = Math.min(PANEL_MIN.width, bounds.width);
  const minHeight = Math.min(PANEL_MIN.height, bounds.height);
  if (edges.x === 1) width = within(start.width + dx, minWidth, bounds.width - start.x);
  if (edges.x === -1) {
    const right = start.x + start.width;
    x = within(start.x + dx, 0, right - minWidth);
    width = right - x;
  }
  if (edges.y === 1) height = within(start.height + dy, minHeight, bounds.height - start.y);
  return { x, y: start.y, width, height };
}

/**
 * `rect` made wider by `dw` and taller by `dh` from the keyboard (negative for smaller). The top left stays where it is
 * while there is room; at the band's right or bottom edge the panel grows the other way instead, so the arrow keys can
 * always reach every size the band allows.
 */
export function growRect(rect: PanelRect, dw: number, dh: number, bounds: PanelBounds): PanelRect {
  const start = clampRect(rect, bounds);
  const grown = clampRect({ ...start, width: start.width + dw, height: start.height + dh, x: 0, y: 0 }, bounds);
  return clampRect({ ...grown, x: start.x, y: start.y }, bounds);
}

/** What an arrow key does on the move or resize handle: its step, or null for any other key. */
export function arrowStep(event: Pick<KeyboardEvent, 'key' | 'shiftKey' | 'altKey' | 'ctrlKey' | 'metaKey'>): { dx: number; dy: number } | null {
  if (event.altKey || event.ctrlKey || event.metaKey) return null;
  const step = event.shiftKey ? PANEL_STEP_LARGE : PANEL_STEP;
  switch (event.key) {
    case 'ArrowLeft': return { dx: -step, dy: 0 };
    case 'ArrowRight': return { dx: step, dy: 0 };
    case 'ArrowUp': return { dx: 0, dy: -step };
    case 'ArrowDown': return { dx: 0, dy: step };
    default: return null;
  }
}

/**
 * Holds the panel's placement for as long as the host keeps it (a sitting window), so closing and opening the panel,
 * moving between questions and entering the next part keep it where the student left it.
 */
export class PanelPlacementHolder {
  placement: PanelPlacement = DOCKED;
}
