import type { CurveColour, GraphTheme } from './types';

/**
 * Six curve colours for a light page and six for a dark one, in the same order of hue. Each stays apart from the others
 * for eyes without red, green or blue cones (`colours.test.ts` holds the distances), and each has its own line style as
 * the second sign. The workspace paints a row's dot with `curveLook(row.colour, theme).colour`.
 */
export const CURVE_COLOURS: Readonly<Record<GraphTheme, readonly string[]>> = {
  light: ['#2f6fde', '#c9400e', '#0b8a66', '#8b46c7', '#a36f00', '#c2337a'],
  dark: ['#7fb0ff', '#ff9166', '#4fd1a5', '#c79bff', '#e3b341', '#ff86bd']
};

/** Dash patterns in CSS pixels, by colour: the first curve is a plain line. */
export const CURVE_DASHES: readonly (readonly number[])[] = [[], [9, 5], [2, 4], [12, 4, 2, 4], [18, 6], [6, 3, 2, 3, 2, 3]];

export const CURVE_COUNT = 6;

export interface CurveLook { readonly colour: string; readonly dash: readonly number[] }

export function curveLook(colour: CurveColour, theme: GraphTheme): CurveLook {
  const index = ((Math.trunc(colour) % CURVE_COUNT) + CURVE_COUNT) % CURVE_COUNT;
  return { colour: CURVE_COLOURS[theme][index]!, dash: CURVE_DASHES[index]! };
}
