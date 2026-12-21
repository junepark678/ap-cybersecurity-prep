import type { Point } from '../fit/fit';
import { clamp, formatNumber, tidy, tidyFine } from './numbers';
import type { PlotEntry } from './jobs';
import type { PointKind } from './points';
import { ticksFor, tickLabel, type Ticks } from './ticks';
import { xToPx, yToPx, type PlotRect, type Viewport } from './viewport';

/**
 * Canvas 2D drawing of the graph (ADR 0004 section 1). Nothing here measures or schedules; it paints what it is
 * given. Colours alone never tell two curves apart: each curve also has its own dash pattern, and is named at its
 * right end, in the legend and in the readouts (`curveStyle`).
 */

/** What of a 2D context the drawing uses, so a test can supply a recorder. */
export type Context2D = Pick<CanvasRenderingContext2D,
  'save' | 'restore' | 'beginPath' | 'moveTo' | 'lineTo' | 'stroke' | 'fill' | 'arc' | 'rect' | 'clip' | 'fillRect' | 'strokeRect'
  | 'fillText' | 'strokeText' | 'setLineDash' | 'setTransform' | 'clearRect' | 'measureText'> & {
  fillStyle: CanvasRenderingContext2D['fillStyle'];
  strokeStyle: CanvasRenderingContext2D['strokeStyle'];
  lineWidth: number;
  lineJoin: CanvasLineJoin;
  lineCap: CanvasLineCap;
  font: string;
  textAlign: CanvasTextAlign;
  textBaseline: CanvasTextBaseline;
};

/** Space around the plot area for tick labels and axis names, in CSS pixels. */
export const MARGINS = { left: 60, right: 18, top: 14, bottom: 34 } as const;

export interface CanvasSize { readonly width: number; readonly height: number }

export const plotRectOf = (size: CanvasSize): PlotRect =>
  ({ width: Math.max(1, size.width - MARGINS.left - MARGINS.right), height: Math.max(1, size.height - MARGINS.top - MARGINS.bottom) });

export interface CurveStyle { readonly colour: string; readonly dash: readonly number[]; readonly width: number }

/**
 * Eight curve styles. Every colour is at least 4.5:1 against white, and every dash pattern differs, so a curve is
 * identifiable in greyscale or with colour-blindness (and the name is drawn at the curve's end as well).
 */
export const CURVE_STYLES: readonly CurveStyle[] = [
  { colour: '#00569e', dash: [], width: 2.5 },
  { colour: '#b03a00', dash: [10, 5], width: 2.5 },
  { colour: '#17703f', dash: [2, 4], width: 3 },
  { colour: '#7a2a86', dash: [14, 4, 3, 4], width: 2.5 },
  { colour: '#5b5b5b', dash: [6, 3], width: 2.5 },
  { colour: '#8a5a00', dash: [18, 6], width: 2.5 },
  { colour: '#a1195f', dash: [1, 3], width: 3 },
  { colour: '#006b7a', dash: [5, 2, 1, 2], width: 2.5 }
];
export const curveStyle = (index: number): CurveStyle => CURVE_STYLES[index % CURVE_STYLES.length]!;

export const PAINT = { page: '#ffffff', ink: '#1c1c1c', grid: '#dcdcdc', axis: '#1c1c1c', text: '#2e2e2e', frame: '#767676', halo: '#ffffff' } as const;

/** Largest pixel offset handed to the canvas; a larger y is drawn at this distance, far outside any view. */
const DRAW_CLAMP = 50_000;

export interface TraceMarker {
  readonly x: number;
  /** Undefined where the traced function has no value at x: the marker then stands on the x axis line only. */
  readonly y: number | undefined;
  readonly style: CurveStyle;
  readonly label: string;
  /** The readout drawn beside the point, `f(x): (1.5, 2.25)`, with the digits the view calls for. */
  readonly text: string;
}

/** A point found on a curve (#349): its place, what it is (which sets the marker's shape) and its curve's style. */
export interface PointMarker {
  readonly x: number;
  readonly y: number;
  readonly kind: PointKind;
  readonly style: CurveStyle;
  readonly selected: boolean;
}

export interface DrawInput {
  readonly size: CanvasSize;
  readonly view: Viewport;
  readonly entries: readonly PlotEntry[];
  /** Position of each entry in the original function list, for stable styles when some rows are hidden. */
  readonly styleIndex: readonly number[];
  readonly trace: TraceMarker | null;
  /** The points listed by the panel, marked on their curves; none by default. */
  readonly points?: readonly PointMarker[];
  /** The paired data (#375), drawn as dots; none by default. */
  readonly scatter?: readonly Point[];
  readonly fontFamily: string;
}

/** Paints the whole graph. The context's transform must already map CSS pixels to device pixels. */
export function drawGraph(ctx: Context2D, input: DrawInput): void {
  const { size, view } = input;
  const rect = plotRectOf(size);
  ctx.clearRect(0, 0, size.width, size.height);
  ctx.fillStyle = PAINT.page;
  ctx.fillRect(0, 0, size.width, size.height);
  drawAxes(ctx, view, rect, input.fontFamily);

  ctx.save();
  ctx.beginPath();
  ctx.rect(MARGINS.left, MARGINS.top, rect.width, rect.height);
  ctx.clip();
  ctx.lineJoin = 'round';
  ctx.lineCap = 'butt';
  const labels: EndLabel[] = [];
  for (const [position, entry] of input.entries.entries()) {
    if (!entry.curve) continue;
    const style = curveStyle(input.styleIndex[position] ?? position);
    drawCurve(ctx, view, rect, entry, style);
    const end = lastVisible(entry.curve.segments, view);
    if (end) labels.push({ text: entry.label, colour: style.colour, x: MARGINS.left + clamp(xToPx(view, rect, end.x), -DRAW_CLAMP, DRAW_CLAMP), y: MARGINS.top + clamp(yToPx(view, rect, end.y), -DRAW_CLAMP, DRAW_CLAMP) });
  }
  ctx.fillStyle = PAINT.axis;
  for (const { x, y } of input.scatter ?? []) {
    if (x < view.xMin || x > view.xMax || y < view.yMin || y > view.yMax) continue;
    ctx.beginPath();
    ctx.arc(MARGINS.left + xToPx(view, rect, x), MARGINS.top + yToPx(view, rect, y), 4, 0, 2 * Math.PI);
    ctx.fill();
  }
  drawEndLabels(ctx, rect, labels, input.fontFamily);
  if (input.points?.length) drawPoints(ctx, view, rect, input.points);
  if (input.trace) drawTrace(ctx, view, rect, input.trace, input.fontFamily);
  ctx.restore();

  ctx.strokeStyle = PAINT.frame;
  ctx.lineWidth = 1;
  ctx.setLineDash([]);
  ctx.strokeRect(MARGINS.left - 0.5, MARGINS.top - 0.5, rect.width + 1, rect.height + 1);
}

/**
 * Tick positions with about `target` ticks, fewer when their labels (which grow with zoom depth: 1000.0005) would run
 * into one another. The font must already be set on `ctx`.
 */
function fitTicks(ctx: Context2D, low: number, high: number, target: number, extent: number): Ticks {
  for (let want = target; ; want -= 1) {
    const ticks = ticksFor(low, high, want);
    if (want <= 2) return ticks;
    const widest = Math.max(0, ...ticks.values.map(value => ctx.measureText(tickLabel(value, ticks.step)).width));
    // The last label is moved in from the edge when it is wider than the margin beside it, and needs that much more room.
    if (widest + 14 + Math.max(0, widest / 2 - MARGINS.right + 1) <= ticks.step / (high - low) * extent) return ticks;
  }
}

function drawAxes(ctx: Context2D, view: Viewport, rect: PlotRect, fontFamily: string): void {
  const left = MARGINS.left;
  const top = MARGINS.top;
  ctx.font = `12px ${fontFamily}`;
  const xTicks = fitTicks(ctx, view.xMin, view.xMax, Math.max(2, Math.floor(rect.width / 70)), rect.width);
  const yTicks = ticksFor(view.yMin, view.yMax, Math.max(2, Math.floor(rect.height / 45)));
  ctx.fillStyle = PAINT.text;
  ctx.strokeStyle = PAINT.grid;
  ctx.lineWidth = 1;
  ctx.setLineDash([]);
  ctx.textBaseline = 'top';
  ctx.textAlign = 'center';
  for (const value of xTicks.values) {
    const at = left + Math.round(xToPx(view, rect, value)) + 0.5;
    ctx.beginPath();
    ctx.moveTo(at, top);
    ctx.lineTo(at, top + rect.height);
    ctx.stroke();
    // A long label (1000.001) at the last tick would run off the canvas: it is set to end at the edge instead.
    const text = tickLabel(value, xTicks.step);
    const half = ctx.measureText(text).width / 2;
    const edge = left + rect.width + MARGINS.right - 1;
    ctx.textAlign = at + half > edge ? 'right' : at - half < 1 ? 'left' : 'center';
    ctx.fillText(text, ctx.textAlign === 'right' ? Math.min(at + half, edge) : ctx.textAlign === 'left' ? Math.max(at - half, 1) : at, top + rect.height + 6);
  }
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'right';
  // Labels with many digits (a view a thousandth tall far from zero) are set smaller before they would leave the margin; if
  // even the smallest type does not fit (y from 100000000 to 100000000.2), the labels are measured from a round number
  // and that number is named once, beside the y: nothing is ever cut off at the edge of the canvas.
  const room = left - 8;
  let yLabels = yTicks.values.map(value => tickLabel(value, yTicks.step));
  const widest = (size: number): number => {
    ctx.font = `${size}px ${fontFamily}`;
    return Math.max(0, ...yLabels.map(label => ctx.measureText(label).width));
  };
  const fitted = (): number => {
    const wide = widest(12);
    return wide > room ? Math.max(Y_LABEL_SMALLEST, Math.floor(12 * room / wide)) : 12;
  };
  let offset: number | null = null;
  let labelSize = fitted();
  if (widest(labelSize) > room) {
    offset = yOffsetOf(view);
    yLabels = yTicks.values.map(value => tickLabel(tidyFine(value - offset!), yTicks.step));
    labelSize = fitted();
  }
  ctx.font = `${labelSize}px ${fontFamily}`;
  for (const [index, value] of yTicks.values.entries()) {
    const at = top + Math.round(yToPx(view, rect, value)) + 0.5;
    ctx.beginPath();
    ctx.moveTo(left, at);
    ctx.lineTo(left + rect.width, at);
    ctx.stroke();
    ctx.fillText(yLabels[index]!, left - 6, at);
  }
  // The axes themselves, where they cross the view.
  ctx.strokeStyle = PAINT.axis;
  ctx.lineWidth = 1.5;
  if (view.xMin <= 0 && view.xMax >= 0) {
    const at = left + Math.round(xToPx(view, rect, 0)) + 0.5;
    ctx.beginPath();
    ctx.moveTo(at, top);
    ctx.lineTo(at, top + rect.height);
    ctx.stroke();
  }
  if (view.yMin <= 0 && view.yMax >= 0) {
    const at = top + Math.round(yToPx(view, rect, 0)) + 0.5;
    ctx.beginPath();
    ctx.moveTo(left, at);
    ctx.lineTo(left + rect.width, at);
    ctx.stroke();
  }
  // Axis names: x at the lower right, y at the upper left, both in the margins.
  ctx.fillStyle = PAINT.ink;
  ctx.font = `italic 600 14px ${fontFamily}`;
  ctx.textAlign = 'right';
  ctx.textBaseline = 'bottom';
  ctx.fillText('x', left + rect.width, top + rect.height + MARGINS.bottom + 2);
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';
  ctx.fillText('y', 4, 0);
  if (offset !== null) {
    // Below the x labels, at the lower left: the upper left is where the top y label stands.
    ctx.font = `12px ${fontFamily}`;
    ctx.fillStyle = PAINT.text;
    ctx.textBaseline = 'bottom';
    ctx.fillText(`y labels are ${offset < 0 ? '-' : '+'} ${formatNumber(Math.abs(offset), 15)}`, left, top + rect.height + MARGINS.bottom + 2);
  }
}

/** The smallest type size of a y label. */
const Y_LABEL_SMALLEST = 9;

/**
 * A round number near the middle of the view's y, a power of ten or two above its height, so that what is left of each
 * tick (`y - offset`) is a small number with the few digits the view can tell apart.
 */
function yOffsetOf(view: Viewport): number {
  const span = view.yMax - view.yMin;
  const unit = 10 ** (Math.ceil(Math.log10(span)) + 1);
  return tidy(Math.round((view.yMin + view.yMax) / 2 / unit) * unit);
}

function drawCurve(ctx: Context2D, view: Viewport, rect: PlotRect, entry: PlotEntry, style: CurveStyle): void {
  const curve = entry.curve!;
  const px = (x: number): number => MARGINS.left + clamp(xToPx(view, rect, x), -DRAW_CLAMP, DRAW_CLAMP);
  const py = (y: number): number => MARGINS.top + clamp(yToPx(view, rect, y), -DRAW_CLAMP, DRAW_CLAMP);
  ctx.strokeStyle = style.colour;
  ctx.lineWidth = style.width;
  ctx.setLineDash([...style.dash]);
  ctx.beginPath();
  // One subpath per segment: a break is a new moveTo, so no line is ever drawn across an undefined point.
  for (const segment of curve.segments) {
    ctx.moveTo(px(segment[0]!), py(segment[1]!));
    for (let at = 2; at < segment.length; at += 2) ctx.lineTo(px(segment[at]!), py(segment[at + 1]!));
  }
  ctx.stroke();
  ctx.setLineDash([]);
}

/** A curve's name and where its right-hand visible end is, in canvas pixels. */
interface EndLabel { readonly text: string; readonly colour: string; readonly x: number; readonly y: number }

/** Height one end label takes, and the gap kept between two. */
const LABEL_HEIGHT = 14;

/**
 * Each curve's name at its right-hand end, so it can be told apart without its colour or dash. Names that would
 * overlap (two curves ending together, or a long name beside a short one) are stacked downwards, never printed over
 * one another, and the stack is moved back up if it would leave the plot.
 */
function drawEndLabels(ctx: Context2D, rect: PlotRect, labels: readonly EndLabel[], fontFamily: string): void {
  ctx.font = `600 12px ${fontFamily}`;
  ctx.textBaseline = 'bottom';
  const right = MARGINS.left + rect.width;
  const top = MARGINS.top + LABEL_HEIGHT;
  const bottom = MARGINS.top + rect.height - 2;
  const placed: { text: string; colour: string; left: number; right: number; y: number; align: CanvasTextAlign; anchor: number }[] = [];
  for (const label of [...labels].sort((a, b) => a.y - b.y)) {
    const width = ctx.measureText(label.text).width;
    const nearEdge = label.x + width + 10 > right;
    const anchor = label.x + (nearEdge ? -6 : 6);
    const left = nearEdge ? anchor - width : anchor;
    // Whole pixels, so `other.y + LABEL_HEIGHT` is exact: with fractions, y can sit 13.99999999999994 from a label,
    // be moved to a value that rounds back to itself, and be moved again for ever.
    let y = Math.round(clamp(label.y - 6, top, bottom));
    // Move down past every label this one would touch; the list is short (at most eight curves).
    for (let again = true; again;) {
      again = false;
      for (const other of placed) {
        if (left < other.right && left + width > other.left && Math.abs(y - other.y) < LABEL_HEIGHT) { y = other.y + LABEL_HEIGHT; again = true; }
      }
    }
    placed.push({ text: label.text, colour: label.colour, left, right: left + width, y, align: nearEdge ? 'right' : 'left', anchor });
  }
  // A label pushed past the bottom edge is lifted back inside, and so is whatever it was stacked on, from the bottom up: each
  // group of overlapping names moves by what it needs, so a stack at the bottom never drags the names at the top with it.
  // Whole pixels still (a limit is a place minus a whole label height), so the lifting ends.
  for (let index = placed.length - 1; index >= 0; index -= 1) {
    const label = placed[index]!;
    let limit = bottom;
    for (let after = index + 1; after < placed.length; after += 1) {
      const other = placed[after]!;
      if (label.left < other.right && label.right > other.left) limit = Math.min(limit, other.y - LABEL_HEIGHT);
    }
    label.y = Math.max(top, Math.min(label.y, limit));
  }
  for (const label of placed) {
    ctx.textAlign = label.align;
    ctx.strokeStyle = PAINT.halo;
    ctx.lineWidth = 4;
    ctx.strokeText(label.text, label.anchor, label.y);
    ctx.fillStyle = label.colour;
    ctx.fillText(label.text, label.anchor, label.y);
  }
}

/** The last point, going backwards through the pieces, that lies inside the view. */
function lastVisible(segments: readonly (readonly number[])[], view: Viewport): { x: number; y: number } | null {
  for (let piece = segments.length - 1; piece >= 0; piece -= 1) {
    const segment = segments[piece]!;
    for (let at = segment.length - 2; at >= 0; at -= 2) {
      const x = segment[at]!, y = segment[at + 1]!;
      if (x >= view.xMin && x <= view.xMax && y >= view.yMin && y <= view.yMax) return { x, y };
    }
  }
  return null;
}

/**
 * Each listed point as a small marker on its curve, its shape saying what it is without colour: a circle for a root or an
 * intersection, a triangle pointing up for a maximum and down for a minimum, a square for an endpoint. The chosen point has
 * a dark ring around it as well (the trace marker and its readout are drawn over it).
 */
function drawPoints(ctx: Context2D, view: Viewport, rect: PlotRect, points: readonly PointMarker[]): void {
  ctx.setLineDash([]);
  for (const point of [...points].sort((a, b) => Number(a.selected) - Number(b.selected))) {
    if (point.x < view.xMin || point.x > view.xMax || point.y < view.yMin || point.y > view.yMax) continue;
    const x = MARGINS.left + xToPx(view, rect, point.x);
    const y = MARGINS.top + yToPx(view, rect, point.y);
    ctx.beginPath();
    pointPath(ctx, point.kind, x, y, point.selected ? 6 : 4.5);
    ctx.fillStyle = PAINT.page;
    ctx.fill();
    ctx.strokeStyle = point.style.colour;
    ctx.lineWidth = 2;
    ctx.stroke();
    if (point.selected) {
      ctx.beginPath();
      ctx.arc(x, y, 11, 0, Math.PI * 2);
      ctx.strokeStyle = PAINT.ink;
      ctx.lineWidth = 2;
      ctx.stroke();
    }
  }
}

/** The outline of a point marker of `size` (its half-width) centred on (x, y). */
function pointPath(ctx: Context2D, kind: PointKind, x: number, y: number, size: number): void {
  switch (kind) {
    case 'maximum':
      ctx.moveTo(x, y - size * 1.2);
      ctx.lineTo(x + size, y + size * 0.8);
      ctx.lineTo(x - size, y + size * 0.8);
      ctx.lineTo(x, y - size * 1.2);
      break;
    case 'minimum':
      ctx.moveTo(x, y + size * 1.2);
      ctx.lineTo(x + size, y - size * 0.8);
      ctx.lineTo(x - size, y - size * 0.8);
      ctx.lineTo(x, y + size * 1.2);
      break;
    case 'endpoint':
      ctx.moveTo(x - size, y - size);
      ctx.lineTo(x + size, y - size);
      ctx.lineTo(x + size, y + size);
      ctx.lineTo(x - size, y + size);
      ctx.lineTo(x - size, y - size);
      break;
    default:
      ctx.arc(x, y, size, 0, Math.PI * 2);
  }
}

function drawTrace(ctx: Context2D, view: Viewport, rect: PlotRect, trace: TraceMarker, fontFamily: string): void {
  if (trace.x < view.xMin || trace.x > view.xMax) return;
  const x = MARGINS.left + xToPx(view, rect, trace.x);
  ctx.strokeStyle = trace.style.colour;
  ctx.lineWidth = 1;
  ctx.setLineDash([4, 4]);
  ctx.beginPath();
  ctx.moveTo(x, MARGINS.top);
  ctx.lineTo(x, MARGINS.top + rect.height);
  ctx.stroke();
  ctx.setLineDash([]);
  if (trace.y === undefined || trace.y < view.yMin || trace.y > view.yMax) return;
  const y = MARGINS.top + yToPx(view, rect, trace.y);
  ctx.beginPath();
  ctx.arc(x, y, 6, 0, Math.PI * 2);
  ctx.fillStyle = PAINT.page;
  ctx.fill();
  ctx.strokeStyle = PAINT.ink;
  ctx.lineWidth = 2.5;
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(x, y, 2, 0, Math.PI * 2);
  ctx.fillStyle = trace.style.colour;
  ctx.fill();
  const text = trace.text;
  ctx.font = `600 12px ${fontFamily}`;
  const width = ctx.measureText(text).width + 12;
  const flip = x + 12 + width > MARGINS.left + rect.width;
  const boxX = flip ? x - 12 - width : x + 12;
  const boxY = clamp(y - 30, MARGINS.top + 4, MARGINS.top + rect.height - 26);
  ctx.fillStyle = PAINT.page;
  ctx.fillRect(boxX, boxY, width, 22);
  ctx.strokeStyle = PAINT.ink;
  ctx.lineWidth = 1;
  ctx.strokeRect(boxX + 0.5, boxY + 0.5, width - 1, 21);
  ctx.fillStyle = PAINT.ink;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, boxX + 6, boxY + 11);
}
