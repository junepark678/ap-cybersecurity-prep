import type { Point } from '../fit/fit';
import type { PlotEntry } from '../plot/jobs';
import type { RelationShape } from '../plot/relation';
import type { Viewport } from '../plot/viewport';
import { curveLook } from './colours';
import type { Box } from './corner';
import { linesOf } from './hit';
import { axisTicks, type AxisTicks } from './ticks';
import type { GraphTheme } from './types';

/**
 * The picture (#716): grid, axes and their numbers, shaded regions, curves, the ends of pieces, the dots of sequences
 * and tables, the points of the chosen curve, the traced point and the labels. It paints what it is given and keeps
 * nothing; every place is worked out from the view of this frame, so a curve sampled for an older view is where it
 * belongs. Lengths are CSS pixels; the context maps them to device pixels.
 */

export type Rgb = readonly [number, number, number];

/** Reads `rgb(…)` or `#rrggbb` as the browser gives a computed colour; null for anything else. */
export function readColour(text: string): Rgb | null {
  const hex = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(text.trim());
  if (hex) return [parseInt(hex[1]!, 16), parseInt(hex[2]!, 16), parseInt(hex[3]!, 16)];
  const parts = /^rgba?\(([^)]+)\)$/i.exec(text.trim())?.[1]?.split(/[\s,/]+/).map(Number);
  return parts && parts.length >= 3 && parts.slice(0, 3).every(Number.isFinite) ? [parts[0]!, parts[1]!, parts[2]!] : null;
}

const css = ([r, g, b]: Rgb, alpha = 1): string => (alpha >= 1 ? `rgb(${Math.round(r)}, ${Math.round(g)}, ${Math.round(b)})` : `rgba(${Math.round(r)}, ${Math.round(g)}, ${Math.round(b)}, ${alpha})`);
const mix = (a: Rgb, b: Rgb, share: number): Rgb => [a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share, a[2] + (b[2] - a[2]) * share];

export interface SceneRow { readonly entry: PlotEntry; readonly colour: number; readonly chosen: boolean }
export interface SceneTable { readonly points: readonly Point[]; readonly colour: number; readonly chosen: boolean }
/** A point of the chosen curve, or a hole of any (`hollow`: a ring). */
export interface SceneDot { readonly x: number; readonly y: number; readonly colour: number; readonly open: boolean; readonly hollow?: boolean }
/** Coordinates beside a point. `lift`: under a finger, so the words go well above it. `key` comes back from `paint` when the label has no place. */
export interface SceneLabel { readonly x: number; readonly y: number; readonly text: string; readonly lift?: boolean; readonly key?: string }
/** `hollow`: the curve has no value there. */
export interface SceneTrace extends SceneLabel { readonly colour: number; readonly hollow?: boolean }
/** A few words at the top left; with a colour, about that row. */
export interface SceneNote { readonly text: string; readonly colour: number | null }

export interface Scene {
  readonly width: number;
  readonly height: number;
  readonly view: Viewport;
  readonly theme: GraphTheme;
  readonly page: Rgb;
  readonly ink: Rgb;
  readonly family: string;
  /** Size of the numbers and labels, in pixels. */
  readonly type: number;
  /** `more`: stronger grid and lines. `forced`: the system's two colours only; curves are told apart by their dashes. */
  readonly contrast: 'normal' | 'more' | 'forced';
  /** The x axis counts angles: in multiples of pi, or of 90 degrees. */
  readonly angles: 'pi' | 'degrees' | null;
  readonly rows: readonly SceneRow[];
  readonly tables: readonly SceneTable[];
  readonly dots: readonly SceneDot[];
  /** The newest first. */
  readonly labels: readonly SceneLabel[];
  readonly trace: SceneTrace | null;
  readonly notes: readonly SceneNote[];
  /** Where the dashes of each row stood in the last picture: kept by the caller between frames, written here. */
  readonly dashes?: Map<string, DashMemory>;
  /** The Home button, where it lies over the picture: no number and no label is written under it (#720). */
  readonly keep?: Box | null;
}

/**
 * The dashes of a curve are counted from where its line begins, and a function's line begins at the edge of what was
 * sampled, which moves with the view. So that the dashes stay on the curve and do not crawl along it, each stretch
 * remembers one of its places and how far into the pattern that place was; the next picture counts from there.
 */
export interface DashMemory { readonly sx: number; readonly sy: number; readonly marks: readonly { readonly x: number; readonly phase: number }[] }

/** Pixels between two grid lines with a number, about. */
const SPACING = 76;
const LINE = { curve: 2.25, chosen: 3.5, border: 2.25 } as const;
const STRICT_DASH: readonly number[] = [7, 5];
/** Directions of the hatching of a region, in degrees, by colour. */
const HATCH = [45, 135, 0, 90, 22.5, 112.5] as const;
/** Largest pixel offset handed to the canvas. */
const FAR = 50_000;
const clamp = (value: number, low: number, high: number): number => Math.min(high, Math.max(low, value));

interface Frame {
  readonly ctx: CanvasRenderingContext2D;
  readonly scene: Scene;
  readonly dpr: number;
  readonly px: (x: number) => number;
  readonly py: (y: number) => number;
  readonly inks: { readonly page: string; readonly ink: string; readonly minor: string; readonly grid: string; readonly axis: string; readonly number: string; readonly rule: string };
  readonly colourOf: (index: number) => string;
}

/** The middle of a line `width` wide near `at`, moved so that its edges lie on device pixels. */
function crisp(at: number, width: number, dpr: number): number {
  const wide = Math.max(1, Math.round(width * dpr));
  return (Math.round(at * dpr - wide / 2) + wide / 2) / dpr;
}

/**
 * Paints the whole graph. `dpr` is device pixels a CSS pixel; the canvas is `width * dpr` by `height * dpr`. Returns the
 * keys of the labels that have no place any more (`placeLabels`).
 */
export function paint(ctx: CanvasRenderingContext2D, scene: Scene, dpr: number): string[] {
  const { width, height, view, page, ink } = scene;
  const strong = scene.contrast !== 'normal';
  const frame: Frame = {
    ctx, scene, dpr,
    px: x => clamp((x - view.xMin) / (view.xMax - view.xMin) * width, -FAR, FAR),
    py: y => clamp((view.yMax - y) / (view.yMax - view.yMin) * height, -FAR, FAR),
    inks: {
      page: css(page), ink: css(ink),
      minor: css(mix(page, ink, strong ? 0.14 : 0.07)), grid: css(mix(page, ink, strong ? 0.3 : 0.16)),
      axis: css(mix(page, ink, strong ? 1 : 0.62)), number: css(mix(page, ink, strong ? 1 : 0.74)), rule: css(mix(page, ink, 0.3))
    },
    colourOf: index => (scene.contrast === 'forced' ? css(ink) : curveLook(index, scene.theme).colour)
  };
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.globalAlpha = 1;
  ctx.setLineDash([]);
  ctx.fillStyle = frame.inks.page;
  ctx.fillRect(0, 0, width, height);
  const xAxis = fitted(frame);
  const yAxis = axisTicks(view.yMin, view.yMax, height, SPACING);
  grid(frame, xAxis, yAxis);
  ctx.lineJoin = 'round';
  ctx.lineCap = 'butt';
  regions(frame);
  // The chosen curve last, over the others.
  for (const row of [...scene.rows].sort((a, b) => Number(a.chosen) - Number(b.chosen))) curve(frame, row);
  // The numbers over the curves, each in a halo of the page's colour: a curve through the origin leaves its 0 to read.
  ctx.setLineDash([]);
  ctx.globalAlpha = 1;
  numbers(frame, xAxis, yAxis);
  ctx.lineJoin = 'round';
  ctx.lineCap = 'butt';
  for (const row of scene.rows) ends(frame, row);
  for (const table of scene.tables) {
    for (const point of table.points) disc(frame, point.x, point.y, table.chosen ? 5 : 4, frame.colourOf(table.colour), true);
  }
  notes(frame);
  for (const dot of scene.dots) disc(frame, dot.x, dot.y, dot.open ? 5.5 : 4.5, frame.colourOf(dot.colour), true, dot.hollow);
  if (scene.trace) disc(frame, scene.trace.x, scene.trace.y, 6.5, frame.colourOf(scene.trace.colour), true, scene.trace.hollow);
  return labels(frame);
}

/** The x axis, with fewer lines when their numbers would run into each other (1000.0005 beside 1000.001). */
function fitted(frame: Frame): AxisTicks {
  const { ctx, scene } = frame;
  ctx.font = `${scene.type}px ${scene.family}`;
  for (let spacing = SPACING; ; spacing *= 1.6) {
    const axis = axisTicks(scene.view.xMin, scene.view.xMax, scene.width, spacing, scene.angles);
    const widest = Math.max(0, ...axis.ticks.map(tick => ctx.measureText(tick.label).width));
    if (spacing > SPACING * 6 || widest + 14 <= axis.step / (scene.view.xMax - scene.view.xMin) * scene.width) return axis;
  }
}

function grid(frame: Frame, xAxis: AxisTicks, yAxis: AxisTicks): void {
  const { ctx, scene, dpr, px, py, inks } = frame;
  const { width, height, view } = scene;
  const rule = (colour: string, wide: number, xs: readonly number[], ys: readonly number[]): void => {
    ctx.strokeStyle = colour;
    ctx.lineWidth = Math.max(1, Math.round(wide * dpr)) / dpr;
    ctx.beginPath();
    for (const x of xs) { const at = crisp(px(x), wide, dpr); ctx.moveTo(at, 0); ctx.lineTo(at, height); }
    for (const y of ys) { const at = crisp(py(y), wide, dpr); ctx.moveTo(0, at); ctx.lineTo(width, at); }
    ctx.stroke();
  };
  // The lighter lines are a hair: one device pixel where a CSS pixel is two or more.
  rule(inks.minor, 0.5, xAxis.minor, yAxis.minor);
  rule(inks.grid, 1, xAxis.ticks.map(tick => tick.value), yAxis.ticks.map(tick => tick.value));
  rule(inks.axis, 1.5, view.xMin <= 0 && view.xMax >= 0 ? [0] : [], view.yMin <= 0 && view.yMax >= 0 ? [0] : []);
}

/**
 * The numbers of both axes, beside their axis; when an axis is out of sight they stand at the edge it left by. Zero is
 * written once, at the origin. A number a curve passes through stands a little aside, where none does (#720): under its
 * grid line or over it, right of its tick or left of it; with no such place it is left out. None is written under the Home
 * button either: the button takes a corner without numbers where there is one (`corner.ts`).
 */
function numbers(frame: Frame, xAxis: AxisTicks, yAxis: AxisTicks): void {
  const { ctx, scene, px, py, inks } = frame;
  const { width, height, view, type } = scene;
  const xIn = view.xMin <= 0 && view.xMax >= 0, yIn = view.yMin <= 0 && view.yMax >= 0;
  ctx.font = `${type}px ${scene.family}`;
  ctx.lineJoin = 'round';
  ctx.lineWidth = 3;
  ctx.strokeStyle = inks.page;
  ctx.fillStyle = inks.number;
  ctx.textBaseline = 'top';
  ctx.textAlign = 'left';
  // Under the x axis and left of the y axis, held inside the picture.
  const row = clamp(py(0) + 7, 4, height - type - 4);
  const widest = Math.max(0, ...yAxis.ticks.map(tick => ctx.measureText(tick.label).width));
  const column = clamp(px(0) - 6, widest + 4, width - 4);
  // The stretches of line near where the numbers stand, in pixels: four numbers each.
  const close: number[] = [];
  const sx = width / (view.xMax - view.xMin), sy = height / (view.yMax - view.yMin);
  for (const { entry } of scene.rows) {
    for (const piece of linesOf(entry)) {
      let ax = (piece[0]! - view.xMin) * sx, ay = (view.yMax - piece[1]!) * sy;
      for (let at = 2; at < piece.length; at += 2) {
        const bx = (piece[at]! - view.xMin) * sx, by = (view.yMax - piece[at + 1]!) * sy;
        if ((Math.max(ax, bx) > column - widest - 4 && Math.min(ax, bx) < column + 4) || (Math.max(ay, by) > row - 4 && Math.min(ay, by) < row + type + 4)) close.push(ax, ay, bx, by);
        ax = bx;
        ay = by;
      }
    }
  }
  /** Writes `text` at the first of the places (left, top) that no line passes through. A number whose own place is cut by the edge is left out. */
  const write = (text: string, wide: number, places: readonly (readonly [number, number])[]): void => {
    for (const [left, top] of places) {
      if (left < 2 || left + wide > width - 2 || top < 2 || top + type > height - 2) {
        if (left === places[0]![0] && top === places[0]![1]) return;
        continue;
      }
      let clear = true;
      for (let at = 0; clear && at < close.length; at += 4) {
        clear = !cut(close[at]!, close[at + 1]!, close[at + 2]!, close[at + 3]!, left - 3, top - 2, left + wide + 3, top + type + 1);
      }
      if (!clear || (scene.keep && overlap(scene.keep, { left: left - 3, top: top - 2, width: wide + 6, height: type + 3 }) > 0)) continue;
      ctx.strokeText(text, left, top);
      ctx.fillText(text, left, top);
      return;
    }
  };
  for (const tick of xAxis.ticks) {
    if (tick.value === 0 && xIn) continue;
    const wide = ctx.measureText(tick.label).width;
    const at = px(tick.value);
    write(tick.label, wide, [[at - wide / 2, row], [at + 5, row], [at - 5 - wide, row]]);
  }
  for (const tick of yAxis.ticks) {
    if (tick.value === 0 && yIn) continue;
    const at = py(tick.value) - type / 2;
    // Not over the numbers of the x axis.
    if (Math.abs(at - row) < type) continue;
    const left = column - ctx.measureText(tick.label).width;
    write(tick.label, column - left, [[left, at], [left, at + type / 2 + 5], [left, at - type / 2 - 5]]);
  }
  if (xIn && yIn && row === py(0) + 7 && column === px(0) - 6) write('0', 0, [[column - ctx.measureText('0').width, row]]);
}

/** Lines are cut this far outside the picture, in pixels: a dashed line is not dashed along what nobody sees. */
const PAD = 48;
/** Farther than this from the picture a place is held here, so that the arithmetic of a cut stays finite. */
const HELD = 1e7;

/** The part of the segment from (ax, ay) to (bx, by) inside the box, as the two shares of its length, or null. */
function cut(ax: number, ay: number, bx: number, by: number, left: number, top: number, right: number, bottom: number): readonly [number, number] | null {
  let low = 0, high = 1;
  const dx = bx - ax, dy = by - ay;
  for (const [p, q] of [[-dx, ax - left], [dx, right - ax], [-dy, ay - top], [dy, bottom - ay]] as const) {
    if (p === 0) { if (q < 0) return null; continue; }
    const share = q / p;
    if (p < 0) { if (share > high) return null; if (share > low) low = share; } else { if (share < low) return null; if (share < high) high = share; }
  }
  return [low, high];
}

let xs = new Float64Array(1024), ys = new Float64Array(1024), along = new Float64Array(1024);

/**
 * Strokes the pieces of a line, each cut to the picture. `dash` empty: one stroke. Dashed: every stretch that is in the
 * picture is stroked by itself, its pattern counted along the whole piece from `memory` (see `DashMemory`), or, for a
 * piece nothing is remembered of, from where x is zero (`anchored`) or from the piece's own start.
 */
function pieces(frame: Frame, list: readonly (readonly number[])[], dash: readonly number[], anchored: boolean, id: string): void {
  const { ctx, scene } = frame;
  const { width, height, view } = scene;
  const sx = width / (view.xMax - view.xMin), sy = height / (view.yMax - view.yMin);
  const left = -PAD, top = -PAD, right = width + PAD, bottom = height + PAD;
  const period = dash.reduce((sum, part) => sum + part, 0);
  const dashed = period > 0;
  const before = dashed && anchored ? scene.dashes?.get(id) : undefined;
  const remembered = before && Math.abs(before.sx / sx - 1) < 1e-9 && Math.abs(before.sy / sy - 1) < 1e-9 ? before.marks : [];
  const marks: { x: number; phase: number }[] = [];
  const middle = (view.xMin + view.xMax) / 2;
  if (!dashed) ctx.beginPath();
  for (const piece of list) {
    const count = piece.length / 2;
    if (count < 2) continue;
    if (count > xs.length) { xs = new Float64Array(count * 2); ys = new Float64Array(count * 2); along = new Float64Array(count * 2); }
    let length = 0;
    for (let at = 0; at < count; at += 1) {
      xs[at] = clamp((piece[2 * at]! - view.xMin) * sx, -HELD, HELD);
      ys[at] = clamp((view.yMax - piece[2 * at + 1]!) * sy, -HELD, HELD);
      if (at > 0 && dashed) length += Math.hypot(xs[at]! - xs[at - 1]!, ys[at]! - ys[at - 1]!);
      along[at] = length;
    }
    // How far into the pattern the piece begins.
    let phase = anchored ? xs[0]! - frame.px(0) : 0;
    const first = piece[0]!, last = piece[piece.length - 2]!;
    /** The length along the piece at x, for a function, whose x only grows. */
    const lengthAt = (x: number): number => {
      let low = 0, high = count - 1;
      while (high - low > 1) { const half = (low + high) >> 1; if (piece[2 * half]! <= x) low = half; else high = half; }
      const x0 = piece[2 * low]!, x1 = piece[2 * high]!;
      return along[low]! + (x1 > x0 ? (along[high]! - along[low]!) * (x - x0) / (x1 - x0) : 0);
    };
    if (dashed && anchored) {
      const mark = remembered.find(candidate => candidate.x >= first && candidate.x <= last);
      if (mark) phase = mark.phase - lengthAt(mark.x);
      const here = clamp(middle, first, last);
      marks.push({ x: here, phase: (((phase + lengthAt(here)) % period) + period) % period });
    }
    let open = false;
    const begin = (x: number, y: number, at: number): void => {
      if (dashed) {
        ctx.beginPath();
        ctx.lineDashOffset = (((phase + at) % period) + period) % period;
      }
      ctx.moveTo(x, y);
      open = true;
    };
    const finish = (): void => {
      if (open && dashed) ctx.stroke();
      open = false;
    };
    let aIn = xs[0]! >= left && xs[0]! <= right && ys[0]! >= top && ys[0]! <= bottom;
    if (aIn) begin(xs[0]!, ys[0]!, 0);
    for (let at = 1; at < count; at += 1) {
      const ax = xs[at - 1]!, ay = ys[at - 1]!, bx = xs[at]!, by = ys[at]!;
      const bIn = bx >= left && bx <= right && by >= top && by <= bottom;
      if (aIn && bIn) ctx.lineTo(bx, by);
      else {
        const part = cut(ax, ay, bx, by, left, top, right, bottom);
        if (part) {
          const span = along[at]! - along[at - 1]!;
          if (!aIn) begin(ax + (bx - ax) * part[0], ay + (by - ay) * part[0], along[at - 1]! + span * part[0]);
          ctx.lineTo(ax + (bx - ax) * part[1], ay + (by - ay) * part[1]);
          if (!bIn) finish();
        }
      }
      aIn = bIn;
    }
    finish();
  }
  if (!dashed) ctx.stroke();
  else if (anchored) scene.dashes?.set(id, { sx, sy, marks });
  ctx.lineDashOffset = 0;
}

function curve(frame: Frame, row: SceneRow): void {
  const { ctx, scene } = frame;
  const { entry } = row;
  const shape = entry.relation;
  const list = entry.curve?.segments ?? entry.path?.segments ?? shape?.boundary;
  if (!list?.length) return;
  const look = curveLook(row.colour, scene.theme, scene.contrast !== 'normal');
  const more = scene.contrast === 'normal' ? 0 : 0.75;
  ctx.strokeStyle = frame.colourOf(row.colour);
  // The border of an inequality is dashed when its points are not part of it, whatever the row's own line style.
  const dash = shape?.region ? (shape.region.strict ? STRICT_DASH : []) : look.dash;
  ctx.setLineDash([...dash]);
  ctx.lineWidth = (row.chosen ? LINE.chosen : shape?.region ? LINE.border : LINE.curve) + more;
  pieces(frame, list, dash, entry.curve !== null, entry.id);
  ctx.setLineDash([]);
}

/** The outline of everything a relation shades, as the path of the context. */
function outline(frame: Frame, shape: RelationShape): void {
  const { ctx, px, py } = frame;
  ctx.beginPath();
  for (const polygon of shape.fills) {
    ctx.moveTo(px(polygon[0]!), py(polygon[1]!));
    for (let at = 2; at < polygon.length; at += 2) ctx.lineTo(px(polygon[at]!), py(polygon[at + 1]!));
    ctx.closePath();
  }
}

/**
 * The shaded regions (#720). One region: a clean tint of its colour. Several: each hardly tinted, and the place where all
 * of them hold in a clear, stronger tint of all their colours. With more contrast and in forced colours there is no tint:
 * each region is hatched in its row's own direction, so that two regions cross where they overlap.
 */
function regions(frame: Frame): void {
  const { ctx, scene } = frame;
  const { width, height } = scene;
  const shaded = scene.rows.filter(({ entry }) => entry.relation?.region && entry.relation.fills.length && !entry.relation.coarse);
  const dark = scene.theme === 'dark';
  const wash = (alpha: number): void => {
    for (const row of shaded) {
      ctx.fillStyle = frame.colourOf(row.colour);
      ctx.globalAlpha = alpha;
      ctx.fillRect(0, 0, width, height);
    }
  };
  if (scene.contrast !== 'normal') {
    for (const row of shaded) hatch(frame, row.entry.relation!, row.colour);
    return;
  }
  for (const row of shaded) {
    ctx.save();
    outline(frame, row.entry.relation!);
    ctx.fillStyle = frame.colourOf(row.colour);
    ctx.globalAlpha = shaded.length > 1 ? (dark ? 0.07 : 0.05) : dark ? 0.22 : 0.15;
    ctx.fill();
    ctx.restore();
  }
  if (shaded.length < 2) return;
  ctx.save();
  for (const row of shaded) {
    outline(frame, row.entry.relation!);
    ctx.clip();
  }
  // Every colour once, so thin that together they are as strong as one region alone and a half.
  wash(1 - (1 - (dark ? 0.34 : 0.25)) ** (1 / shaded.length));
  ctx.restore();
}

/** The hatching of one region, for more contrast: lines in the row's own direction. */
function hatch(frame: Frame, shape: RelationShape, colour: number): void {
  const { ctx, scene } = frame;
  const { width, height } = scene;
  ctx.save();
  outline(frame, shape);
  ctx.clip();
  const radians = HATCH[((colour % HATCH.length) + HATCH.length) % HATCH.length]! * Math.PI / 180;
  const along = { x: Math.cos(radians), y: -Math.sin(radians) };
  const across = { x: -along.y, y: along.x };
  const reach = Math.hypot(width, height) / 2 + 12;
  ctx.globalAlpha = 0.9;
  ctx.strokeStyle = frame.colourOf(colour);
  ctx.lineWidth = 1;
  ctx.beginPath();
  for (let offset = -Math.ceil(reach / 12) * 12; offset <= reach; offset += 12) {
    const x = width / 2 + across.x * offset, y = height / 2 + across.y * offset;
    ctx.moveTo(x - along.x * reach, y - along.y * reach);
    ctx.lineTo(x + along.x * reach, y + along.y * reach);
  }
  ctx.stroke();
  ctx.restore();
}

/** A dot at a place of the plane; `ring` puts the page's colour around it so it stands clear of its curve. Outside the picture: nothing. */
function disc(frame: Frame, x: number, y: number, radius: number, colour: string, ring: boolean, hollow = false): void {
  const { ctx, scene, px, py, inks } = frame;
  const at = { x: px(x), y: py(y) };
  if (at.x < -radius || at.x > scene.width + radius || at.y < -radius || at.y > scene.height + radius) return;
  ctx.beginPath();
  ctx.arc(at.x, at.y, radius, 0, Math.PI * 2);
  if (hollow) {
    ctx.fillStyle = inks.page;
    ctx.fill();
    ctx.strokeStyle = colour;
    ctx.lineWidth = 2;
    ctx.stroke();
    return;
  }
  ctx.fillStyle = colour;
  ctx.fill();
  if (ring) {
    ctx.strokeStyle = inks.page;
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }
}

/** The ends of pieces and of paths, closed (a dot) or open (a ring), and the terms of a sequence. */
function ends(frame: Frame, row: SceneRow): void {
  const { entry } = row;
  const colour = frame.colourOf(row.colour);
  const marks = [...(entry.marks?.marks ?? []), ...(entry.path?.ends ?? [])];
  // Closed after open, so that where the two meet the dot shows.
  for (const mark of [...marks].sort((a, b) => Number(a.closed) - Number(b.closed))) disc(frame, mark.x, mark.y, 4, colour, true, !mark.closed);
  for (const term of entry.sequence?.terms ?? []) disc(frame, term.n, term.y, row.chosen ? 4.5 : 3.75, colour, true);
}

/** A row that is sampled and has nothing to show for it: its line and a few words, at the top left. */
function notes(frame: Frame): void {
  const { ctx, scene, inks } = frame;
  ctx.font = `${scene.type}px ${scene.family}`;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  let top = 10;
  for (const note of scene.notes.slice(0, 4)) {
    const wide = ctx.measureText(note.text).width;
    const left = note.colour === null ? 12 : 40;
    ctx.fillStyle = inks.page;
    ctx.globalAlpha = 0.9;
    ctx.fillRect(8, top - 2, wide + left, scene.type + 8);
    ctx.globalAlpha = 1;
    if (note.colour !== null) {
      ctx.strokeStyle = frame.colourOf(note.colour);
      ctx.lineWidth = LINE.curve;
      ctx.setLineDash([...curveLook(note.colour, scene.theme, scene.contrast !== 'normal').dash]);
      ctx.beginPath();
      ctx.moveTo(12, top + scene.type / 2 + 2);
      ctx.lineTo(34, top + scene.type / 2 + 2);
      ctx.stroke();
      ctx.setLineDash([]);
    }
    ctx.fillStyle = inks.number;
    ctx.fillText(note.text, left, top + scene.type / 2 + 2);
    top += scene.type + 12;
  }
}

const overlap = (a: Box, b: Box): number =>
  Math.max(0, Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top));

/** How far a place is from a box; nothing inside it. */
const away = (box: Box, x: number, y: number): number => Math.hypot(Math.max(box.left - x, 0, x - box.left - box.width), Math.max(box.top - y, 0, y - box.top - box.height));

interface Item { readonly x: number; readonly y: number; readonly width: number; readonly height: number; readonly lift?: boolean }

/**
 * Where the labels go (#720): each beside its own point, inside the picture, never on another label, and only where its own
 * dot is the nearest of all `dots` to it, so that nobody reads it for a neighbour's. The first item is the newest and takes
 * its place first; a later one that has no such place is left out (null). The first, with nothing else to give way to it,
 * takes the place that is least near a neighbour. A label under a finger (`lift`) stands well above it instead, wherever
 * that is free. No label lies on `keep`, the Home button. Undefined for a point that is out of the picture. Exported for its test.
 */
export function placeLabels(
  items: readonly Item[], width: number, height: number, dots: readonly { readonly x: number; readonly y: number }[] = [], keep: Box | null = null
): (Box | null | undefined)[] {
  const placed: Box[] = keep ? [keep] : [];
  return items.map((item, index) => {
    if (item.x < 0 || item.x > width || item.y < 0 || item.y > height) return undefined;
    const near = 10, far = 44, wide = item.width, tall = item.height;
    const spots: (readonly [number, number])[] = item.lift
      ? [[-wide / 2, -far - tall], [far, -tall / 2], [-far - wide, -tall / 2], [-wide / 2, far]]
      // The four corners, then above and below it, further left or right, then its two sides.
      : [[near, -near - tall], [near, near], [-near - wide, -near - tall], [-near - wide, near],
        ...[0.5, 0.3, 0.7, 0.15, 0.85].flatMap(share => [[-wide * share, -near - tall - 4], [-wide * share, near + 4]] as const),
        [near + 4, -tall / 2], [-near - 4 - wide, -tall / 2]];
    const others = dots.filter(dot => Math.abs(dot.x - item.x) > 1 || Math.abs(dot.y - item.y) > 1);
    let best: Box | null = null;
    let most = -Infinity;
    for (const [dx, dy] of spots) {
      const box: Box = {
        left: clamp(item.x + dx, 4, Math.max(4, width - wide - 4)), top: clamp(item.y + dy, 4, Math.max(4, height - tall - 4)), width: wide, height: tall
      };
      if (placed.some(other => overlap(box, other) > 0)) continue;
      const own = away(box, item.x, item.y);
      // How much nearer its own dot is than any other; a label on its own dot is as bad as can be.
      const clear = own >= 7 ? Math.min(far, ...others.map(dot => away(box, dot.x, dot.y))) - own : -far;
      if (item.lift ? own >= 30 : clear >= 2) { best = box; break; }
      if (index === 0 && clear > most) { best = box; most = clear; }
    }
    if (best) placed.push(best);
    return best;
  });
}

/** Draws the labels and returns the keys of those that have no place among the other labels: they are gone. */
function labels(frame: Frame): string[] {
  const { ctx, scene, px, py, inks } = frame;
  ctx.font = `${scene.type}px ${scene.family}`;
  const tall = scene.type + 12;
  const sized = (label: SceneLabel): Item & { readonly label: SceneLabel } =>
    ({ label, x: px(label.x), y: py(label.y), width: Math.ceil(ctx.measureText(label.text).width) + 16, height: tall, lift: label.lift });
  // A label whose point is out of the picture waits there; the others must have a place among themselves.
  let shown = scene.labels.map(sized);
  const trace = scene.trace?.text ? sized(scene.trace) : null;
  const dots = [...scene.dots, ...scene.labels, ...(scene.trace ? [scene.trace] : [])].map(dot => ({ x: px(dot.x), y: py(dot.y) }));
  let boxes = placeLabels(shown, scene.width, scene.height, dots, scene.keep);
  const gone = shown.filter((_, index) => boxes[index] === null).map(item => item.label.key ?? '');
  // The traced point's label comes before all of them, and one it leaves no room for is only out of sight meanwhile.
  if (trace) {
    shown = [trace, ...shown.filter((_, index) => boxes[index])];
    boxes = placeLabels(shown, scene.width, scene.height, dots, scene.keep);
  }
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  for (const [index, box] of boxes.entries()) {
    if (!box) continue;
    ctx.beginPath();
    ctx.roundRect(box.left + 0.5, box.top + 0.5, box.width - 1, box.height - 1, 7);
    ctx.fillStyle = inks.page;
    ctx.globalAlpha = 0.94;
    ctx.fill();
    ctx.globalAlpha = 1;
    ctx.strokeStyle = inks.rule;
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.fillStyle = inks.ink;
    ctx.fillText(shown[index]!.label.text, box.left + 8, box.top + box.height / 2 + 0.5);
  }
  return gone;
}
