/**
 * The graph of the calculator (#716): one canvas that moves under the hand. `GraphSurface` is the component, `types.ts`
 * its props and handle, `colours.ts` the six curve colours and line styles, `drawnRows` which rows have a curve. The
 * mathematics is `../plot` (sampler, points, relations, paths) and is used as it is.
 */
export { GraphSurface } from './GraphSurface';
export { CURVE_COLOURS, CURVE_COUNT, CURVE_DASHES, curveLook, type CurveLook } from './colours';
export { drawnRows } from './rows';
export { homeView } from './view';
export type { CurveColour, ExpressionRow, FitRow, GraphHandle, GraphPoints, GraphRow, GraphSurfaceProps, GraphTheme } from './types';
export type { Viewport } from '../plot/viewport';
