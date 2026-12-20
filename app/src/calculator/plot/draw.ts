import { clamp } from './numbers';
import type { PlotEntry } from './jobs';
import { formatNumber } from './numbers';
import { ticksFor, tickLabel } from './ticks';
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
}

export interface DrawInput {
  readonly size: CanvasSize;
  readonly view: Viewport;
  readonly entries: readonly PlotEntry[];
  /** Position of each entry in the original function list, for stable styles when some rows are hidden. */
  readonly styleIndex: readonly number[];
  readonly trace: TraceMarker | null;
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
  for (const [position, entry] of input.entries.entries()) {
    if (entry.curve) drawCurve(ctx, view, rect, entry, curveStyle(input.styleIndex[position] ?? position), input.fontFamily);
  }
  if (input.trace) drawTrace(ctx, view, rect, input.trace, input.fontFamily);
  ctx.restore();

  ctx.strokeStyle = PAINT.frame;
  ctx.lineWidth = 1;
  ctx.setLineDash([]);
  ctx.strokeRect(MARGINS.left - 0.5, MARGINS.top - 0.5, rect.width + 1, rect.height + 1);
}

function drawAxes(ctx: Context2D, view: Viewport, rect: PlotRect, fontFamily: string): void {
  const left = MARGINS.left;
  const top = MARGINS.top;
  const xTicks = ticksFor(view.xMin, view.xMax, Math.max(2, Math.floor(rect.width / 70)));
  const yTicks = ticksFor(view.yMin, view.yMax, Math.max(2, Math.floor(rect.height / 45)));
  ctx.font = `12px ${fontFamily}`;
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
    ctx.fillText(tickLabel(value), at, top + rect.height + 6);
  }
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'right';
  for (const value of yTicks.values) {
    const at = top + Math.round(yToPx(view, rect, value)) + 0.5;
    ctx.beginPath();
    ctx.moveTo(left, at);
    ctx.lineTo(left + rect.width, at);
    ctx.stroke();
    ctx.fillText(tickLabel(value), left - 6, at);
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
}

function drawCurve(ctx: Context2D, view: Viewport, rect: PlotRect, entry: PlotEntry, style: CurveStyle, fontFamily: string): void {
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
  const end = lastVisible(curve.segments, view);
  if (!end) return;
  // The curve's name at its right-hand end, so it can be told apart without its colour or dash.
  ctx.font = `600 12px ${fontFamily}`;
  ctx.textBaseline = 'bottom';
  const width = ctx.measureText(entry.label).width;
  const nearEdge = px(end.x) + width + 10 > MARGINS.left + rect.width;
  ctx.textAlign = nearEdge ? 'right' : 'left';
  const x = px(end.x) + (nearEdge ? -6 : 6);
  const y = clamp(py(end.y) - 6, MARGINS.top + 14, MARGINS.top + rect.height - 2);
  ctx.strokeStyle = PAINT.halo;
  ctx.lineWidth = 4;
  ctx.strokeText(entry.label, x, y);
  ctx.fillStyle = style.colour;
  ctx.fillText(entry.label, x, y);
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
  const text = `${trace.label}: (${formatNumber(trace.x)}, ${formatNumber(trace.y)})`;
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
