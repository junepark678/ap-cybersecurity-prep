import type { Ref } from 'preact';
import type { FittedModel, Point } from '../fit/fit';
import type { Viewport } from '../plot/viewport';
import type { Clock, Scheduler } from '../scheduler';
import type { Angle } from '../types';

/**
 * What the graph (#716) takes and gives. The workspace (#717) builds against this file.
 *
 * Every row of the calculator is given, in row order, drawn or not: a row may use the names of the others (`a*x` sees
 * `a = 3`, `g(x)` may call a hidden `f`). The graph finds out by itself which rows have a curve; `drawnRows` says it
 * to the caller, who shows the graph only when there is something to draw.
 */

/** One of the six curve colours, counted from 0; a larger number starts again, with a line style. */
export type CurveColour = number;

interface RowBase {
  readonly id: string;
  /** The engine's line of text, as stored. For a fit, the equation as its row shows it: read out, never parsed. */
  readonly text: string;
  readonly colour: CurveColour;
  /** False: not drawn, and still there for the names that other rows use. */
  readonly visible: boolean;
}

/** A row that is typed: a function of x, a relation, a parametric, polar or sequence row, a value, or nothing yet. */
export interface ExpressionRow extends RowBase { readonly kind: 'expression' }

/** The curve of a fitted model (`fit/fit.ts`), drawn from the model itself and not from rounded text. */
export interface FitRow extends RowBase { readonly kind: 'fit'; readonly fit: FittedModel }

export type GraphRow = ExpressionRow | FitRow;

/** The points of one table, drawn as dots. A tap on one shows its coordinates. */
export interface GraphPoints {
  /** The table's id: what `onChoose` gives when one of its points is touched. Not the id of any row. */
  readonly id: string;
  readonly colour: CurveColour;
  readonly visible: boolean;
  readonly points: readonly Point[];
}

/** Light or dark curve colours. Page, ink and grid come from the styles around the graph (`GraphSurface.css`). */
export type GraphTheme = 'light' | 'dark';

export interface GraphSurfaceProps {
  readonly rows: readonly GraphRow[];
  /** Tables, in their order; none by default. */
  readonly points?: readonly GraphPoints[];
  readonly angle: Angle;
  /**
   * The part of the plane that is shown, or null for the home view: equal scales, the origin in the middle, x from
   * -10 to 10 when the graph is wider than tall. The home view follows the size of the graph.
   */
  readonly view: Viewport | null;
  /**
   * The view after a pan, a zoom or a key, and after the graph changed its size (the middle and the scales are kept).
   * Null: back at the home view. Called when the view has come to rest, not while it moves.
   */
  readonly onView: (view: Viewport | null) => void;
  /** Where Home goes instead of the home view above. */
  readonly home?: Viewport | null;
  /** The row or table whose curve is a little stronger and shows its points; null for none. */
  readonly chosen: string | null;
  /** A curve or a point of a table was touched. */
  readonly onChoose: (id: string) => void;
  readonly theme: GraphTheme;
  /** False while the calculator is hidden: running work is stopped and none is started. True by default. */
  readonly active?: boolean;
  /** The handle. Preact 11 gives a function component its `ref` as a prop. */
  readonly ref?: Ref<GraphHandle>;
  /** For tests; the browser's own by default. */
  readonly schedule?: Scheduler;
  readonly now?: Clock;
}

export interface GraphHandle {
  /**
   * Back to the home view (or to `home`), as the Home button does. Where nothing of the rows is in the home view and no
   * `home` is given, it goes on to what `fit` shows, and the Home button is there to say so.
   */
  home(): void;
  /**
   * Zoom to fit (#720): shows the points of the tables and the points of the curves, looked for five times as wide as
   * the view; where a curve has none, a stretch of it. Nothing to show: no change.
   */
  fit(): void;
  /**
   * Goes to where all the points of this table are, with room around them, x and y each by itself, if none of them is
   * in the view now. Gives the view it goes to, or null when it stays.
   */
  reach(id: string): Viewport | null;
  /** Puts the keyboard on the graph: arrows pan, + and - zoom, 0 goes home, Tab or n goes to the next point. */
  focus(): void;
}
