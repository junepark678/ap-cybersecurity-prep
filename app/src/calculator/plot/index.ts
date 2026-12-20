/**
 * The calculator's graph (ADR 0004 section 4): sampling and drawing of several functions of x, with pan, zoom, manual
 * bounds, tracing and a table of values. The workspace mounts `GraphPanel`; everything else here is the engine under it.
 *
 *   viewport.ts  coordinate transforms, pan, zoom, bounds limits     sampler.ts  adaptive sampling, breaks, roots
 *   compile.ts   one row as a function of x on the core evaluator    table.ts    table of values
 *   jobs.ts      cooperative jobs and cancellation                   draw.ts     Canvas 2D drawing
 *   state.ts     the saved viewport and table                        GraphPanel  the component
 */
export { GraphPanel, type GraphPanelProps } from './GraphPanel';
export { compileAll, compileFunction, type CompiledFunction, type PlotFunction, type PlottableFunction } from './compile';
export { sampleFunction, SAMPLING, type Curve, type SampleSpec } from './sampler';
export { plotJob, tableJob, LatestJob, browserScheduler, type PlotEntry } from './jobs';
export { tableForView, tableRows, TABLE_ROWS, type TableRow, type TableSpec } from './table';
export { defaultPlotState, restorePlotState, type PlotState, type RestoredPlotState } from './state';
export {
  axisProblem, DEFAULT_VIEWPORT, panByFraction, panByPixels, pxToX, pxToY, xToPx, yToPx, zoomAt, type PlotRect, type Viewport
} from './viewport';
export { formatNumber } from './numbers';
