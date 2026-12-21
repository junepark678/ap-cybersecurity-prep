import { clamp, tidy } from './numbers';

/**
 * The part of the plane the graph shows: x from `xMin` to `xMax`, y from `yMin` to `yMax`, all in math units
 * (y grows upward). This is what `tools.calculator.viewport` stores (ADR 0004 section 5).
 */
export interface Viewport { readonly xMin: number; readonly xMax: number; readonly yMin: number; readonly yMax: number }

/** The drawable area in CSS pixels, without the margins that hold the tick labels. */
export interface PlotRect { readonly width: number; readonly height: number }

export const DEFAULT_VIEWPORT: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };

/**
 * Smallest and largest bounds the graph accepts. A bound beyond 1e9 or a span narrower than a billionth of the
 * bound's own size leaves too few distinct doubles for a pixel column each, so those are refused rather than drawn wrongly.
 * (Judgment call: ADR 0004 gives no numeric limits for the viewport.)
 */
export const BOUND_LIMIT = 1e9;
const RELATIVE_SPAN = 1e-9;
const ABSOLUTE_SPAN = 1e-9;

export type BoundsProblem = 'notFinite' | 'order' | 'tooLarge' | 'tooNarrow';

/** The smallest span allowed between `low` and `high`. */
export const minSpan = (low: number, high: number): number => Math.max(ABSOLUTE_SPAN, RELATIVE_SPAN * Math.max(Math.abs(low), Math.abs(high)));

/** Why `low` to `high` cannot be one axis of the viewport, or null when it can. */
export function axisProblem(low: number, high: number): BoundsProblem | null {
  if (!Number.isFinite(low) || !Number.isFinite(high)) return 'notFinite';
  if (!(low < high)) return 'order';
  if (Math.abs(low) > BOUND_LIMIT || Math.abs(high) > BOUND_LIMIT) return 'tooLarge';
  if (high - low < minSpan(low, high)) return 'tooNarrow';
  return null;
}

export function viewportProblem(view: Viewport): { axis: 'x' | 'y'; problem: BoundsProblem } | null {
  const x = axisProblem(view.xMin, view.xMax);
  if (x) return { axis: 'x', problem: x };
  const y = axisProblem(view.yMin, view.yMax);
  return y ? { axis: 'y', problem: y } : null;
}

/** Pixels from the plot's left edge. */
export const xToPx = (view: Viewport, rect: PlotRect, x: number): number => (x - view.xMin) / (view.xMax - view.xMin) * rect.width;
/** Pixels from the plot's top edge (y grows upward, pixels grow downward). */
export const yToPx = (view: Viewport, rect: PlotRect, y: number): number => (view.yMax - y) / (view.yMax - view.yMin) * rect.height;
export const pxToX = (view: Viewport, rect: PlotRect, px: number): number => view.xMin + px / rect.width * (view.xMax - view.xMin);
export const pxToY = (view: Viewport, rect: PlotRect, px: number): number => view.yMax - px / rect.height * (view.yMax - view.yMin);

const tidyView = (view: Viewport): Viewport =>
  ({ xMin: tidy(view.xMin), xMax: tidy(view.xMax), yMin: tidy(view.yMin), yMax: tidy(view.yMax) });

/** Slides one axis by `shift` units, stopping at the bound limit instead of squeezing the span. */
function slide(low: number, high: number, shift: number): [number, number] {
  const allowed = clamp(shift, -BOUND_LIMIT - low, BOUND_LIMIT - high);
  return [low + allowed, high + allowed];
}

/** Moves the view so the content follows a pointer dragged by (`dx`, `dy`) pixels: drag right, see what is to the left. */
export function panByPixels(view: Viewport, rect: PlotRect, dx: number, dy: number): Viewport {
  const [xMin, xMax] = slide(view.xMin, view.xMax, -dx / rect.width * (view.xMax - view.xMin));
  const [yMin, yMax] = slide(view.yMin, view.yMax, dy / rect.height * (view.yMax - view.yMin));
  return tidyView({ xMin, xMax, yMin, yMax });
}

/** Moves the view by a share of its own size: `right` and `up` are fractions of the span (negative goes left and down). */
export function panByFraction(view: Viewport, right: number, up: number): Viewport {
  const [xMin, xMax] = slide(view.xMin, view.xMax, right * (view.xMax - view.xMin));
  const [yMin, yMax] = slide(view.yMin, view.yMax, up * (view.yMax - view.yMin));
  return tidyView({ xMin, xMax, yMin, yMax });
}

export interface ZoomResult { readonly viewport: Viewport; readonly limited: boolean }

/**
 * Scales both spans by `1 / factor` (above 1 zooms in) keeping the point at fraction (`ax`, `ay`) of the plot, measured
 * from the left and the top, where it is. Stops at the span limits and reports `limited`.
 */
export function zoomAt(view: Viewport, factor: number, ax = 0.5, ay = 0.5): ZoomResult {
  let limited = false;
  const axis = (low: number, high: number, anchor: number): [number, number] => {
    const span = high - low;
    const largest = 2 * BOUND_LIMIT;
    let next = span / factor;
    // Narrowest span the bound's own size allows, found at the new position's size (one refinement step is enough).
    const smallest = (): number => minSpan(low, high);
    if (next < smallest()) { next = smallest() * 1.0000001; limited = true; }
    if (next > largest) { next = largest; limited = true; }
    const point = low + anchor * span;
    const start = point - anchor * next;
    const [a, b] = slide(start, start + next, 0);
    return [a, b];
  };
  const [xMin, xMax] = axis(view.xMin, view.xMax, ax);
  // y grows upward, so the fraction from the top is the fraction from yMax.
  const [yLow, yHigh] = axis(view.yMin, view.yMax, 1 - ay);
  const next = tidyView({ xMin, xMax, yMin: yLow, yMax: yHigh });
  if (viewportProblem(next)) return { viewport: view, limited: true };
  return { viewport: next, limited };
}

/** Whether two viewports are the same numbers. */
export const sameViewport = (a: Viewport, b: Viewport): boolean =>
  a.xMin === b.xMin && a.xMax === b.xMax && a.yMin === b.yMin && a.yMax === b.yMax;
