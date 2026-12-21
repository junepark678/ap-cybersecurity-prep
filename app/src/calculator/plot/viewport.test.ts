import { describe, expect, it } from 'vitest';
import { formatNumber, niceStep, snapToStep } from './numbers';
import { ticksFor, tickLabel } from './ticks';
import {
  axisProblem, BOUND_LIMIT, DEFAULT_VIEWPORT, panByFraction, panByPixels, pxToX, pxToY, viewportProblem, xToPx, yToPx, zoomAt, type Viewport
} from './viewport';

const RECT = { width: 800, height: 500 };

describe('coordinate transforms', () => {
  it('maps the corners and centre of the default view to known pixels', () => {
    // By hand: x -10..10 over 800 px is 40 px per unit; y -10..10 over 500 px is 25 px per unit, top is y = 10.
    expect(xToPx(DEFAULT_VIEWPORT, RECT, -10)).toBe(0);
    expect(xToPx(DEFAULT_VIEWPORT, RECT, 0)).toBe(400);
    expect(xToPx(DEFAULT_VIEWPORT, RECT, 10)).toBe(800);
    expect(xToPx(DEFAULT_VIEWPORT, RECT, 2.5)).toBe(500);
    expect(yToPx(DEFAULT_VIEWPORT, RECT, 10)).toBe(0);
    expect(yToPx(DEFAULT_VIEWPORT, RECT, 0)).toBe(250);
    expect(yToPx(DEFAULT_VIEWPORT, RECT, -10)).toBe(500);
    expect(yToPx(DEFAULT_VIEWPORT, RECT, 4)).toBe(150);
  });

  it('matches an independent two-point linear map on an off-centre, unequal view', () => {
    const view: Viewport = { xMin: 3, xMax: 7, yMin: -2, yMax: 18 };
    const line = (x0: number, p0: number, x1: number, p1: number) => (x: number) => p0 + (x - x0) * (p1 - p0) / (x1 - x0);
    const px = line(3, 0, 7, 800);
    const py = line(18, 0, -2, 500); // y = 18 is the top row, y = -2 the bottom
    for (const x of [3, 3.1, 4.4, 5, 6.999, 7]) expect(xToPx(view, RECT, x)).toBeCloseTo(px(x), 9);
    for (const y of [-2, -1.5, 0, 7.25, 17.9, 18]) expect(yToPx(view, RECT, y)).toBeCloseTo(py(y), 9);
  });

  it('inverts exactly enough to round-trip any pixel', () => {
    const view: Viewport = { xMin: -3.7, xMax: 12.1, yMin: 0.25, yMax: 0.75 };
    for (const px of [0, 1, 199.5, 400, 799, 800]) expect(xToPx(view, RECT, pxToX(view, RECT, px))).toBeCloseTo(px, 9);
    for (const py of [0, 33, 250, 499, 500]) expect(yToPx(view, RECT, pxToY(view, RECT, py))).toBeCloseTo(py, 9);
  });
});

describe('pan', () => {
  it('moves the view opposite to a drag, by the dragged pixels in units', () => {
    // Dragging 80 px right is 2 units; dragging 50 px down is 2 units; the content follows the pointer.
    const view = panByPixels(DEFAULT_VIEWPORT, RECT, 80, 50);
    expect(view).toEqual({ xMin: -12, xMax: 8, yMin: -8, yMax: 12 });
  });

  it('moves by a share of the span and keeps the span', () => {
    const view = panByFraction(DEFAULT_VIEWPORT, 0.1, -0.25);
    expect(view).toEqual({ xMin: -8, xMax: 12, yMin: -15, yMax: 5 });
  });

  it('stops at the bound limit instead of squeezing the span', () => {
    const near: Viewport = { xMin: BOUND_LIMIT - 20, xMax: BOUND_LIMIT - 10, yMin: -1, yMax: 1 };
    const view = panByFraction(near, 5, 0);
    expect(view.xMax).toBe(BOUND_LIMIT);
    expect(view.xMax - view.xMin).toBe(10);
  });
});

describe('zoom', () => {
  it('scales both spans about the centre', () => {
    const { viewport, limited } = zoomAt(DEFAULT_VIEWPORT, 2);
    expect(viewport).toEqual({ xMin: -5, xMax: 5, yMin: -5, yMax: 5 });
    expect(limited).toBe(false);
  });

  it('keeps the point under the anchor where it was', () => {
    const view: Viewport = { xMin: 0, xMax: 8, yMin: 0, yMax: 4 };
    // Anchor a quarter across and a quarter down: x = 2, y = 3.
    const { viewport } = zoomAt(view, 4, 0.25, 0.25);
    expect(viewport.xMin + 0.25 * (viewport.xMax - viewport.xMin)).toBeCloseTo(2, 10);
    expect(viewport.yMax - 0.25 * (viewport.yMax - viewport.yMin)).toBeCloseTo(3, 10);
    expect(viewport.xMax - viewport.xMin).toBeCloseTo(2, 10);
    expect(viewport.yMax - viewport.yMin).toBeCloseTo(1, 10);
  });

  it('zooms in and back out to the same numbers (saved state does not drift)', () => {
    const there = zoomAt(DEFAULT_VIEWPORT, 1.5).viewport;
    const back = zoomAt(there, 1 / 1.5).viewport;
    expect(back).toEqual(DEFAULT_VIEWPORT);
  });

  it('stops at the narrowest span and reports it', () => {
    let view = DEFAULT_VIEWPORT;
    let limited = false;
    for (let step = 0; step < 100 && !limited; step += 1) ({ viewport: view, limited } = zoomAt(view, 10));
    expect(limited).toBe(true);
    expect(viewportProblem(view)).toBeNull();
    expect(view.xMax - view.xMin).toBeGreaterThanOrEqual(1e-9);
  });

  it('stops at the widest span', () => {
    let view = DEFAULT_VIEWPORT;
    let limited = false;
    for (let step = 0; step < 100 && !limited; step += 1) ({ viewport: view, limited } = zoomAt(view, 0.1));
    expect(limited).toBe(true);
    expect(Math.abs(view.xMin)).toBeLessThanOrEqual(BOUND_LIMIT);
    expect(Math.abs(view.xMax)).toBeLessThanOrEqual(BOUND_LIMIT);
  });
});

describe('manual bounds', () => {
  it('accepts an ordinary axis', () => expect(axisProblem(-5, 5)).toBeNull());
  it.each([
    [Number.NaN, 1, 'notFinite'], [0, Infinity, 'notFinite'], [2, 2, 'order'], [3, -3, 'order'],
    [-2e9, 5, 'tooLarge'], [0, 1e10, 'tooLarge'], [1, 1 + 1e-12, 'tooNarrow'], [1e9 - 0.5, 1e9, 'tooNarrow']
  ] as const)('refuses %s to %s as %s', (low, high, problem) => expect(axisProblem(low, high)).toBe(problem));

  it('says which axis is wrong', () => {
    expect(viewportProblem({ xMin: 0, xMax: 1, yMin: 5, yMax: 5 })).toEqual({ axis: 'y', problem: 'order' });
  });
});

describe('number text', () => {
  it('prints six significant digits without locale or trailing zeros', () => {
    expect(formatNumber(2.5)).toBe('2.5');
    expect(formatNumber(1 / 3)).toBe('0.333333');
    expect(formatNumber(-0)).toBe('0');
    expect(formatNumber(123456789)).toBe('123457000'); // six significant digits
    expect(formatNumber(1234)).toBe('1234');
    expect(formatNumber(1.5e-7)).toBe('1.5e-7');
    expect(formatNumber(2e21)).toBe('2e21');
    expect(formatNumber(0.1 + 0.2)).toBe('0.3');
  });

  it('picks 1-2-5 steps', () => {
    expect(niceStep(0.07)).toBe(0.1);
    expect(niceStep(1.3)).toBe(2);
    expect(niceStep(2)).toBe(2);
    expect(niceStep(2.1)).toBe(5);
    expect(niceStep(0.21, 'down')).toBe(0.2);
    expect(niceStep(7, 'down')).toBe(5);
    expect(snapToStep(0.30000000000000004, 0.1)).toBe(0.3);
  });

  it('puts ticks on multiples of the step, inside the view, with clean labels', () => {
    const { step, values } = ticksFor(-10, 10, 8);
    expect(step).toBe(5); // 20 / 8 = 2.5 rounds up to the next 1-2-5 step
    expect(values).toEqual([-10, -5, 0, 5, 10]);
    expect(values.every(value => value % step === 0 && value >= -10 && value <= 10)).toBe(true);
    expect(tickLabel(0.30000000000000004, 0.1)).toBe('0.3');
    expect(tickLabel(2e7, 5e6)).toBe('2e7');
    expect(tickLabel(0.0005, 0.0001)).toBe('5e-4');
  });
});
