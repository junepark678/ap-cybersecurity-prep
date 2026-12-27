/**
 * Where the parts stand (#717), by the room of the calculator's own box and never of the window: the same box is a
 * panel in an exam, a sheet on a phone and a card in the lab. Pure, so that every size can be checked.
 *
 *   rows      nothing is drawn: the rows have the room
 *   side      rows at the left, graph at the right: a wide box, or one too short to stack
 *   stacked   graph above, rows under it, the bar between them to drag
 *
 * The keypad stands under them, or at the right of a box that is wide and short (a phone on its side).
 */
export type Look = 'exam' | 'phone';
export type Arrangement = 'rows' | 'side' | 'stacked';

export interface LayoutInput {
  readonly width: number;
  readonly height: number;
  readonly graph: boolean;
  readonly keypad: boolean;
  readonly look: Look;
  /** The graph's share of the room a person chose, 0 to 1, or null. */
  readonly split: number | null;
}

export interface Layout {
  readonly arrangement: Arrangement;
  readonly pad: 'none' | 'below' | 'beside';
  /** The keypad's box, 0 where there is none. */
  readonly padWidth: number;
  readonly padHeight: number;
  /** The graph's box, or null. */
  readonly graph: { readonly width: number; readonly height: number } | null;
  /** The rows' box, the bar included. */
  readonly rows: { readonly width: number; readonly height: number };
}

/** Sizes by look, in CSS px: a key's height is Material's 48 on a phone, and nothing on the keypad is larger. */
export const MEASURES = {
  exam: { key: 36, bar: 32, row: 40, padInset: 6 },
  phone: { key: 48, bar: 40, row: 48, padInset: 4 }
} as const;

export const PAD_ROWS = 4;
/** From this width the rows and the graph stand side by side. */
export const SIDE_FROM = 520;
/** Under this height they stand side by side too, down to `NARROWEST`: stacked, neither would have room. */
export const STACK_FROM = 300;
export const NARROWEST = 320;
/** The least of the graph along the axis it shares with the rows. */
export const GRAPH_LEAST = 96;
/** The least width of the rows beside the graph. */
export const ROWS_LEAST = 150;
/** A box this wide and no taller than `BESIDE_UNDER` has the keypad at its right. */
export const BESIDE_FROM = 700;
export const BESIDE_UNDER = 460;

const clamp = (value: number, low: number, high: number): number => Math.min(Math.max(low, high), Math.max(low, value));

export function padHeight(look: Look): number {
  const { key, padInset } = MEASURES[look];
  return PAD_ROWS * key + 2 * padInset;
}

export function layoutOf({ width, height, graph, keypad, look, split }: LayoutInput): Layout {
  const { bar, row } = MEASURES[look];
  const high = padHeight(look);
  const beside = keypad && width >= BESIDE_FROM && height < BESIDE_UNDER;
  const padWidth = !keypad ? 0 : beside ? Math.round(clamp(width * 0.42, 320, 420)) : width;
  const mainWidth = beside ? width - padWidth : width;
  const mainHeight = Math.max(0, keypad && !beside ? height - high : height);
  const pad = !keypad ? 'none' : beside ? 'beside' : 'below';
  if (!graph) return { arrangement: 'rows', pad, padWidth, padHeight: keypad ? high : 0, graph: null, rows: { width: mainWidth, height: mainHeight } };
  const side = mainWidth >= SIDE_FROM || (mainHeight < STACK_FROM && mainWidth >= NARROWEST);
  if (side) {
    // The rows keep a column a formula fits in; the graph has the rest.
    const own = split === null ? clamp(mainWidth * 0.6, mainWidth - 420, mainWidth - Math.min(240, mainWidth / 2)) : split * mainWidth;
    const graphWidth = Math.round(clamp(own, GRAPH_LEAST, mainWidth - ROWS_LEAST));
    return {
      arrangement: 'side', pad, padWidth, padHeight: keypad ? high : 0,
      graph: { width: graphWidth, height: mainHeight }, rows: { width: mainWidth - graphWidth, height: mainHeight }
    };
  }
  // Under the graph the bar and one row are always in sight.
  const own = split === null ? mainHeight * 0.46 : split * mainHeight;
  const graphHeight = Math.round(clamp(own, Math.min(GRAPH_LEAST, mainHeight - bar - row), mainHeight - bar - row));
  return {
    arrangement: 'stacked', pad, padWidth, padHeight: keypad ? high : 0,
    graph: { width: mainWidth, height: Math.max(0, graphHeight) }, rows: { width: mainWidth, height: mainHeight - Math.max(0, graphHeight) }
  };
}

/** The share that puts the graph's edge at `place` px along the axis it shares with the rows. */
export function splitAt(layout: Layout, place: number): number {
  const whole = layout.arrangement === 'side' ? layout.rows.width + (layout.graph?.width ?? 0) : layout.rows.height + (layout.graph?.height ?? 0);
  // Side by side the graph is at the right, so its share is what lies beyond the edge.
  const share = layout.arrangement === 'side' ? (whole - place) / whole : place / whole;
  return Math.round(clamp(share, 0.05, 0.95) * 1000) / 1000;
}
