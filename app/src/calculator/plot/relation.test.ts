import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileAll, type CompiledFunction, type CompiledRelation, type PlottableFunction } from './compile';
import { overlapJob, plotJob, type PlotEntry } from './jobs';
import { insideDrawn, type RelationShape } from './relation';
import type { SampleSpec } from './sampler';
import { DEFAULT_VIEWPORT } from './viewport';

/** The calculator's own graph size (321 by 199 plot pixels) and a larger one, over the default view. */
const SMALL: SampleSpec = { view: DEFAULT_VIEWPORT, columns: 321, height: 199 };
const LARGE: SampleSpec = { view: DEFAULT_VIEWPORT, columns: 800, height: 400 };

const rows = (...texts: string[]) => texts.map((text, index) => ({ id: `r${index}`, text }));
const compile = (...texts: string[]): CompiledFunction[] => compileAll(rows(...texts), 'radians');
const relationOf = (fn: CompiledFunction): CompiledRelation => {
  if (fn.ok || !fn.relation) throw new Error(`${fn.text} is not a relation`);
  return fn.relation;
};
const plot = (spec: SampleSpec, ...texts: string[]): PlotEntry[] => finish(plotJob(compile(...texts), spec));
const shapeOf = (entry: PlotEntry): RelationShape => {
  if (!entry.relation) throw new Error(`${entry.text} has no relation: ${JSON.stringify(entry.failure)}`);
  return entry.relation;
};
const points = (line: readonly number[]): [number, number][] =>
  Array.from({ length: line.length / 2 }, (_, index) => [line[2 * index]!, line[2 * index + 1]!]);

describe('classifying a relation (#376)', () => {
  it('reads y op f(x), either way round, as a function of x with its region', () => {
    const [less, greater, flipped] = compile('y < 2x + 1', 'y >= x^2', '2x + 1 > y') as PlottableFunction[];
    expect(less).toMatchObject({ ok: true, label: 'r1', region: { side: 'below', strict: true } });
    expect(greater).toMatchObject({ ok: true, label: 'r2', region: { side: 'above', strict: false } });
    expect(flipped).toMatchObject({ ok: true, label: 'r3', region: { side: 'below', strict: true } });
    expect(less!.valueAt(2)).toBe(5);
  });

  it('reads y = f(x) as the function it is, named like a bare expression', () => {
    const [equation, written, bare] = compile('y = x^2 - 2', '3x = y', 'x^2 - 2') as PlottableFunction[];
    expect(equation).toMatchObject({ ok: true, label: 'y1' });
    expect(equation!.region).toBeUndefined();
    expect(written).toMatchObject({ ok: true, label: 'y2' });
    expect(equation!.valueAt(3)).toBe(bare!.valueAt(3));
  });

  it('reads x op g(y) along y, and everything else as implicit', () => {
    const [line, sideways, circle, disc, product] = compile('x = 3', 'y^2 - 4 < x', 'x^2 + y^2 = 25', 'x^2 + y^2 <= 9', 'x*y > 1').map(relationOf);
    expect(line).toMatchObject({ form: 'x', op: '=', region: null, uses: { x: true, y: false } });
    expect(sideways).toMatchObject({ form: 'x', op: '>', region: { side: 'right', strict: true } });
    expect(circle).toMatchObject({ form: 'implicit', op: '=', region: null, uses: { x: true, y: true } });
    expect(disc).toMatchObject({ form: 'implicit', op: '<=', region: { side: 'below', strict: false } });
    expect(product).toMatchObject({ form: 'implicit', op: '>', region: { side: 'above', strict: true } });
    expect(finish(circle!.evaluate(3, 4, { remaining: 1000 }))).toBe(0);
    expect(finish(line!.evaluate(5, 100, { remaining: 1000 }))).toBe(2);
  });

  it('refuses a chain and a comparison with no x or y, and says why', () => {
    const [chain, constant] = compile('1 < x < 3', '2 < 5');
    expect(chain).toMatchObject({ ok: false, reason: 'unsupported', label: 'r1', failure: { code: 'syntax', span: { start: 6, end: 7 } } });
    expect((chain as { failure: { message: string } }).failure.message).toMatch(/each comparison on its own row/);
    expect(constant).toMatchObject({ ok: false, reason: 'unsupported', failure: { code: 'syntax' } });
    expect((constant as { failure: { message: string } }).failure.message).toMatch(/no x or y/);
  });

  it('draws a relation in the coordinates x and y, even beside a row that defines one', () => {
    // `y = 3` is a horizontal line; a relation in y beside it is still in the coordinate y.
    const [flat, circle] = compile('y = 3', 'x^2 + y^2 = 25');
    expect(flat).toMatchObject({ ok: true, label: 'y1' });
    expect(finish(relationOf(circle!).evaluate(0, 5, { remaining: 1000 }))).toBe(0);
    const [vertical, bare] = compile('x = 3', 'x + 1');
    expect(relationOf(vertical!)).toMatchObject({ form: 'x' });
    expect((bare as PlottableFunction).valueAt(10)).toBe(11);
  });

  it('keeps a coordinate definition\'s value for the other rows, as the calculator does, and draws it too (review of #376)', () => {
    // As on main: `y = 2` beside `f(x) = x + y` makes f(2) = 4, and `x = 3` beside `f(t) = x*t` makes f(2) = 6.
    const [level, f] = compile('y = 2', 'f(x) = x + y');
    expect(level).toMatchObject({ ok: true, label: 'y1' });
    expect((level as PlottableFunction).valueAt(-7)).toBe(2);
    expect(f).toMatchObject({ ok: true, label: 'f(x)' });
    expect((f as PlottableFunction).valueAt(2)).toBe(4);
    const [vertical, g] = compile('x = 3', 'f(t) = x*t');
    expect(relationOf(vertical!)).toMatchObject({ form: 'x', label: 'r1' });
    expect(finish(relationOf(vertical!).evaluate(5, 0, { remaining: 1000 }))).toBe(2);
    expect((g as PlottableFunction).valueAt(2)).toBe(6);
    // A definition in the other coordinate is still a curve to draw, and its error reaches the rows that use it, as on main.
    const [line, uses] = compile('y = 2x + 1', 'f(t) = y*t');
    expect((line as PlottableFunction).valueAt(1)).toBe(3);
    expect((uses as PlottableFunction).valueAt(2)).toMatchObject({ code: 'unknownName', message: "'y' has an error: Unknown name 'x'." });
  });

  it('reads a call of a built-in function on the left as one side of a comparison, not as a definition (review of #376)', () => {
    const [abs, root, flipped] = compile('abs(x) = y', 'sqrt(x + 1) = y', 'sin(x) < y') as PlottableFunction[];
    expect(abs).toMatchObject({ ok: true, label: 'y1' });
    expect(abs!.valueAt(-3)).toBe(3);
    expect(root).toMatchObject({ ok: true, label: 'y2' });
    expect(root!.valueAt(3)).toBe(2);
    expect(flipped).toMatchObject({ ok: true, label: 'r3', region: { side: 'above', strict: true } });
  });

  it('uses the rows a relation names, and fails with them', () => {
    const [, , inside] = compile('r = 5', 'c(t) = t^2', 'c(x) + c(y) < r^2');
    expect(finish(relationOf(inside!).evaluate(3, 3, { remaining: 1000 }))).toBe(-7);
    const [, broken] = compile('a = 1/0', 'y < a*x');
    expect(finish((broken as PlottableFunction).definition())).toMatchObject({ code: 'divisionByZero' });
    expect(compile('y < q*x')[0]).toMatchObject({ ok: false, reason: 'failure', failure: { code: 'unknownName' } });
  });
});

describe('drawing a relation', () => {
  it('draws a vertical line x = 3 from the bottom of the view to the top, at x = 3 exactly', () => {
    const shape = shapeOf(plot(SMALL, 'x = 3')[0]!);
    expect(shape.form).toBe('x');
    expect(shape.boundary).toHaveLength(1);
    const line = points(shape.boundary[0]!);
    for (const [x] of line) expect(x).toBe(3);
    expect(line[0]![1]).toBe(-10);
    expect(line[line.length - 1]![1]).toBe(10);
    expect(shape.fills).toEqual([]);
  });

  it('draws a circle as one closed loop through points on it', () => {
    for (const spec of [SMALL, LARGE]) {
      const shape = shapeOf(plot(spec, 'x^2 + y^2 = 25')[0]!);
      expect(shape.form).toBe('implicit');
      expect(shape.boundary).toHaveLength(1);
      const loop = points(shape.boundary[0]!);
      expect(loop[0]).toEqual(loop[loop.length - 1]);
      for (const [x, y] of loop) expect(Math.abs(Math.hypot(x, y) - 5)).toBeLessThan(1e-3);
      expect(shape.fills).toEqual([]);
    }
  });

  it('shades a disc, and only the disc', () => {
    const shape = shapeOf(plot(SMALL, 'x^2 + y^2 < 9')[0]!);
    expect(shape.region).toEqual({ side: 'below', strict: true });
    expect(insideDrawn(shape, 0, 0)).toBe(true);
    expect(insideDrawn(shape, 2.9, 0)).toBe(true);
    expect(insideDrawn(shape, 3.1, 0)).toBe(false);
    expect(insideDrawn(shape, 9, 9)).toBe(false);
  });

  it('shades below a strict line and above an inclusive one', () => {
    const [below, above] = plot(SMALL, 'y < 2x + 1', 'y >= -x + 4').map(shapeOf);
    expect(insideDrawn(below!, 0, 0)).toBe(true);
    expect(insideDrawn(below!, 0, 2)).toBe(false);
    expect(insideDrawn(above!, 0, 5)).toBe(true);
    expect(insideDrawn(above!, 0, 3)).toBe(false);
  });

  it('finds the overlap of a system and checks a point of it, and finds none for parallel strips', () => {
    const fns = compile('y < 2x + 1', 'y >= -x + 4');
    const entries = finish(plotJob(fns, SMALL));
    const overlap = finish(overlapJob(fns, entries, SMALL))!;
    expect(overlap.found).toBe(true);
    const { x, y } = overlap.witness!;
    expect(y < 2 * x + 1 && y >= -x + 4).toBe(true);

    const parallel = compile('y > x + 2', 'y < x - 1');
    const none = finish(overlapJob(parallel, finish(plotJob(parallel, SMALL)), SMALL))!;
    expect(none).toEqual({ ids: ['r0', 'r1'], found: false, witness: null });
  });

  it('reads the grid by its own lines, where the last cell is cut short by the edge of the view (review of #376)', () => {
    // At 325 columns a 4-pixel grid has 81 whole cells and a last one of 1 pixel. 2x < 10 is drawn on that grid; x > 4.7 along
    // y. The lattice point (4.93827..., 0) is in both, and the overlap is found there or nearby, checked by evaluation.
    const spec: SampleSpec = { view: DEFAULT_VIEWPORT, columns: 325, height: 199 };
    const fns = compile('2x < 10', 'x > 4.7');
    const entries = finish(plotJob(fns, spec));
    const grid = shapeOf(entries[0]!);
    expect(grid.form).toBe('implicit');
    expect(insideDrawn(grid, 4.93827, 0)).toBe(true);
    expect(insideDrawn(grid, 5.06, 0)).toBe(false);
    expect(insideDrawn(grid, 9.99, 9.99)).toBe(false);
    expect(insideDrawn(grid, -9.99, -9.99)).toBe(true);
    const overlap = finish(overlapJob(fns, entries, spec))!;
    expect(overlap.found).toBe(true);
    const { x } = overlap.witness!;
    expect(2 * x < 10 && x > 4.7).toBe(true);
  });
});
