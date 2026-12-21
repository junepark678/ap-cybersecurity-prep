import type { ComparisonOp } from '../ast';
import type { Budget } from '../evaluator';
import type { Failure } from '../types';
import type { CompiledRelation, PlottableFunction, Region } from './compile';
import { clamp, formatNumber, niceStep, snapToStep } from './numbers';
import { sampleFunction, SAMPLING, type Curve, type SampleSpec } from './sampler';
import type { Viewport } from './viewport';

/**
 * Relations on the graph (#376): inequalities and equations in x and y, drawn as a boundary and, for an inequality, a shaded
 * region (ADR 0004 section 4, #376 amendment). Three forms, sorted by `classifyRelation`:
 *
 * - `y op f(x)`: the boundary is the function f, sampled by the graph's own sampler like any function, so its breaks, roots and
 *   gaps are the sampler's. The region runs from each drawn piece of the boundary to the top or bottom of the view; where f has
 *   no value, or a piece is withheld, nothing is shaded.
 * - `x op g(y)`: the same along the other axis. g is sampled with the view turned on its side (one sample per pixel row), so a
 *   vertical line `x = 3` is as exact as a horizontal one.
 * - anything else, F(x, y) = left - right against 0: F is evaluated on a grid of points a few pixels apart (the finest the steps
 *   allow, `RELATIONS.gridPx`), and every grid edge whose ends differ is refined by bisection: where the relation starts or stops
 *   holding, or where F starts or stops having a value. The boundary is drawn only through crossings where |F| fell as the
 *   bracket closed (a sign change across a pole or a jump is an edge of the region, never part of the curve), and a cell whose
 *   corners alternate is settled by its centre. A curve or region smaller than a grid cell can be missed, and so can a curve
 *   where the two sides only touch (F never changes sign): it is drawn only through grid points where F is exactly 0. The
 *   legend says both.
 *
 * Like the sampler, everything here is a generator that yields once per evaluation step, and at least once per grid row of work
 * that evaluates nothing, so a scheduler can slice it and cancel it.
 */
export const RELATIONS = {
  /** Grid spacings in pixels, finest first: an implicit relation is sampled at the finest whose grid fits in `gridShare` of its steps. */
  gridPx: [4, 5, 6, 8, 10, 12, 16, 24, 32] as readonly number[],
  /** Share of an implicit relation's steps its grid may take; the rest refines the crossings. */
  gridShare: 0.6,
  /** A crossing is refined until its bracket is this share of a grid edge (a sixteenth of a pixel on a 4-pixel grid). */
  crossingShare: 1 / 64,
  /** Bisections at most for one crossing. */
  crossingProbes: 12,
  /** A sign change is part of the curve only if |F| at its closed bracket is at most this share of |F| at the edge's ends. */
  crossingShrink: 1 / 3,
  /** Share of the grid's cells a boundary may cross before the relation is too fine to follow at this zoom. */
  coarseShare: 0.25,
  /** Spacing in pixels of the lattice the overlap of shaded regions is looked for on. */
  overlapPx: 4
} as const;

/** How a relation looks over the view. Plain data, safe to keep, compare and draw from. */
export interface RelationShape {
  readonly form: 'y' | 'x' | 'implicit';
  /** The shaded side, or null for an equation (a curve only). */
  readonly region: Region | null;
  readonly op: ComparisonOp;
  /** Boundary polylines, each a flat list `[x0, y0, x1, y1, ...]` in math coordinates. Nothing is drawn between two of them. */
  readonly boundary: readonly (readonly number[])[];
  /** Shaded polygons, flat lists in math coordinates, all wound the same way so that they fill as one; empty for an equation. */
  readonly fills: readonly (readonly number[])[];
  /** Form `implicit`: the grid spacing used, in pixels; null for the forms that follow a curve. */
  readonly gridPx: number | null;
  /** So little of the relation can be followed at this zoom that nothing is drawn (too fine, or the curve too coarse). */
  readonly coarse: boolean;
  /** Form `implicit`: crossings left unchecked when the steps ran out; the boundary is left out there. */
  readonly unchecked: boolean;
  /** Form `implicit`: F was exactly zero at every grid point that has a value, so the two sides look equal everywhere. */
  readonly everywhere: boolean;
  /** Form `x`: the boundary as the sampler saw it along y (breaks and unresolved places are y values), for the legend. */
  readonly along: Curve | null;
  /** What the overlap summary reads membership from. */
  readonly membership: Membership;
  readonly failure: Failure | null;
}

/** How to tell whether a point is in a drawn region, the same way it was drawn. */
type Membership =
  | { readonly kind: 'curve'; readonly pieces: readonly (readonly number[])[]; readonly along: 0 | 1 }
  | { readonly kind: 'grid'; readonly grid: Grid }
  | { readonly kind: 'none' };

interface Grid {
  readonly xs: Float64Array;
  readonly ys: Float64Array;
  /** F at node (i, j), row-major by j (y ascending), NaN where it has no value. */
  readonly values: Float64Array;
}

const NONE: readonly never[] = [];

/** True when `value` (F, or y - f, or x - g) satisfies `op` against 0. */
export function holds(value: number, op: ComparisonOp): boolean {
  switch (op) {
    case '<': return value < 0;
    case '<=': return value <= 0;
    case '>': return value > 0;
    case '>=': return value >= 0;
    case '=': return value === 0;
  }
}

/** The comparison a region's side stands for, read as `coordinate - boundary op 0`. */
const sideOp = (region: Region): ComparisonOp => {
  const lower = region.side === 'below' || region.side === 'left';
  return lower ? (region.strict ? '<' : '<=') : (region.strict ? '>' : '>=');
};

/** Shape of a relation `y op f(x)` from the curve of f the plot job sampled. */
export function fromCurveY(curve: Curve, region: Region, view: Viewport): RelationShape {
  const span = view.yMax - view.yMin;
  const edge = region.side === 'below' ? view.yMin - span : view.yMax + span;
  const fills = curve.coarse ? [] : curve.segments.map(piece => closeTo(piece, 1, edge));
  return {
    form: 'y', region, op: sideOp(region), boundary: curve.segments, fills, gridPx: null, coarse: curve.coarse, unchecked: false, everywhere: false,
    along: null, membership: { kind: 'curve', pieces: curve.segments, along: 0 }, failure: null
  };
}

/**
 * A piece of boundary closed into a polygon by the far edge `edge` of the region: along y (`axis` 1) for form y, along x (`axis`
 * 0) for form x. The piece runs in increasing order of its parameter, so the polygon is wound one way for one side.
 */
function closeTo(piece: readonly number[], axis: 0 | 1, edge: number): number[] {
  const polygon = [...piece];
  const last = piece.length - 2;
  if (axis === 1) polygon.push(piece[last]!, edge, piece[0]!, edge);
  else polygon.push(edge, piece[last + 1]!, edge, piece[1]!);
  return polygon;
}

/** The sample spec of the view turned on its side: columns are pixel rows, and the "x" of the sampler is y. */
export function sideways(spec: SampleSpec, rows: number): SampleSpec {
  const { view } = spec;
  return { view: { xMin: view.yMin, xMax: view.yMax, yMin: view.xMin, yMax: view.xMax }, columns: rows, height: spec.columns };
}

/**
 * Samples a relation `x op g(y)` (form x): g along y, with the view on its side, by the graph's own sampler, then turned back.
 * `rows` is the plot's height in pixels. Spends from `allowance` like a function.
 */
export function* sampleRelationX(relation: CompiledRelation, spec: SampleSpec, rows: number, allowance: Budget): Generator<void, RelationShape> {
  const boundary = relation.boundary!;
  const curve = yield* sampleFunction(boundary, sideways(spec, rows), allowance);
  const empty = { form: 'x' as const, region: relation.region, op: relation.op, gridPx: null, unchecked: false, everywhere: false };
  if (curve.failure) return { ...empty, boundary: NONE, fills: NONE, coarse: false, along: null, membership: { kind: 'none' }, failure: curve.failure };
  const pieces = curve.segments.map(piece => {
    const turned: number[] = [];
    for (let at = 0; at < piece.length; at += 2) turned.push(piece[at + 1]!, piece[at]!);
    return turned;
  });
  const span = spec.view.xMax - spec.view.xMin;
  const region = relation.region;
  const edge = region?.side === 'left' ? spec.view.xMin - span : spec.view.xMax + span;
  const fills = region && !curve.coarse ? pieces.map(piece => closeTo(piece, 0, edge)) : [];
  return { ...empty, boundary: pieces, fills, coarse: curve.coarse, along: curve, membership: { kind: 'curve', pieces, along: 1 }, failure: null };
}

/** The steps ran out: what was found stands, the rest is unchecked. */
class Starved extends Error {}

/** Two grid nodes, as indexes into `values`, and what lies between them. */
interface Crossing {
  readonly x: number;
  readonly y: number;
  /** True when the relation's boundary passes here (F crosses zero, and falls as the bracket closes). */
  readonly curve: boolean;
}

/** In, out, or no value: the state of a grid node. */
const enum State { Out = 0, In = 1, Undefined = 2 }

/**
 * Samples an implicit relation F(x, y) op 0 over the view (see the module comment). `spec.columns` and `spec.height` are the plot
 * area in pixels. Spends from `allowance`; a relation whose grid does not fit even at the coarsest spacing fails `budgetExceeded`.
 */
export function* sampleImplicit(relation: CompiledRelation, spec: SampleSpec, allowance: Budget): Generator<void, RelationShape> {
  const { view } = spec;
  const width = clamp(Math.floor(spec.columns), 1, SAMPLING.maxColumns);
  const height = clamp(Math.floor(spec.height), 1, SAMPLING.maxColumns);
  const base = { form: 'implicit' as const, region: relation.region, op: relation.op, along: null };
  const failed = (failure: Failure): RelationShape => ({
    ...base, boundary: NONE, fills: NONE, gridPx: null, coarse: false, unchecked: false, everywhere: false, membership: { kind: 'none' }, failure
  });
  const tooLong = (): Failure => ({ code: 'budgetExceeded', span: { start: 0, end: relation.text.length }, message: 'The calculation is too long to finish.' });
  // Every value read below passes `op` to `holds`; an equation's two sides are told apart by sign instead.
  const test: ComparisonOp = relation.op === '=' ? '>' : relation.op;

  // What one evaluation costs, read at the middle of the view: it sets the grid's spacing.
  const before = allowance.remaining;
  const probe = yield* relation.evaluate((view.xMin + view.xMax) / 2, (view.yMin + view.yMax) / 2, allowance);
  if (typeof probe !== 'number' && probe.code === 'budgetExceeded') return failed(tooLong());
  const cost = Math.max(1, before - allowance.remaining);
  let spacing = 0;
  for (const px of RELATIONS.gridPx) {
    const nodes = (relation.uses.x ? Math.ceil(width / px) + 1 : 1) * (relation.uses.y ? Math.ceil(height / px) + 1 : 1);
    if (nodes * cost <= RELATIONS.gridShare * allowance.remaining) { spacing = px; break; }
  }
  if (!spacing) return failed(tooLong());
  const nx = Math.ceil(width / spacing);
  const ny = Math.ceil(height / spacing);
  const xs = new Float64Array(nx + 1);
  const ys = new Float64Array(ny + 1);
  for (let i = 0; i <= nx; i += 1) xs[i] = i === nx ? view.xMax : view.xMin + (view.xMax - view.xMin) * (i * spacing / width);
  for (let j = 0; j <= ny; j += 1) ys[j] = j === ny ? view.yMax : view.yMin + (view.yMax - view.yMin) * (j * spacing / height);

  function* value(x: number, y: number): Generator<void, number> {
    const result = yield* relation.evaluate(x, y, allowance);
    if (typeof result === 'number') return result;
    if (result.code === 'budgetExceeded') throw new Starved();
    return Number.NaN;
  }

  // The grid. A relation in x alone is read once per column, one in y alone once per row.
  const values = new Float64Array((nx + 1) * (ny + 1));
  const at = (i: number, j: number): number => j * (nx + 1) + i;
  try {
    if (relation.uses.x && relation.uses.y) {
      for (let j = 0; j <= ny; j += 1) for (let i = 0; i <= nx; i += 1) values[at(i, j)] = yield* value(xs[i]!, ys[j]!);
    } else if (relation.uses.x) {
      for (let i = 0; i <= nx; i += 1) {
        const v = yield* value(xs[i]!, ys[0]!);
        for (let j = 0; j <= ny; j += 1) values[at(i, j)] = v;
      }
    } else {
      for (let j = 0; j <= ny; j += 1) {
        const v = yield* value(xs[0]!, ys[j]!);
        for (let i = 0; i <= nx; i += 1) values[at(i, j)] = v;
      }
    }
  } catch (error) {
    if (!(error instanceof Starved)) throw error;
    return failed(tooLong());
  }
  const grid: Grid = { xs, ys, values };
  const state = (v: number): State => (Number.isNaN(v) ? State.Undefined : holds(v, test) ? State.In : State.Out);
  const states = new Uint8Array(values.length);
  let defined = 0;
  let zeros = 0;
  for (let k = 0; k < values.length; k += 1) {
    states[k] = state(values[k]!);
    if (!Number.isNaN(values[k]!)) { defined += 1; if (values[k] === 0) zeros += 1; }
  }
  yield;
  const shape = (rest: Pick<RelationShape, 'boundary' | 'fills' | 'coarse' | 'unchecked'>): RelationShape =>
    ({ ...base, ...rest, gridPx: spacing, everywhere: defined > 0 && zeros === defined, membership: { kind: 'grid', grid }, failure: null });

  // Too fine to follow: a boundary through a large share of the cells is not a curve a grid can draw.
  let crossed = 0;
  for (let j = 0; j < ny; j += 1) {
    for (let i = 0; i < nx; i += 1) {
      const a = states[at(i, j)]!, b = states[at(i + 1, j)]!, c = states[at(i + 1, j + 1)]!, d = states[at(i, j + 1)]!;
      if ((a !== b || b !== c || c !== d) && (a !== State.Undefined || b !== State.Undefined || c !== State.Undefined || d !== State.Undefined)) crossed += 1;
    }
    yield;
  }
  if (crossed > RELATIONS.coarseShare * nx * ny && nx * ny >= 16) return shape({ boundary: NONE, fills: NONE, coarse: true, unchecked: false });

  // Each grid edge whose ends differ, refined once and shared by the two cells beside it. Horizontal edges are keyed 2k, vertical 2k + 1.
  const crossings = new Map<number, Crossing>();
  let unchecked = false;
  let starved = false;
  function* refine(xa: number, ya: number, sa: State, xb: number, yb: number, sb: State, fa: number, fb: number): Generator<void, Crossing> {
    // Linear placement between the ends: what is drawn when the steps have run out, with no curve through it.
    const rough = (): Crossing => {
      const t = sa !== State.Undefined && sb !== State.Undefined && fa !== fb ? clamp(fa / (fa - fb), 0, 1) : 0.5;
      return { x: xa + (xb - xa) * t, y: ya + (yb - ya) * t, curve: false };
    };
    if (starved) { unchecked = true; return rough(); }
    let lowX = xa, lowY = ya, lowF = fa, highX = xb, highY = yb, highF = fb;
    const domain = sa === State.Undefined || sb === State.Undefined;
    const lowState = sa;
    const closeEnough = RELATIONS.crossingShare * Math.hypot(xb - xa, yb - ya);
    let gap = false;
    try {
      for (let probe = 0; probe < RELATIONS.crossingProbes && Math.hypot(highX - lowX, highY - lowY) > closeEnough; probe += 1) {
        const mx = lowX + (highX - lowX) / 2, my = lowY + (highY - lowY) / 2;
        if ((mx === lowX && my === lowY) || (mx === highX && my === highY)) break;
        const f = yield* value(mx, my);
        const s = state(f);
        if (!domain && s === State.Undefined) { gap = true; lowX = mx; lowY = my; break; }
        if (domain ? (s === State.Undefined) === (lowState === State.Undefined) : s === lowState) { lowX = mx; lowY = my; lowF = f; }
        else { highX = mx; highY = my; highF = f; }
      }
    } catch (error) {
      if (!(error instanceof Starved)) throw error;
      starved = true;
      unchecked = true;
      return rough();
    }
    if (domain || gap) return { x: lowX + (highX - lowX) / 2, y: lowY + (highY - lowY) / 2, curve: false };
    // A crossing of the curve: |F| must have fallen as the bracket closed. A pole or a jump keeps it large.
    const fell = Math.max(Math.abs(lowF), Math.abs(highF)) <= RELATIONS.crossingShrink * Math.max(Math.abs(fa), Math.abs(fb));
    const t = lowF !== highF && Number.isFinite(lowF) && Number.isFinite(highF) ? clamp(lowF / (lowF - highF), 0, 1) : 0.5;
    return { x: lowX + (highX - lowX) * t, y: lowY + (highY - lowY) * t, curve: fell };
  }
  function* crossingOn(horizontal: boolean, i: number, j: number): Generator<void, Crossing> {
    const key = 2 * at(i, j) + (horizontal ? 0 : 1);
    const known = crossings.get(key);
    if (known) return known;
    const ka = at(i, j), kb = horizontal ? at(i + 1, j) : at(i, j + 1);
    const found = yield* refine(xs[i]!, ys[j]!, states[ka]!, horizontal ? xs[i + 1]! : xs[i]!, horizontal ? ys[j]! : ys[j + 1]!, states[kb]!, values[ka]!, values[kb]!);
    crossings.set(key, found);
    return found;
  }

  // Cells: walked around their edge, counter-clockwise from the lower left corner, so every polygon winds the same way.
  const fills: number[][] = [];
  const chords: [number, number][] = [];
  const shade = relation.region !== null;
  let run: number[] | null = null;
  for (let j = 0; j < ny; j += 1) {
    run = null;
    for (let i = 0; i < nx; i += 1) {
      const corners = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)] as const;
      const s = corners.map(k => states[k]!);
      if (s.every(value => value === s[0])) {
        // A whole cell in the region joins the run of whole cells to its left: one rectangle per run.
        if (shade && s[0] === State.In) {
          if (run) { run[2] = xs[i + 1]!; run[4] = xs[i + 1]!; } else { run = [xs[i]!, ys[j]!, xs[i + 1]!, ys[j]!, xs[i + 1]!, ys[j + 1]!, xs[i]!, ys[j + 1]!]; fills.push(run); }
        } else run = null;
        continue;
      }
      run = null;
      // The perimeter: corner 0, its edge to corner 1, corner 1, ... Each edge whose ends differ has one crossing.
      const edges: ({ readonly key: number; readonly point: Crossing } | null)[] = [];
      const edgeOf = [[true, i, j], [false, i + 1, j], [true, i, j + 1], [false, i, j]] as const;
      for (let e = 0; e < 4; e += 1) {
        if (s[e] === s[(e + 1) % 4]) { edges.push(null); continue; }
        const [horizontal, ei, ej] = edgeOf[e]!;
        const point = yield* crossingOn(horizontal, ei, ej);
        edges.push({ key: 2 * at(ei, ej) + (horizontal ? 0 : 1), point });
      }
      // Runs of the perimeter inside the region: each from the crossing where it enters to the one where it leaves.
      const runs: { entry: { key: number; point: Crossing }; exit: { key: number; point: Crossing }; corners: number[] }[] = [];
      const start = s.findIndex((value, index) => value !== State.In && s[(index + 1) % 4] === State.In);
      if (start >= 0) {
        for (let step = 0, e = start; step < 4; step += 1, e = (e + 1) % 4) {
          const next = (e + 1) % 4;
          if (s[e] !== State.In && s[next] === State.In) runs.push({ entry: edges[e]!, exit: edges[e]!, corners: [] });
          if (s[next] === State.In) runs[runs.length - 1]!.corners.push(next);
          if (s[next] === State.In && s[(next + 1) % 4] !== State.In) runs[runs.length - 1]!.exit = edges[next]!;
        }
      }
      // A saddle (two runs): its centre says whether the runs join across the middle.
      let joined = false;
      if (runs.length === 2) {
        try {
          if (!starved) joined = state(yield* value((xs[i]! + xs[i + 1]!) / 2, (ys[j]! + ys[j + 1]!) / 2)) === State.In;
        } catch (error) {
          if (!(error instanceof Starved)) throw error;
          starved = true;
          unchecked = true;
        }
      }
      const corner = (index: number): [number, number] => [xs[index === 1 || index === 2 ? i + 1 : i]!, ys[index >= 2 ? j + 1 : j]!];
      const pathOf = (piece: (typeof runs)[number]): number[] => [
        piece.entry.point.x, piece.entry.point.y, ...piece.corners.flatMap(corner), piece.exit.point.x, piece.exit.point.y
      ];
      const chord = (from: { key: number; point: Crossing }, to: { key: number; point: Crossing }): void => {
        // Only between two crossings of the curve: an edge of the domain, a pole or a jump is no part of it.
        if (from.point.curve && to.point.curve) chords.push([from.key, to.key]);
      };
      if (runs.length === 1) {
        if (shade) fills.push(pathOf(runs[0]!));
        chord(runs[0]!.exit, runs[0]!.entry);
      } else if (runs.length === 2) {
        const [first, second] = runs as [(typeof runs)[number], (typeof runs)[number]];
        if (joined) {
          if (shade) fills.push([...pathOf(first), ...pathOf(second)]);
          chord(first.exit, second.entry);
          chord(second.exit, first.entry);
        } else {
          if (shade) fills.push(pathOf(first), pathOf(second));
          chord(first.exit, first.entry);
          chord(second.exit, second.entry);
        }
      }
    }
    yield;
  }

  // Chords that share a crossing join into polylines, so a dashed boundary keeps its dashes along the curve.
  const neighbours = new Map<number, number[]>();
  for (const [a, b] of chords) {
    neighbours.set(a, [...(neighbours.get(a) ?? []), b]);
    neighbours.set(b, [...(neighbours.get(b) ?? []), a]);
  }
  const used = new Set<string>();
  const chordKey = (a: number, b: number): string => (a < b ? `${a}:${b}` : `${b}:${a}`);
  const boundary: number[][] = [];
  const walk = (from: number, to: number): number[] => {
    const line = [crossings.get(from)!.x, crossings.get(from)!.y];
    let previous = from, current = to;
    for (;;) {
      used.add(chordKey(previous, current));
      line.push(crossings.get(current)!.x, crossings.get(current)!.y);
      const next = (neighbours.get(current) ?? []).find(candidate => candidate !== previous && !used.has(chordKey(current, candidate)));
      if (next === undefined) return line;
      previous = current;
      current = next;
    }
  };
  // Open lines start at an end (one neighbour); what is left is closed loops.
  for (const [key, list] of neighbours) if (list.length === 1 && !used.has(chordKey(key, list[0]!))) boundary.push(walk(key, list[0]!));
  for (const [a, b] of chords) if (!used.has(chordKey(a, b))) boundary.push(walk(a, b));
  yield;
  return shape({ boundary, fills, coarse: false, unchecked });
}

/**
 * Whether the drawn region of `shape` contains (x, y), read from what was drawn: the boundary curve's pieces (forms y and x),
 * or the grid (bilinear between the four corners of the cell, or the nearest corner where one has no value). Used to look for
 * where shaded regions overlap; a point found that way is checked by evaluation before it is shown.
 */
export function insideDrawn(shape: RelationShape, x: number, y: number): boolean {
  const { membership } = shape;
  if (!shape.region || membership.kind === 'none') return false;
  if (membership.kind === 'curve') {
    const [t, v] = membership.along === 0 ? [x, y] : [y, x];
    for (const piece of membership.pieces) {
      const first = piece[membership.along]!, last = piece[piece.length - 2 + membership.along]!;
      if (t < first || t > last) continue;
      const boundary = interpolate(piece, membership.along, t);
      return holds(v - boundary, shape.op);
    }
    return false;
  }
  const { xs, ys, values } = membership.grid;
  const i = cellOf(xs, x), j = cellOf(ys, y);
  const u = clamp((x - xs[i]!) / (xs[i + 1]! - xs[i]!), 0, 1), w = clamp((y - ys[j]!) / (ys[j + 1]! - ys[j]!), 0, 1);
  const row = xs.length;
  const f00 = values[j * row + i]!, f10 = values[j * row + i + 1]!, f01 = values[(j + 1) * row + i]!, f11 = values[(j + 1) * row + i + 1]!;
  if ([f00, f10, f01, f11].some(Number.isNaN)) {
    const nearest = values[(w < 0.5 ? j : j + 1) * row + (u < 0.5 ? i : i + 1)]!;
    return !Number.isNaN(nearest) && holds(nearest, shape.op);
  }
  return holds(f00 * (1 - u) * (1 - w) + f10 * u * (1 - w) + f01 * (1 - u) * w + f11 * u * w, shape.op);
}

/**
 * The cell of ascending grid lines `edges` that holds t: the last i, at most the last cell, with edges[i] <= t (0 below the
 * first line). Found by the lines themselves, not by their count: the last cell of a grid is cut short by the view's edge.
 */
function cellOf(edges: Float64Array, t: number): number {
  let low = 0, high = edges.length - 2;
  while (low < high) {
    const middle = (low + high + 1) >> 1;
    if (edges[middle]! <= t) low = middle;
    else high = middle - 1;
  }
  return low;
}

/** The value along a piece `[a0, b0, a1, b1, ...]` at parameter t, where the parameter is the coordinate at `along`. */
function interpolate(piece: readonly number[], along: 0 | 1, t: number): number {
  let low = 0, high = piece.length / 2 - 1;
  while (high - low > 1) {
    const middle = (low + high) >> 1;
    if (piece[2 * middle + along]! <= t) low = middle; else high = middle;
  }
  const t0 = piece[2 * low + along]!, t1 = piece[2 * high + along]!;
  const v0 = piece[2 * low + 1 - along]!, v1 = piece[2 * high + 1 - along]!;
  return t1 === t0 ? v0 : v0 + (v1 - v0) * (t - t0) / (t1 - t0);
}

/** A shaded row, for the overlap summary: what it looks like, and the relation itself, to check a point by evaluation. */
export interface Shaded {
  readonly id: string;
  readonly shape: RelationShape;
  /** Whether the relation holds at (x, y), by evaluation; null when the steps ran out. */
  readonly holdsAt: (x: number, y: number, budget: Budget) => Generator<void, boolean | null>;
}

/** Where the shaded regions of two or more inequalities overlap in the view (#376). */
export interface Overlap {
  /** The shaded rows, in row order. */
  readonly ids: readonly string[];
  /** Some lattice point of the view lies in every drawn region. */
  readonly found: boolean;
  /** A point checked by evaluation to satisfy every one of them, printed exactly as checked; null when none could be confirmed. */
  readonly witness: { readonly x: number; readonly y: number; readonly xText: string; readonly yText: string } | null;
}

/** `holdsAt` of a relation `y op f(x)`: f evaluated at x, y compared with it. */
export function holdsY(fn: PlottableFunction, region: Region): Shaded['holdsAt'] {
  const op = sideOp(region);
  return function* (x, y, budget) {
    const f = yield* fn.evaluate(x, budget);
    if (typeof f !== 'number') return f.code === 'budgetExceeded' ? null : false;
    return holds(y - f, op);
  };
}

/** `holdsAt` of a relation of form x or implicit: F evaluated at (x, y), against 0. */
export function holdsF(relation: CompiledRelation): Shaded['holdsAt'] {
  const op: ComparisonOp = relation.region && relation.form === 'x' ? sideOp(relation.region) : relation.op;
  return function* (x, y, budget) {
    const f = yield* relation.evaluate(x, y, budget);
    if (typeof f !== 'number') return f.code === 'budgetExceeded' ? null : false;
    return holds(f, op);
  };
}

/**
 * Looks for a point in every shaded region at once. The view is read on a lattice `RELATIONS.overlapPx` apart from what was drawn
 * (`insideDrawn`); among the lattice points in all of them, the one deepest inside is taken, moved to a round number nearby
 * (coarsest first) and checked by evaluating every relation at exactly the coordinates printed. Only a point that passes is
 * shown. When no lattice point is in all of them, nothing is claimed beyond that.
 */
export function* overlapOf(shaded: readonly Shaded[], spec: SampleSpec, budget: Budget): Generator<void, Overlap> {
  const ids = shaded.map(row => row.id);
  const { view } = spec;
  const nx = Math.max(1, Math.floor(spec.columns / RELATIONS.overlapPx));
  const ny = Math.max(1, Math.floor(spec.height / RELATIONS.overlapPx));
  const xAt = (i: number): number => view.xMin + (view.xMax - view.xMin) * (i + 0.5) / nx;
  const yAt = (j: number): number => view.yMin + (view.yMax - view.yMin) * (j + 0.5) / ny;
  const inAll = (x: number, y: number): boolean => shaded.every(row => insideDrawn(row.shape, x, y));
  // Distance in lattice steps to the nearest point outside the overlap or the view (chessboard distance, two passes).
  const depth = new Int32Array(nx * ny);
  const get = (i: number, j: number): number => (i < 0 || j < 0 || i >= nx || j >= ny ? 0 : depth[j * nx + i]!);
  let found = false;
  for (let j = 0; j < ny; j += 1) {
    for (let i = 0; i < nx; i += 1) {
      if (!inAll(xAt(i), yAt(j))) continue;
      found = true;
      depth[j * nx + i] = 1 + Math.min(get(i - 1, j), get(i, j - 1), get(i - 1, j - 1), get(i + 1, j - 1));
    }
    yield;
  }
  if (!found) return { ids, found, witness: null };
  let best = -1, bestDepth = 0, bestCentre = Infinity;
  for (let j = ny - 1; j >= 0; j -= 1) {
    for (let i = nx - 1; i >= 0; i -= 1) {
      const k = j * nx + i;
      if (!depth[k]) continue;
      depth[k] = Math.min(depth[k]!, 1 + Math.min(get(i + 1, j), get(i, j + 1), get(i + 1, j + 1), get(i - 1, j + 1)));
      const centre = Math.hypot(i + 0.5 - nx / 2, j + 0.5 - ny / 2);
      if (depth[k]! > bestDepth || (depth[k] === bestDepth && centre < bestCentre)) { best = k; bestDepth = depth[k]!; bestCentre = centre; }
    }
    yield;
  }
  const cx = xAt(best % nx), cy = yAt(Math.floor(best / nx));
  // Round coordinates first: (2, -1) reads better than (2.04761904, -0.9847), and is checked exactly as printed.
  for (const parts of [4, 10, 20, 50, 100, 200, 1000]) {
    const x = snapToStep(cx, niceStep((view.xMax - view.xMin) / parts));
    const y = snapToStep(cy, niceStep((view.yMax - view.yMin) / parts));
    const xText = formatNumber(x, 12), yText = formatNumber(y, 12);
    if (Number(xText) !== x || Number(yText) !== y || x < view.xMin || x > view.xMax || y < view.yMin || y > view.yMax || !inAll(x, y)) continue;
    let all = true;
    for (const row of shaded) {
      const verdict = yield* row.holdsAt(x, y, budget);
      if (verdict !== true) { all = false; break; }
    }
    if (all) return { ids, found, witness: { x, y, xText, yText } };
  }
  return { ids, found, witness: null };
}
