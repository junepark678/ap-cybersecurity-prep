/**
 * The calculator's graph (ADR 0004 section 4): sampling and drawing of several functions of x, with pan, zoom, manual
 * bounds, tracing, the roots, intersections, extrema and endpoints found in the view (#349), and a table of values. The workspace mounts `GraphPanel`; everything else here is the engine under it.
 *
 *   viewport.ts  coordinate transforms, pan, zoom, bounds limits     sampler.ts  adaptive sampling, breaks, roots
 *   compile.ts   one row as a function of x on the core evaluator    table.ts    table of values
 *   jobs.ts      cooperative jobs and cancellation                   draw.ts     Canvas 2D drawing
 *   state.ts     the saved viewport and tables                       GraphPanel  the component
 *   points.ts    roots, intersections, extrema and endpoints, checked  points-text.ts  those points in words
 *
 * For the workspace (#347): `GraphPanel` takes every row as `{id, text, visible?}`, in row order, and resolves names
 * through the calculator's row model (`planRowModel`), so a plotted `a*x` sees `a = 3` from another row and `g(x)` can
 * call a hidden `f`; do not pre-filter rows or pass variables in. The state is `{viewport, tables}` plus an `active`
 * flag (false while the calculator is hidden: running jobs are cancelled). Restore with
 * `restorePlotState(saved.viewport, saved.tables)` and save what `onStateChange` gives back.
 */
export { GraphPanel, type GraphPanelProps } from './GraphPanel';
export { compileAll, compileFunction, type CompiledFunction, type PlotFunction, type PlottableFunction, type PlottablePath, type PlottableSequence } from './compile';
export { sampleFunction, SAMPLING, type Curve, type SampleSpec } from './sampler';
export { plotJob, tableJob, LatestJob, browserScheduler, type PlotEntry } from './jobs';
export { honestText, pointsJob, POINTS, type GraphPoint, type PointKind, type PointNote, type PointsResult } from './points';
export { tableForView, tableRows, TABLE_ROWS, type TableRow, type TableSpec } from './table';
export { defaultPlotState, restorePlotState, tableOf, withTable, type PlotState, type RestoredPlotState } from './state';
export {
  axisProblem, DEFAULT_VIEWPORT, panByFraction, panByPixels, pxToX, pxToY, xToPx, yToPx, zoomAt, type PlotRect, type Viewport
} from './viewport';
export { formatNumber } from './numbers';
