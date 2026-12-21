import type { Point } from '../fit/fit';
import { clamp, formatNumber, tidy, tidyFine } from './numbers';
import type { PlotEntry } from './jobs';
import type { PointKind } from './points';
import { insideDrawn, type RelationShape } from './relation';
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
  | 'fillText' | 'strokeText' | 'setLineDash' | 'setTransform' | 'clearRect' | 'measureText' | 'closePath'> & {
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

/** The colours one drawing uses: `PAINT`, or in forced colours the system's two (`contrastPaint`). */
type Paint = { readonly [K in keyof typeof PAINT]: string };

/**
 * How the graph is drawn for contrast (#376). `more` (the reader asked for more contrast): shading is hatching alone, darker and
 * thicker, with no tint. `forced` (the system forces its own colours): everything is drawn in the system's text colour on its
 * background, read from the canvas element's computed style; curves and regions are told apart by dash, hatch direction and
 * name, never by colour.
 */
export type Contrast =
  | { readonly kind: 'normal' }
  | { readonly kind: 'more' }
  | { readonly kind: 'forced'; readonly ink: string; readonly page: string };

const contrastPaint = (contrast: Contrast | undefined): Paint =>
  contrast?.kind === 'forced'
    ? { page: contrast.page, ink: contrast.ink, grid: contrast.ink, axis: contrast.ink, text: contrast.ink, frame: contrast.ink, halo: contrast.page }
    : PAINT;

/**
 * The shading of a relation's region (#376). Each row's region is hatched in its own direction (by its style, like its colour),
 * so two regions are told apart without colour and, where they overlap, their hatching crosses: the overlap of a system shows as
 * a cross-hatch. A light tint of the row's colour lies under the hatching, except in more or forced contrast.
 */
export const HATCH = {
  /** Directions in degrees, anticlockwise from the x axis, by style index. */
  angles: [45, 135, 0, 90, 22.5, 112.5, 67.5, 157.5] as readonly number[],
  /** Distance between hatch lines, in CSS pixels. */
  spacing: 9,
  width: 1.25,
  /** Opacity of the hatch lines and of the tint, in normal contrast. */
  lineAlpha: 0.6,
  tintAlpha: 0.1
} as const;

/** The dash of a strict inequality's boundary, whose points are not in the relation; an inclusive boundary is solid (#376). */
export const STRICT_DASH: readonly number[] = [7, 5];

export const hatchAngle = (index: number): number => HATCH.angles[index % HATCH.angles.length]!;

/**
 * How a curve is stroked: a function or an equation by its style; the boundary of an inequality dashed when it is strict and
 * solid when it is inclusive, whatever the style's own dash (#376).
 */
export function strokeOf(style: CurveStyle, shape: RelationShape | null): { readonly dash: readonly number[]; readonly width: number } {
  if (!shape?.region) return { dash: style.dash, width: style.width };
  return { dash: shape.region.strict ? STRICT_DASH : [], width: 2.5 };
}

/** `#rrggbb` at `alpha` as an rgba() colour. */
function withAlpha(colour: string, alpha: number): string {
  const match = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(colour);
  if (!match) return colour;
  return `rgba(${parseInt(match[1]!, 16)}, ${parseInt(match[2]!, 16)}, ${parseInt(match[3]!, 16)}, ${alpha})`;
}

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
  /** False for the trace of a path, which is not a function of x: the vertical guide is not drawn. */
  readonly guide?: boolean;
}

/** A point found on a curve (#349): its place, what it is (which sets the marker's shape) and its curve's style. */
export interface PointMarker {
  readonly x: number;
  readonly y: number;
  readonly kind: PointKind;
  readonly style: CurveStyle;
  readonly selected: boolean;
}

/**
 * A cue the canvas itself carries for a row that is not drawn (#363, from the #348 judges): a curve too fine to follow at this zoom
 * draws nothing, and a reader of the canvas alone must not take the row for missing or for a flat line. `text` is a whole sentence.
 */
export interface CanvasNote { readonly text: string; readonly style: CurveStyle }

export interface DrawInput {
  readonly size: CanvasSize;
  readonly view: Viewport;
  readonly entries: readonly PlotEntry[];
  /** Position of each entry in the original function list, for stable styles when some rows are hidden. */
  readonly styleIndex: readonly number[];
  readonly trace: TraceMarker | null;
  /** The points listed by the panel, marked on their curves; none by default. */
  readonly points?: readonly PointMarker[];
  /** Rows that draw nothing for a reason a reader of the canvas should see (a curve too fine to follow); none by default. */
  readonly notes?: readonly CanvasNote[];
  /** The point of a path or sequence being traced by its parameter (#363); drawn as a ring, with no vertical guide. */
  readonly pathTrace?: TraceMarker | null;
  /** The paired data (#375), drawn as dots; none by default. */
  readonly scatter?: readonly Point[];
  readonly fontFamily: string;
  /** Normal contrast by default. */
  readonly contrast?: Contrast;
}

/** Paints the whole graph. The context's transform must already map CSS pixels to device pixels. */
export function drawGraph(ctx: Context2D, input: DrawInput): void {
  const { size, view } = input;
  const rect = plotRectOf(size);
  const paint = contrastPaint(input.contrast);
  const forced = input.contrast?.kind === 'forced';
  const colourOf = (style: CurveStyle): string => (forced ? paint.ink : style.colour);
  ctx.clearRect(0, 0, size.width, size.height);
  ctx.fillStyle = paint.page;
  ctx.fillRect(0, 0, size.width, size.height);
  drawAxes(ctx, view, rect, input.fontFamily, paint, forced);

  ctx.save();
  ctx.beginPath();
  ctx.rect(MARGINS.left, MARGINS.top, rect.width, rect.height);
  ctx.clip();
  ctx.lineJoin = 'round';
  ctx.lineCap = 'butt';
  const styleOf = (position: number): CurveStyle => curveStyle(input.styleIndex[position] ?? position);
  // Regions first, under every curve, each hatched in its own direction (#376).
  for (const [position, entry] of input.entries.entries()) {
    const shape = entry.relation;
    if (shape?.region && shape.fills.length) drawRegion(ctx, view, rect, shape, colourOf(styleOf(position)), hatchAngle(input.styleIndex[position] ?? position), input.contrast);
  }
  const labels: EndLabel[] = [];
  const toCanvas = (point: { x: number; y: number }): { x: number; y: number } =>
    ({ x: MARGINS.left + clamp(xToPx(view, rect, point.x), -DRAW_CLAMP, DRAW_CLAMP), y: MARGINS.top + clamp(yToPx(view, rect, point.y), -DRAW_CLAMP, DRAW_CLAMP) });
  for (const [position, entry] of input.entries.entries()) {
    const shape = entry.relation;
    const pieces = entry.curve?.segments ?? entry.path?.segments ?? shape?.boundary;
    if (!pieces) continue;
    const style = styleOf(position);
    drawPieces(ctx, view, rect, pieces, colourOf(style), strokeOf(style, shape));
    // A curve is named at its right-hand end; a relation at the rightmost point of its boundary, or inside its region when no
    // boundary is in view.
    const end = shape && !entry.curve ? rightmost(pieces, view) ?? (shape.region ? interior(shape, view) : null) : lastVisible(pieces, view);
    if (end) labels.push({ text: entry.label, colour: colourOf(style), ...toCanvas(end) });
  }
  // Pieces' ends (open or closed as written), path ends and the dots of sequences, over the curves (#363).
  for (const [position, entry] of input.entries.entries()) {
    const colour = colourOf(styleOf(position));
    if (entry.marks?.marks.length) drawEnds(ctx, view, rect, entry.marks.marks, colour, paint);
    if (entry.path?.ends.length) drawEnds(ctx, view, rect, entry.path.ends.map(end => ({ x: end.x, y: end.y, closed: end.closed })), colour, paint);
    if (entry.sequence?.terms.length) {
      const last = drawDots(ctx, view, rect, entry.sequence.terms.map(term => ({ x: term.n, y: term.y })), colour, paint);
      if (last) labels.push({ text: entry.label, colour, ...toCanvas(last) });
    }
  }
  ctx.fillStyle = paint.axis;
  for (const { x, y } of input.scatter ?? []) {
    if (x < view.xMin || x > view.xMax || y < view.yMin || y > view.yMax) continue;
    ctx.beginPath();
    ctx.arc(MARGINS.left + xToPx(view, rect, x), MARGINS.top + yToPx(view, rect, y), 4, 0, 2 * Math.PI);
    ctx.fill();
  }
  drawEndLabels(ctx, rect, labels, input.fontFamily, paint);
  if (input.notes?.length) drawNotes(ctx, rect, input.notes, input.fontFamily, paint, forced);
  if (input.points?.length) drawPoints(ctx, view, rect, input.points, paint, forced);
  if (input.trace) drawTrace(ctx, view, rect, input.trace, input.fontFamily, paint, forced);
  if (input.pathTrace) drawTrace(ctx, view, rect, { ...input.pathTrace, guide: false }, input.fontFamily, paint, forced);
  ctx.restore();

  ctx.strokeStyle = paint.frame;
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

function drawAxes(ctx: Context2D, view: Viewport, rect: PlotRect, fontFamily: string, paint: Paint, forced: boolean): void {
  const left = MARGINS.left;
  const top = MARGINS.top;
  ctx.font = `12px ${fontFamily}`;
  const xTicks = fitTicks(ctx, view.xMin, view.xMax, Math.max(2, Math.floor(rect.width / 70)), rect.width);
  const yTicks = ticksFor(view.yMin, view.yMax, Math.max(2, Math.floor(rect.height / 45)));
  ctx.fillStyle = paint.text;
  ctx.strokeStyle = paint.grid;
  ctx.lineWidth = 1;
  // In forced colours the grid is the text colour too, so it is dotted to stay apart from the axes and the curves.
  ctx.setLineDash(forced ? [1, 4] : []);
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
  ctx.setLineDash([]);
  ctx.strokeStyle = paint.axis;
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
  ctx.fillStyle = paint.ink;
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
    ctx.fillStyle = paint.text;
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

/** Draws pieces `[x0, y0, x1, y1, ...]` of a curve or a boundary in math coordinates. */
function drawPieces(
  ctx: Context2D, view: Viewport, rect: PlotRect, pieces: readonly (readonly number[])[], colour: string, stroke: { readonly dash: readonly number[]; readonly width: number }
): void {
  const px = (x: number): number => MARGINS.left + clamp(xToPx(view, rect, x), -DRAW_CLAMP, DRAW_CLAMP);
  const py = (y: number): number => MARGINS.top + clamp(yToPx(view, rect, y), -DRAW_CLAMP, DRAW_CLAMP);
  ctx.strokeStyle = colour;
  ctx.lineWidth = stroke.width;
  ctx.setLineDash([...stroke.dash]);
  ctx.beginPath();
  // One subpath per segment: a break is a new moveTo, so no line is ever drawn across an undefined point.
  for (const segment of pieces) {
    ctx.moveTo(px(segment[0]!), py(segment[1]!));
    for (let at = 2; at < segment.length; at += 2) ctx.lineTo(px(segment[at]!), py(segment[at + 1]!));
  }
  ctx.stroke();
  ctx.setLineDash([]);
}

/**
 * The shaded region of a relation (#376): its polygons as one clip, a light tint, and parallel lines at the row's own angle
 * across the plot area, which the clip keeps to the region.
 */
function drawRegion(ctx: Context2D, view: Viewport, rect: PlotRect, shape: RelationShape, colour: string, angle: number, contrast: Contrast | undefined): void {
  const px = (x: number): number => MARGINS.left + clamp(xToPx(view, rect, x), -DRAW_CLAMP, DRAW_CLAMP);
  const py = (y: number): number => MARGINS.top + clamp(yToPx(view, rect, y), -DRAW_CLAMP, DRAW_CLAMP);
  const plain = !contrast || contrast.kind === 'normal';
  ctx.save();
  ctx.beginPath();
  for (const polygon of shape.fills) {
    ctx.moveTo(px(polygon[0]!), py(polygon[1]!));
    for (let at = 2; at < polygon.length; at += 2) ctx.lineTo(px(polygon[at]!), py(polygon[at + 1]!));
    ctx.closePath();
  }
  ctx.clip();
  if (plain) {
    ctx.fillStyle = withAlpha(colour, HATCH.tintAlpha);
    ctx.fillRect(MARGINS.left, MARGINS.top, rect.width, rect.height);
  }
  // Lines along (cos, -sin) in canvas pixels (y grows down), one every `spacing` across the plot's diagonal.
  const radians = angle * Math.PI / 180;
  const along = { x: Math.cos(radians), y: -Math.sin(radians) };
  const across = { x: -along.y, y: along.x };
  const centre = { x: MARGINS.left + rect.width / 2, y: MARGINS.top + rect.height / 2 };
  const reach = Math.hypot(rect.width, rect.height) / 2 + HATCH.spacing;
  ctx.strokeStyle = plain ? withAlpha(colour, HATCH.lineAlpha) : colour;
  ctx.lineWidth = plain ? HATCH.width : HATCH.width + 0.5;
  ctx.setLineDash([]);
  ctx.beginPath();
  for (let offset = -Math.ceil(reach / HATCH.spacing) * HATCH.spacing; offset <= reach; offset += HATCH.spacing) {
    const x = centre.x + across.x * offset, y = centre.y + across.y * offset;
    ctx.moveTo(x - along.x * reach, y - along.y * reach);
    ctx.lineTo(x + along.x * reach, y + along.y * reach);
  }
  ctx.stroke();
  ctx.restore();
}

/** The rightmost point of the pieces inside the view, where a relation's name goes. */
function rightmost(pieces: readonly (readonly number[])[], view: Viewport): { x: number; y: number } | null {
  let best: { x: number; y: number } | null = null;
  for (const piece of pieces) {
    for (let at = 0; at < piece.length; at += 2) {
      const x = piece[at]!, y = piece[at + 1]!;
      if (x >= view.xMin && x <= view.xMax && y >= view.yMin && y <= view.yMax && (!best || x > best.x)) best = { x, y };
    }
  }
  return best;
}

/** A point well inside a region with no boundary in view, nearest the middle of the view: where its name goes. */
function interior(shape: RelationShape, view: Viewport): { x: number; y: number } | null {
  const steps = 24;
  let best: { x: number; y: number } | null = null;
  let distance = Infinity;
  for (let i = 1; i < steps; i += 1) {
    for (let j = 1; j < steps; j += 1) {
      const x = view.xMin + (view.xMax - view.xMin) * i / steps, y = view.yMin + (view.yMax - view.yMin) * j / steps;
      const away = Math.hypot(i - steps * 0.75, j - steps / 2);
      if (away < distance && insideDrawn(shape, x, y)) { best = { x, y }; distance = away; }
    }
  }
  return best;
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
function drawEndLabels(ctx: Context2D, rect: PlotRect, labels: readonly EndLabel[], fontFamily: string, paint: Paint): void {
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
    ctx.strokeStyle = paint.halo;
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
function drawPoints(ctx: Context2D, view: Viewport, rect: PlotRect, points: readonly PointMarker[], paint: Paint, forced: boolean): void {
  ctx.setLineDash([]);
  for (const point of [...points].sort((a, b) => Number(a.selected) - Number(b.selected))) {
    if (point.x < view.xMin || point.x > view.xMax || point.y < view.yMin || point.y > view.yMax) continue;
    const x = MARGINS.left + xToPx(view, rect, point.x);
    const y = MARGINS.top + yToPx(view, rect, point.y);
    ctx.beginPath();
    pointPath(ctx, point.kind, x, y, point.selected ? 6 : 4.5);
    ctx.fillStyle = paint.page;
    ctx.fill();
    ctx.strokeStyle = forced ? paint.ink : point.style.colour;
    ctx.lineWidth = 2;
    ctx.stroke();
    if (point.selected) {
      ctx.beginPath();
      ctx.arc(x, y, 11, 0, Math.PI * 2);
      ctx.strokeStyle = paint.ink;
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

function drawTrace(ctx: Context2D, view: Viewport, rect: PlotRect, trace: TraceMarker, fontFamily: string, paint: Paint, forced: boolean): void {
  if (trace.x < view.xMin || trace.x > view.xMax) return;
  const x = MARGINS.left + xToPx(view, rect, trace.x);
  const colour = forced ? paint.ink : trace.style.colour;
  ctx.strokeStyle = colour;
  ctx.lineWidth = 1;
  if (trace.guide !== false) {
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.moveTo(x, MARGINS.top);
    ctx.lineTo(x, MARGINS.top + rect.height);
    ctx.stroke();
    ctx.setLineDash([]);
  }
  if (trace.y === undefined || trace.y < view.yMin || trace.y > view.yMax) return;
  const y = MARGINS.top + yToPx(view, rect, trace.y);
  ctx.beginPath();
  ctx.arc(x, y, 6, 0, Math.PI * 2);
  ctx.fillStyle = paint.page;
  ctx.fill();
  ctx.strokeStyle = paint.ink;
  ctx.lineWidth = 2.5;
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(x, y, 2, 0, Math.PI * 2);
  ctx.fillStyle = colour;
  ctx.fill();
  const text = trace.text;
  ctx.font = `600 12px ${fontFamily}`;
  const width = ctx.measureText(text).width + 12;
  const flip = x + 12 + width > MARGINS.left + rect.width;
  const boxX = flip ? x - 12 - width : x + 12;
  const boxY = clamp(y - 30, MARGINS.top + 4, MARGINS.top + rect.height - 26);
  ctx.fillStyle = paint.page;
  ctx.fillRect(boxX, boxY, width, 22);
  ctx.strokeStyle = paint.ink;
  ctx.lineWidth = 1;
  ctx.strokeRect(boxX + 0.5, boxY + 0.5, width - 1, 21);
  ctx.fillStyle = paint.ink;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, boxX + 6, boxY + 11);
}

/** Radius of an end marker and of a dot of a sequence, in CSS pixels. */
const END_RADIUS = 4.5;
const DOT_RADIUS = 3.5;

/**
 * The ends of pieces and paths as markers that say open or closed without colour (#363): a closed end is a solid dot, an open end a
 * ring with the page showing through. A closed marker is drawn after an open one, so where the two meet the dot shows.
 */
function drawEnds(
  ctx: Context2D, view: Viewport, rect: PlotRect, ends: readonly { readonly x: number; readonly y: number; readonly closed: boolean }[], colour: string, paint: Paint
): void {
  ctx.setLineDash([]);
  for (const end of [...ends].sort((a, b) => Number(a.closed) - Number(b.closed))) {
    if (end.x < view.xMin || end.x > view.xMax || end.y < view.yMin || end.y > view.yMax) continue;
    const x = MARGINS.left + xToPx(view, rect, end.x);
    const y = MARGINS.top + yToPx(view, rect, end.y);
    ctx.beginPath();
    ctx.arc(x, y, END_RADIUS, 0, Math.PI * 2);
    ctx.fillStyle = end.closed ? colour : paint.page;
    ctx.fill();
    ctx.strokeStyle = end.closed ? paint.page : colour;
    ctx.lineWidth = end.closed ? 1.5 : 2;
    ctx.stroke();
    if (end.closed) {
      ctx.beginPath();
      ctx.arc(x, y, END_RADIUS + 1.5, 0, Math.PI * 2);
      ctx.strokeStyle = colour;
      ctx.lineWidth = 1;
      ctx.stroke();
    }
  }
}

/** The terms of a sequence as dots; returns the last one inside the view, where the row is named. */
function drawDots(
  ctx: Context2D, view: Viewport, rect: PlotRect, dots: readonly { readonly x: number; readonly y: number }[], colour: string, paint: Paint
): { x: number; y: number } | null {
  ctx.setLineDash([]);
  let last: { x: number; y: number } | null = null;
  for (const dot of dots) {
    if (dot.x < view.xMin || dot.x > view.xMax || dot.y < view.yMin || dot.y > view.yMax) continue;
    ctx.beginPath();
    ctx.arc(MARGINS.left + xToPx(view, rect, dot.x), MARGINS.top + yToPx(view, rect, dot.y), DOT_RADIUS, 0, Math.PI * 2);
    ctx.fillStyle = colour;
    ctx.fill();
    ctx.strokeStyle = paint.page;
    ctx.lineWidth = 1;
    ctx.stroke();
    last = dot;
  }
  return last;
}

/** Most cues listed on the canvas; the rest are counted in one line. */
const NOTES_SHOWN = 3;

/**
 * Cues for rows that draw nothing (#363): one line each at the top left of the plot, under a dashed rule in the row's own colour
 * and dash, so the row can be told from its legend entry and a reader of the canvas is not left to think the row is missing.
 * A line that is wider than the plot is cut short with an ellipsis; more than a few rows are summed in one last line.
 */
function drawNotes(ctx: Context2D, rect: PlotRect, notes: readonly CanvasNote[], fontFamily: string, paint: Paint, forced: boolean): void {
  ctx.font = `600 12px ${fontFamily}`;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  const shown = notes.slice(0, NOTES_SHOWN);
  const lines = shown.map(note => ({ text: note.text, style: note.style }));
  if (notes.length > shown.length) lines.push({ text: `${notes.length - shown.length} more not drawn.`, style: shown[shown.length - 1]!.style });
  const room = rect.width - 16;
  let top = MARGINS.top + 8;
  for (const line of lines) {
    let text = line.text;
    const width = (): number => ctx.measureText(text).width + 36;
    while (text.length > 4 && width() > room) text = `${text.slice(0, -2).trimEnd()}…`;
    const box = Math.min(room, width());
    ctx.setLineDash([]);
    ctx.fillStyle = paint.page;
    ctx.fillRect(MARGINS.left + 8, top, box, 20);
    ctx.strokeStyle = paint.frame;
    ctx.lineWidth = 1;
    ctx.strokeRect(MARGINS.left + 8.5, top + 0.5, box - 1, 19);
    ctx.strokeStyle = forced ? paint.ink : line.style.colour;
    ctx.lineWidth = 2.5;
    ctx.setLineDash([...(line.style.dash.length ? line.style.dash : [6, 4])]);
    ctx.beginPath();
    ctx.moveTo(MARGINS.left + 14, top + 10);
    ctx.lineTo(MARGINS.left + 36, top + 10);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = paint.ink;
    ctx.fillText(text, MARGINS.left + 42, top + 10);
    top += 24;
  }
}
