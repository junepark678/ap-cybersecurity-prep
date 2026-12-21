import type { DataRow, Model } from './state';

export interface Point { readonly x: number; readonly y: number }

export type Issue =
  | { readonly code: 'missing'; readonly row: number; readonly column: 'x' | 'y' }
  | { readonly code: 'numeric'; readonly row: number; readonly column: 'x' | 'y' }
  | { readonly code: 'positive'; readonly rows: readonly number[] }
  | { readonly code: 'insufficientData'; readonly count: number }
  | { readonly code: 'illConditioned'; readonly reason: 'equalX' | 'rank' }
  | { readonly code: 'overflow' };

type Coefficients =
  | { readonly model: 'linear'; readonly m: number; readonly b: number; readonly r: number | null }
  | { readonly model: 'quadratic'; readonly a: number; readonly b: number; readonly c: number }
  | { readonly model: 'exponential'; readonly a: number; readonly b: number };

export type FittedModel = Coefficients & {
  readonly r2: number | null;
  readonly predict: (x: number) => number;
  /**
   * The size of the values `predict` works with at x, which its rounding is relative to: the terms of the polynomial in
   * centred x, scaled back, plus the rows' largest |y| (the coefficients come out of sums over the rows). Near a zero of the
   * fit these are much larger than the prediction. For an exponential, the prediction times the size of its exponent.
   */
  readonly size: (x: number) => number;
};

export type FitResult =
  | { readonly points: readonly Point[]; readonly status: 'empty' }
  | { readonly points: readonly Point[]; readonly status: 'invalid'; readonly issues: readonly Issue[] }
  | { readonly points: readonly Point[]; readonly status: 'fit'; readonly fit: FittedModel };

const DECIMAL = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;

export function readNumber(text: string): number | null {
  const value = Number(text);
  return DECIMAL.test(text.trim()) && Number.isFinite(value) ? value : null;
}

function readPoints(rows: readonly DataRow[]) {
  const points: Point[] = [];
  const issues: Issue[] = [];
  const nonpositive: number[] = [];
  rows.forEach(([xText, yText], index) => {
    const xEmpty = xText.trim() === '';
    const yEmpty = yText.trim() === '';
    if (xEmpty && yEmpty) return;
    const row = index + 1;
    const x = readNumber(xText);
    const y = readNumber(yText);
    if (x === null) issues.push({ code: xEmpty ? 'missing' : 'numeric', row, column: 'x' });
    if (y === null) issues.push({ code: yEmpty ? 'missing' : 'numeric', row, column: 'y' });
    if (y !== null && y <= 0) nonpositive.push(row);
    if (x !== null && y !== null) points.push({ x, y });
  });
  return { points, issues, nonpositive };
}

const dot = (u: readonly number[], v: readonly number[]): number =>
  u.reduce((sum, value, index) => sum + value * v[index]!, 0);
const mean = (values: readonly number[]): number => values.reduce((sum, value) => sum + value, 0) / values.length;

/**
 * QR using projections onto 1, z - mean(z), and the part of z² orthogonal to those two columns.
 * With z in [-1, 1], the column norms give a scale-aware rank check. The response is scaled by
 * a power of two so nearby large values keep their differences and dot products stay finite.
 */
function solve(points: readonly Point[], model: Model): FittedModel | Issue {
  const x = points.map(point => point.x);
  const lo = Math.min(...x);
  const hi = Math.max(...x);
  const center = lo / 2 + hi / 2;
  const scale = Math.max(hi - center, center - lo);
  const z = x.map(value => (value - center) / scale);
  const zMean = mean(z);
  const u = z.map(value => value - zMean);
  const uu = dot(u, u);
  if (!(uu > 0)) return { code: 'illConditioned', reason: 'rank' };

  const y = points.map(point => model === 'exponential' ? Math.log(point.y) : point.y);
  const maxY = Math.max(...y.map(Math.abs));
  const yScale = maxY === 0 ? 1 : 2 ** Math.min(1023, Math.floor(Math.log2(maxY)));
  const scaledY = y.map(value => value / yScale);
  const constantY = y.every(value => value === y[0]);
  const yMean = constantY ? scaledY[0]! : mean(scaledY);
  const v = scaledY.map(value => value - yMean);
  const uv = dot(u, v);
  const linearSlope = uv / uu;
  let a0 = yMean - linearSlope * zMean;
  let a1 = linearSlope;
  let a2 = 0;

  if (model === 'quadratic') {
    const squares = z.map(value => value * value);
    const squaresMean = mean(squares);
    const projection = dot(u, squares.map(value => value - squaresMean)) / uu;
    const w = squares.map((value, i) => value - squaresMean - projection * u[i]!);
    const ww = dot(w, w);
    if (!(ww > (Number.EPSILON * points.length) ** 2 * dot(squares, squares))) return { code: 'illConditioned', reason: 'rank' };
    a2 = dot(w, v) / ww;
    a1 -= a2 * projection;
    a0 = yMean - a1 * zMean - a2 * squaresMean;
  }

  const at = (value: number): number => {
    const t = (value - center) / scale;
    if (a1 === 0 && a2 === 0) return a0;
    return (a2 === 0 ? a1 : a2 * t + a1) * t + a0;
  };
  const total = dot(v, v);
  const residual = x.map((value, i) => scaledY[i]! - at(value));
  const r = constantY ? null : Math.max(-1, Math.min(1, uv / Math.sqrt(uu) / Math.sqrt(total)));
  const r2 = model === 'quadratic'
    ? constantY ? null : Math.max(0, 1 - dot(residual, residual) / total)
    : r === null ? null : r * r;
  const intercept = at(0) * yScale;
  const slope = (a1 * yScale) / scale;
  const predict = model === 'exponential'
    ? (value: number) => Math.exp(at(value) * yScale)
    : (value: number) => at(value) * yScale;
  const terms = (value: number): number => {
    const t = (value - center) / scale;
    return (Math.abs(a2 * t * t) + Math.abs(a1 * t) + Math.abs(a0)) * yScale + maxY;
  };
  const size = model === 'exponential'
    ? (value: number) => predict(value) * Math.max(1, terms(value))
    : terms;

  let coefficients: Coefficients;
  if (model === 'quadratic') {
    const a = a2 === 0 ? 0 : (a2 * yScale / scale) / scale;
    const b = a2 === 0 ? slope : ((a1 - 2 * a2 * (center / scale)) * yScale) / scale;
    coefficients = { model, a, b, c: intercept };
  } else if (model === 'exponential') {
    coefficients = { model, a: Math.exp(intercept), b: Math.exp(slope) };
    if (coefficients.a === 0 || coefficients.b === 0) return { code: 'overflow' };
  } else {
    coefficients = { model, m: slope, b: intercept, r };
  }
  if (Object.values(coefficients).some(value => typeof value === 'number' && !Number.isFinite(value)) ||
      (r2 !== null && !Number.isFinite(r2)) || x.some(value => !Number.isFinite(predict(value)))) return { code: 'overflow' };
  return { ...coefficients, r2, predict, size };
}

export function fitRows(rows: readonly DataRow[], model: Model): FitResult {
  const { points, issues, nonpositive } = readPoints(rows);
  if (model === 'exponential' && nonpositive.length) issues.push({ code: 'positive', rows: nonpositive });
  if (issues.length) return { status: 'invalid', points: issues.every(issue => issue.code === 'positive') ? points : [], issues };
  if (!points.length) return { status: 'empty', points };
  const count = model === 'quadratic' ? 3 : 2;
  const distinct = new Set(points.map(point => point.x)).size;
  if (distinct === 1 && points.length > 1) return { status: 'invalid', points, issues: [{ code: 'illConditioned', reason: 'equalX' }] };
  if (distinct < count) return { status: 'invalid', points, issues: [{ code: 'insufficientData', count }] };
  const fit = solve(points, model);
  return 'code' in fit ? { status: 'invalid', points, issues: [fit] } : { status: 'fit', points, fit };
}
