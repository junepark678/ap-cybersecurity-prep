import type { PlotRect, Viewport } from '../plot/viewport';

/** Half of the shorter side of the home view, in units. */
const HOME_REACH = 10;

/** The home view of a graph of this size: equal scales, the origin in the middle, 20 units along the shorter of width and 1.6 heights. */
export function homeView(size: PlotRect): Viewport {
  // A wide graph shows x from -10 to 10; a tall one (a phone held upright with the sheet up) keeps x and gains y.
  const x = HOME_REACH;
  const y = HOME_REACH * size.height / Math.max(1, size.width);
  return { xMin: -x, xMax: x, yMin: -y, yMax: y };
}
