import type { CompiledFunction, PlottableFunction } from '../plot/compile';
import { plotJob } from '../plot/jobs';
import { pointsJob } from '../plot/points';
import type { SampleSpec } from '../plot/sampler';
import { viewportProblem, type Viewport } from '../plot/viewport';
import type { Place } from './hit';
import { viewAround } from './view';

/** Values looked at on each side of the middle, for how tall the curves are. */
const PROBES = 100;
/** The search is this many times as wide as the view. */
const WIDER = 5;
/** Points shown at most, the nearest to the middle first: a sine has no end of them. */
const MOST = 24;

/** The twentieth from each end of `values`, in order: a pole or one far value does not set the height. */
function spread(values: number[]): readonly [number, number] | null {
  if (!values.length) return null;
  values.sort((a, b) => a - b);
  const skip = Math.floor(values.length / 20);
  return [values[skip]!, values[values.length - 1 - skip]!];
}

/** Whether the lines, taken as one, come back to where they began, to within `near`: each flat, `[x0, y0, x1, y1, ...]`. */
function closes(lines: readonly (readonly number[])[], near: number): boolean {
  const first = lines[0], last = lines[lines.length - 1];
  if (!first || !last || lines.reduce((sum, line) => sum + line.length, 0) < 8) return false;
  return Math.abs(first[0]! - last[last.length - 2]!) <= near && Math.abs(first[1]! - last[last.length - 1]!) <= near;
}

/**
 * The view that shows what the rows have (#720): their points, looked for five times as wide as the view of `spec` and as
 * tall as the curves are there, the nearest to the middle; with no point at all, the stretch of the curves above the view's
 * own x. `places` are the points of tables and sequences and of the paths as they are drawn, which are always shown. A hole
 * and the end of a piece count as points. The view is made for the picture of `spec`: no point is under the Home button, and
 * with a curve that closes the scales are equal (`viewAround`). Null when there is nothing to go by. A function that takes long (`drawn`) is not searched so far out: its points in the view
 * come with `places`.
 */
export function* fitJob(rows: readonly CompiledFunction[], spec: SampleSpec, places: readonly Place[]): Generator<void, Viewport | null> {
  const { view } = spec;
  const middle = (view.xMin + view.xMax) / 2, reach = (view.xMax - view.xMin) / 2 * WIDER;
  rows = rows.filter(row => !(row.ok && row.drawn));
  const functions = rows.filter((row): row is PlottableFunction => row.ok);
  const far: number[] = [], here: number[] = [];
  for (const fn of functions) {
    for (let k = -PROBES; k <= PROBES; k += 1) {
      const y = yield* fn.evaluate(middle + reach * k / PROBES, { remaining: 2000 });
      if (typeof y !== 'number' || !Number.isFinite(y)) continue;
      far.push(y);
      if (Math.abs(k) * WIDER <= PROBES) here.push(y);
    }
  }
  const height = (view.yMax - view.yMin) / 2 * WIDER, level = (view.yMin + view.yMax) / 2;
  const [low, high] = spread(far) ?? [level - height, level + height];
  const room = (high - low) / 10 || 1;
  const wide = { ...spec, view: { xMin: middle - reach, xMax: middle + reach, yMin: low - room, yMax: high + room } };
  const found: Place[] = [...places];
  let round = false;
  if (!viewportProblem(wide.view)) {
    const entries = yield* plotJob(rows, wide);
    const result = yield* pointsJob(functions, entries, wide, rows.flatMap(row => (!row.ok && row.relation ? [row.relation] : [])),
      { paths: rows.flatMap(row => (!row.ok && row.path ? [row.path] : [])) });
    // A ring is a point like any other: a hole, and the end of a piece, open or closed.
    const all: Place[] = [...result.points, ...result.holes, ...entries.flatMap(entry => entry.marks?.marks ?? [])];
    found.push(...all.sort((a, b) => Math.abs(a.x - middle) - Math.abs(b.x - middle)).slice(0, MOST));
    // A curve that closes or turns back is shown with equal scales, so that a circle is a circle: a border that closes or has
    // a leftmost or rightmost place (a circle that the search cuts has them too), and a path that ends where it began.
    const column = (wide.view.xMax - wide.view.xMin) / spec.columns;
    round = result.points.some(point => point.kinds.includes('left') || point.kinds.includes('right'))
      || entries.some(entry => entry.relation?.boundary.some(piece => closes([piece], 0)) || (!!entry.path && closes(entry.path.segments, column)));
  }
  const near = spread(here);
  if (!found.length && near) found.push({ x: view.xMin, y: near[0] }, { x: view.xMax, y: near[1] });
  return viewAround(found, { size: { width: spec.columns, height: spec.height }, equal: round });
}
