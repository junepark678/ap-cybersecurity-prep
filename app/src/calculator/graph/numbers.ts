import type { Viewport } from '../plot/viewport';
import type { Box } from './corner';
import { axisTicks, type AxisTicks } from './ticks';

/**
 * The numbers of the two axes (#720): which lines an axis has, so that its scale can be read, and where each number
 * stands. Nothing here draws; `measure` is the width of a text in the font of the numbers, in pixels.
 */

/** About this many pixels between two lines with a number. */
export const SPACING = 76;

const clamp = (value: number, low: number, high: number): number => Math.min(high, Math.max(low, value));

const overlaps = (a: Box, b: Box): boolean => a.left < b.left + b.width && b.left < a.left + a.width && a.top < b.top + b.height && b.top < a.top + a.height;

export interface NumberFrame {
  readonly view: Viewport;
  readonly width: number;
  readonly height: number;
  /** The size of the type, in pixels. */
  readonly type: number;
  readonly angles?: 'pi' | 'degrees' | null;
  readonly measure: (text: string) => number;
}

/** A number as written: its text and the left top of its place. */
export interface WrittenNumber { readonly axis: 'x' | 'y' | 'origin'; readonly value: number; readonly text: string; readonly left: number; readonly top: number }

const px = (frame: NumberFrame, x: number): number => (x - frame.view.xMin) / (frame.view.xMax - frame.view.xMin) * frame.width;
const py = (frame: NumberFrame, y: number): number => (frame.view.yMax - y) / (frame.view.yMax - frame.view.yMin) * frame.height;

/** The row of the numbers of the x axis: under it, held inside the picture. */
const numberRow = (frame: NumberFrame): number => clamp(py(frame, 0) + 7, 4, frame.height - frame.type - 4);

/** How many numbers of an axis, zero aside, have their place whole inside the picture: what its scale is read from. */
function inside(frame: NumberFrame, axis: AxisTicks, along: 'x' | 'y'): number {
  const row = numberRow(frame);
  return axis.ticks.filter(tick => {
    if (tick.value === 0) return false;
    if (along === 'x') {
      const wide = frame.measure(tick.label), at = px(frame, tick.value);
      return at - wide / 2 >= 2 && at + wide / 2 <= frame.width - 2;
    }
    const top = py(frame, tick.value) - frame.type / 2;
    return top >= 2 && top + frame.type <= frame.height - 2 && Math.abs(top - row) >= frame.type;
  }).length;
}

/**
 * The lines of both axes. The x axis has fewer when their numbers would run into each other (1000.0005 beside 1000.001).
 * An axis with fewer than two numbers inside the picture, zero aside, has no scale to read (a graph 200 pixels wide from -10
 * to 10, whose step of 10 puts both at the edges): its lines are then taken twice or four times as near, as far as that
 * brings more numbers in.
 */
export function axesOf(frame: NumberFrame): { xAxis: AxisTicks; yAxis: AxisTicks } {
  const { view, width, height, type } = frame;
  const pick = (along: 'x' | 'y', make: (spacing: number) => AxisTicks): AxisTicks => {
    let best = make(SPACING), most = inside(frame, best, along);
    for (let spacing = SPACING / 2; most < 2 && spacing >= SPACING / 4; spacing /= 2) {
      const axis = make(spacing), count = inside(frame, axis, along);
      if (count > most) { best = axis; most = count; }
    }
    return best;
  };
  const xAxis = pick('x', start => {
    for (let spacing = start; ; spacing *= 1.6) {
      const axis = axisTicks(view.xMin, view.xMax, width, spacing, frame.angles ?? null);
      const widest = Math.max(0, ...axis.ticks.map(tick => frame.measure(tick.label)));
      if (spacing > SPACING * 6 || widest + 14 <= axis.step / (view.xMax - view.xMin) * width) return axis;
    }
  });
  return { xAxis, yAxis: pick('y', spacing => axisTicks(view.yMin, view.yMax, height, Math.max(spacing, type + 8))) };
}

/** The part of the segment from (ax, ay) to (bx, by) inside the box, as the two shares of its length, or null. */
export function cut(ax: number, ay: number, bx: number, by: number, left: number, top: number, right: number, bottom: number): readonly [number, number] | null {
  let low = 0, high = 1;
  const dx = bx - ax, dy = by - ay;
  for (const [p, q] of [[-dx, ax - left], [dx, right - ax], [-dy, ay - top], [dy, bottom - ay]] as const) {
    if (p === 0) { if (q < 0) return null; continue; }
    const share = q / p;
    if (p < 0) { if (share > high) return null; if (share > low) low = share; } else { if (share < low) return null; if (share < high) high = share; }
  }
  return [low, high];
}

/**
 * Where the numbers of both axes stand: beside their axis; when an axis is out of sight, at the edge it left by. Zero is
 * written once, at the origin. A number a curve passes through stands a little aside, where none does: under its grid line
 * or over it, right of its tick or left of it; then on the other side of its axis, over the x axis or right of the y axis;
 * with no such place it is left out. None stands on another, or on `keep`, the Home button. `lines` are the curves as they
 * are drawn, each x and y in turn, in units of the graph.
 */
export function placeNumbers(
  frame: NumberFrame, xAxis: AxisTicks, yAxis: AxisTicks, lines: readonly (readonly number[])[], keep: Box | null = null
): WrittenNumber[] {
  const { width, height, view, type, measure } = frame;
  const xIn = view.xMin <= 0 && view.xMax >= 0, yIn = view.yMin <= 0 && view.yMax >= 0;
  const zeroX = px(frame, 0), zeroY = py(frame, 0);
  // Under the x axis and left of the y axis, held inside the picture.
  const row = numberRow(frame);
  const widest = Math.max(0, ...yAxis.ticks.map(tick => measure(tick.label)));
  const column = clamp(zeroX - 6, widest + 4, width - 4);
  // The other side of each axis, where the axis is in sight and has room there.
  const over = yIn && row === zeroY + 7 && zeroY - 7 - type >= 4 ? zeroY - 7 - type : null;
  const right = xIn && column === zeroX - 6 && zeroX + 6 + widest <= width - 4 ? zeroX + 6 : null;
  // The stretches of line near where the numbers stand, in pixels: four numbers each.
  const close: number[] = [];
  const sx = width / (view.xMax - view.xMin), sy = height / (view.yMax - view.yMin);
  const top = (over ?? row) - 4, bottom = row + type + 4, from = column - widest - 4, to = right === null ? column + 4 : right + widest + 4;
  for (const piece of lines) {
    let ax = (piece[0]! - view.xMin) * sx, ay = (view.yMax - piece[1]!) * sy;
    for (let at = 2; at < piece.length; at += 2) {
      const bx = (piece[at]! - view.xMin) * sx, by = (view.yMax - piece[at + 1]!) * sy;
      if ((Math.max(ax, bx) > from && Math.min(ax, bx) < to) || (Math.max(ay, by) > top && Math.min(ay, by) < bottom)) close.push(ax, ay, bx, by);
      ax = bx;
      ay = by;
    }
  }
  const taken: Box[] = keep ? [keep] : [];
  const written: WrittenNumber[] = [];
  /** Takes the first of the places (left, top) that no line passes through and no number has. A number whose own place is cut by the edge is left out. */
  const write = (axis: WrittenNumber['axis'], value: number, text: string, wide: number, places: readonly (readonly [number, number])[]): void => {
    for (const [left, top] of places) {
      if (left < 2 || left + wide > width - 2 || top < 2 || top + type > height - 2) {
        if (left === places[0]![0] && top === places[0]![1]) return;
        continue;
      }
      let clear = true;
      for (let at = 0; clear && at < close.length; at += 4) {
        clear = !cut(close[at]!, close[at + 1]!, close[at + 2]!, close[at + 3]!, left - 3, top - 2, left + wide + 3, top + type + 1);
      }
      const box: Box = { left: left - 3, top: top - 2, width: wide + 6, height: type + 3 };
      if (!clear || taken.some(other => overlaps(other, box))) continue;
      taken.push(box);
      written.push({ axis, value, text, left, top });
      return;
    }
  };
  // Zero first: no other number takes its place.
  if (xIn && yIn && row === zeroY + 7 && column === zeroX - 6) write('origin', 0, '0', 0, [[column - measure('0'), row]]);
  for (const tick of xAxis.ticks) {
    if (tick.value === 0 && xIn) continue;
    const wide = measure(tick.label);
    const at = px(frame, tick.value);
    const beside = (line: number): (readonly [number, number])[] => [[at - wide / 2, line], [at + 5, line], [at - 5 - wide, line]];
    write('x', tick.value, tick.label, wide, [...beside(row), ...(over === null ? [] : beside(over))]);
  }
  for (const tick of yAxis.ticks) {
    if (tick.value === 0 && yIn) continue;
    const at = py(frame, tick.value) - type / 2;
    // Not over the numbers of the x axis.
    if (Math.abs(at - row) < type) continue;
    const wide = measure(tick.label);
    const beside = (left: number): (readonly [number, number])[] => [[left, at], [left, at + type / 2 + 5], [left, at - type / 2 - 5]];
    write('y', tick.value, tick.label, wide, [...beside(column - wide), ...(right === null ? [] : beside(right))]);
  }
  return written;
}
