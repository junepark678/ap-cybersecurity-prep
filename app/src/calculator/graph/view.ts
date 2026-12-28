import { tidy } from '../plot/numbers';
import { panByPixels, viewportProblem, zoomAt, type PlotRect, type Viewport } from '../plot/viewport';
import { CORNER } from './corner';

/** Half of the width of the home view, in units. */
const HOME_REACH = 10;

/** The home view of a graph of this size: equal scales, the origin in the middle, x from -10 to 10. */
export function homeView(size: PlotRect): Viewport {
  const y = tidy(HOME_REACH * size.height / Math.max(1, size.width));
  return { xMin: -HOME_REACH, xMax: HOME_REACH, yMin: -y, yMax: y };
}

export const viewKey = (view: Viewport): string => `${view.xMin}|${view.xMax}|${view.yMin}|${view.yMax}`;

/** Whether two views are the same to a hundredth of a pixel: what a pan back and forth leaves is not a move. */
export function nearView(a: Viewport, b: Viewport, size: PlotRect): boolean {
  const x = (a.xMax - a.xMin) / Math.max(1, size.width) / 100, y = (a.yMax - a.yMin) / Math.max(1, size.height) / 100;
  return Math.abs(a.xMin - b.xMin) <= x && Math.abs(a.xMax - b.xMax) <= x && Math.abs(a.yMin - b.yMin) <= y && Math.abs(a.yMax - b.yMax) <= y;
}

/**
 * The view that a drag and a pinch make of `from`: the point that was at (`fromX`, `fromY`) pixels is at (`toX`, `toY`),
 * and everything is `scale` times as large about it. One finger: `scale` 1. The limits of the engine hold.
 */
export function movedView(from: Viewport, size: PlotRect, fromX: number, fromY: number, toX: number, toY: number, scale = 1): Viewport {
  const zoomed = scale === 1 ? from : zoomAt(from, scale, fromX / size.width, fromY / size.height).viewport;
  return panByPixels(zoomed, size, toX - fromX, toY - fromY);
}

/** One axis only: x when `axis` is x. */
export function stretchedView(from: Viewport, size: PlotRect, axis: 'x' | 'y', factor: number, atX: number, atY: number): Viewport {
  const both = zoomAt(from, factor, atX / size.width, atY / size.height).viewport;
  const next = axis === 'x' ? { ...from, xMin: both.xMin, xMax: both.xMax } : { ...from, yMin: both.yMin, yMax: both.yMax };
  return viewportProblem(next) ? from : next;
}

/** Between two views: `share` 0 is `a`, 1 is `b`. A zoom about a point keeps that point still all the way. */
export function mixView(a: Viewport, b: Viewport, share: number): Viewport {
  const mix = (from: number, to: number): number => from + (to - from) * share;
  return { xMin: mix(a.xMin, b.xMin), xMax: mix(a.xMax, b.xMax), yMin: mix(a.yMin, b.yMin), yMax: mix(a.yMax, b.yMax) };
}

/** The view after the graph changed its size: the middle and the scales stay, the edges move. */
export function resizedView(view: Viewport, from: PlotRect, to: PlotRect): Viewport {
  const axis = (low: number, high: number, was: number, now: number): [number, number] => {
    const middle = (low + high) / 2, half = (high - low) / 2 * now / Math.max(1, was);
    return [tidy(middle - half), tidy(middle + half)];
  };
  const [xMin, xMax] = axis(view.xMin, view.xMax, from.width, to.width);
  const [yMin, yMax] = axis(view.yMin, view.yMax, from.height, to.height);
  const next = { xMin, xMax, yMin, yMax };
  return viewportProblem(next) ? view : next;
}

/** A view wider and taller by `share` of itself on every side: what is sampled while the graph moves. */
export function widerView(view: Viewport, share: number): Viewport {
  const x = (view.xMax - view.xMin) * share, y = (view.yMax - view.yMin) * share;
  const next = { xMin: tidy(view.xMin - x), xMax: tidy(view.xMax + x), yMin: tidy(view.yMin - y), yMax: tidy(view.yMax + y) };
  return viewportProblem(next) ? view : next;
}

/** Whether `view` is `from` moved by at most `share` of its size each way, at the same scales: a pan, and not a long one. */
export function slidWithin(view: Viewport, from: Viewport, share: number): boolean {
  const wide = from.xMax - from.xMin, tall = from.yMax - from.yMin;
  const same = Math.abs(view.xMax - view.xMin - wide) <= wide * 1e-9 && Math.abs(view.yMax - view.yMin - tall) <= tall * 1e-9;
  return same && Math.abs(view.xMin - from.xMin) <= wide * share && Math.abs(view.yMin - from.yMin) <= tall * share;
}

/** The picture a view is made for: its size, and whether a unit is as long along y as along x in it, so that a circle is a circle. */
export interface Framing { readonly size: PlotRect; readonly equal: boolean }

/**
 * The view that shows all of `points` with some room around them, or null for none. In a picture (`framing`, #720) no point
 * is under the Home button at the top right: the view grows from its bottom left corner until the points are clear of it.
 */
export function viewAround(points: readonly { readonly x: number; readonly y: number }[], framing?: Framing): Viewport | null {
  const inside = points.filter(point => Number.isFinite(point.x) && Number.isFinite(point.y));
  if (!inside.length) return null;
  const axis = (values: number[]): [number, number] => {
    const low = Math.min(...values), high = Math.max(...values);
    const room = high > low ? (high - low) * 0.12 : Math.max(1, Math.abs(low) * 0.1);
    return [low - room, high + room];
  };
  let [xMin, xMax] = axis(inside.map(point => point.x));
  let [yMin, yMax] = axis(inside.map(point => point.y));
  if (framing) {
    const { width, height } = framing.size;
    if (framing.equal) {
      // The axis that shows more of itself in a pixel sets the scale; the other shows more around its middle.
      const unit = Math.max((xMax - xMin) / width, (yMax - yMin) / height);
      const xMiddle = (xMin + xMax) / 2, yMiddle = (yMin + yMax) / 2;
      [xMin, xMax, yMin, yMax] = [xMiddle - unit * width / 2, xMiddle + unit * width / 2, yMiddle - unit * height / 2, yMiddle + unit * height / 2];
    }
    if (width > 2 * CORNER && height > 2 * CORNER) {
      let grow = 1;
      for (const point of inside) {
        const px = (point.x - xMin) / (xMax - xMin) * width, py = (yMax - point.y) / (yMax - yMin) * height;
        // A pixel more than the corner: the rounding of the edges does not bring it back.
        if (px > width - CORNER && py < CORNER) grow = Math.max(grow, Math.min(px / (width - CORNER - 1), (height - py) / (height - CORNER - 1)));
      }
      xMax = xMin + (xMax - xMin) * grow;
      yMax = yMin + (yMax - yMin) * grow;
    }
  }
  const next = { xMin: tidy(xMin), xMax: tidy(xMax), yMin: tidy(yMin), yMax: tidy(yMax) };
  return viewportProblem(next) ? null : next;
}
