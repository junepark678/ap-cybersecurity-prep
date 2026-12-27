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

/**
 * The view that shows what the rows have (#720): their points, looked for five times as wide as the view of `spec` and as
 * tall as the curves are there, the nearest to the middle; with no point at all, the stretch of the curves above the view's
 * own x. `places` are the points of tables and sequences and of the paths as they are drawn, which are always shown. Null
 * when there is nothing to go by. A function that takes long (`drawn`) is not searched so far out: its points in the view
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
  if (!viewportProblem(wide.view)) {
    const result = yield* pointsJob(functions, yield* plotJob(rows, wide), wide, rows.flatMap(row => (!row.ok && row.relation ? [row.relation] : [])),
      { paths: rows.flatMap(row => (!row.ok && row.path ? [row.path] : [])) });
    found.push(...[...result.points].sort((a, b) => Math.abs(a.x - middle) - Math.abs(b.x - middle)).slice(0, MOST));
  }
  const near = spread(here);
  if (!found.length && near) found.push({ x: view.xMin, y: near[0] }, { x: view.xMax, y: near[1] });
  return viewAround(found);
}
