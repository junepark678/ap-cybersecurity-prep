import type { CurveColour, GraphTheme } from './types';

/**
 * Six curve colours for a light page and six for a dark one, in the same order: blue, pink, green, yellow, violet, plum.
 * Each stays apart from the others for eyes without red, green or blue cones, by lightness where the hue is lost
 * (`colours.test.ts` holds the distances). The first six rows are solid lines: a dash on the picture means a border
 * that is not part of its region, and nothing else. Line styles come past the sixth row, where a colour comes again,
 * and for every row when more contrast is asked for or the colours are forced. The workspace paints a row's dot with
 * `curveLook(row.colour, theme).colour`.
 */
export const CURVE_COLOURS: Readonly<Record<GraphTheme, readonly string[]>> = {
  light: ['#005dbe', '#f34b89', '#205400', '#a06d00', '#a56efb', '#841f71'],
  dark: ['#1e84f4', '#fe6c7d', '#35f3ba', '#febb06', '#bcb7ff', '#b052b0']
};

/** Dash patterns in CSS pixels: the first is a plain line. */
export const CURVE_DASHES: readonly (readonly number[])[] = [[], [9, 5], [2, 4], [12, 4, 2, 4], [18, 6], [11, 4, 2, 4, 2, 4]];

export const CURVE_COUNT = 6;

export interface CurveLook { readonly colour: string; readonly dash: readonly number[] }

/**
 * The colour and the line style of a curve. The first six are solid; past the sixth the colours come again, each with
 * one of the five dashed styles, so that no two of thirty-six look alike. `styled`: every row has its own line style
 * as a second sign, the first a plain line (more contrast, forced colours).
 */
export function curveLook(colour: CurveColour, theme: GraphTheme, styled = false): CurveLook {
  const whole = Math.max(0, Math.trunc(colour));
  const index = whole % CURVE_COUNT, turn = Math.floor(whole / CURVE_COUNT);
  const style = styled ? (index + turn) % CURVE_COUNT : turn === 0 ? 0 : 1 + (index + turn - 1) % (CURVE_COUNT - 1);
  return { colour: CURVE_COLOURS[theme][index]!, dash: CURVE_DASHES[style]! };
}
