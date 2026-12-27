import type { CurveColour, GraphTheme } from './types';

/**
 * Six curve colours for a light page and six for a dark one, in the same order: blue, pink, green, yellow, violet, plum.
 * Each stays apart from the others for eyes without red, green or blue cones, by lightness where the hue is lost
 * (`colours.test.ts` holds the distances), and each has its own line style as the second sign. The workspace paints a
 * row's dot with `curveLook(row.colour, theme).colour`.
 */
export const CURVE_COLOURS: Readonly<Record<GraphTheme, readonly string[]>> = {
  light: ['#005dbe', '#f34b89', '#205400', '#a06d00', '#a56efb', '#841f71'],
  dark: ['#1e84f4', '#fe6c7d', '#35f3ba', '#febb06', '#bcb7ff', '#b052b0']
};

/** Dash patterns in CSS pixels, by colour: the first curve is a plain line. */
export const CURVE_DASHES: readonly (readonly number[])[] = [[], [9, 5], [2, 4], [12, 4, 2, 4], [18, 6], [11, 4, 2, 4, 2, 4]];

export const CURVE_COUNT = 6;

export interface CurveLook { readonly colour: string; readonly dash: readonly number[] }

/** The colour and the line style of a curve. Past the sixth the colours come again, each with the next line style, so that no two of thirty-six look alike. */
export function curveLook(colour: CurveColour, theme: GraphTheme): CurveLook {
  const whole = Math.max(0, Math.trunc(colour));
  const index = whole % CURVE_COUNT;
  return { colour: CURVE_COLOURS[theme][index]!, dash: CURVE_DASHES[(index + Math.floor(whole / CURVE_COUNT)) % CURVE_COUNT]! };
}
