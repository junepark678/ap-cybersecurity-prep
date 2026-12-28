import type { PlotEntry } from '../plot/jobs';
import type { PlotRect, Viewport } from '../plot/viewport';

/**
 * What is under a finger (#716): the nearest place on a drawn curve, and the place on a curve above a given x. Read
 * from what was sampled, so it is where the picture is. Lengths are pixels of the graph.
 */

export interface Place { readonly x: number; readonly y: number }
/** `piece` and `at`: the place is on the stretch that ends at point `at` of that piece, `share` of the way along its `length` pixels. */
export interface Near extends Place { readonly id: string; readonly distance: number; readonly piece: number; readonly at: number; readonly share: number; readonly length: number }

/** The lines of a row: a function's curve, a path, or the border of a relation. */
export const linesOf = (entry: PlotEntry | null): readonly (readonly number[])[] => entry?.curve?.segments ?? entry?.path?.segments ?? entry?.relation?.boundary ?? [];

/** Whether a row is a function of x, whose traced point stays above the finger; a path or a border is followed by the nearest place. */
export const followsX = (entry: PlotEntry): boolean => entry.curve !== null;

/** The place on the lines of `entry` nearest the pixel (px, py), with its distance in pixels; null when it has no line. */
export function nearestOn(entry: PlotEntry, view: Viewport, size: PlotRect, px: number, py: number): Near | null {
  const sx = size.width / (view.xMax - view.xMin), sy = size.height / (view.yMax - view.yMin);
  let best: Near | null = null;
  for (const [index, piece] of linesOf(entry).entries()) {
    let ax = (piece[0]! - view.xMin) * sx, ay = (view.yMax - piece[1]!) * sy;
    if (piece.length === 2) {
      const distance = Math.hypot(ax - px, ay - py);
      if (!best || distance < best.distance) best = { id: entry.id, x: piece[0]!, y: piece[1]!, distance, piece: index, at: 0, share: 0, length: 0 };
    }
    for (let at = 2; at < piece.length; at += 2) {
      const bx = (piece[at]! - view.xMin) * sx, by = (view.yMax - piece[at + 1]!) * sy;
      const dx = bx - ax, dy = by - ay;
      const length = dx * dx + dy * dy;
      const share = length > 0 ? Math.min(1, Math.max(0, ((px - ax) * dx + (py - ay) * dy) / length)) : 0;
      const distance = Math.hypot(ax + dx * share - px, ay + dy * share - py);
      if (!best || distance < best.distance) {
        best = {
          id: entry.id, distance, piece: index, at: at / 2, share, length: Math.sqrt(length),
          x: piece[at - 2]! + (piece[at]! - piece[at - 2]!) * share, y: piece[at - 1]! + (piece[at + 1]! - piece[at - 1]!) * share
        };
      }
      ax = bx;
      ay = by;
    }
  }
  return best;
}

/** The row whose line is nearest the pixel, if one is within `reach` pixels. A row in `first` wins when it is within reach too. */
export function nearestRow(entries: Iterable<PlotEntry>, view: Viewport, size: PlotRect, px: number, py: number, reach: number, first: string | null = null): Near | null {
  let best: Near | null = null;
  for (const entry of entries) {
    const near = nearestOn(entry, view, size, px, py);
    if (!near || near.distance > reach) continue;
    if (near.id === first) return near;
    if (!best || near.distance < best.distance) best = near;
  }
  return best;
}

/**
 * The place on a function's curve at `x`, or at the nearest x that has a value when `x` is in a gap or past an end. Null
 * for a row with no curve.
 */
export function placeAbove(entry: PlotEntry, x: number): Place | null {
  let best: Place | null = null;
  let away = Infinity;
  for (const piece of entry.curve?.segments ?? []) {
    const first = piece[0]!, last = piece[piece.length - 2]!;
    if (x >= first && x <= last) {
      let low = 0, high = piece.length / 2 - 1;
      while (high - low > 1) {
        const middle = (low + high) >> 1;
        if (piece[2 * middle]! <= x) low = middle; else high = middle;
      }
      const x0 = piece[2 * low]!, x1 = piece[2 * high]!, y0 = piece[2 * low + 1]!, y1 = piece[2 * high + 1]!;
      return { x, y: x1 === x0 ? y0 : y0 + (y1 - y0) * (x - x0) / (x1 - x0) };
    }
    const end = x < first ? { x: first, y: piece[1]! } : { x: last, y: piece[piece.length - 1]! };
    if (Math.abs(end.x - x) < away) { best = end; away = Math.abs(end.x - x); }
  }
  return best;
}
