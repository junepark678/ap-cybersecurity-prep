import { describe, expect, it } from 'vitest';
import { pxToX, pxToY, type Viewport } from '../plot/viewport';
import { homeView, mixView, movedView, nearView, resizedView, stretchedView, viewAround, widerView } from './view';

const SIZE = { width: 800, height: 400 };
const HOME: Viewport = { xMin: -10, xMax: 10, yMin: -5, yMax: 5 };

describe('the home view', () => {
  it('has equal scales and the origin in the middle', () => {
    expect(homeView(SIZE)).toEqual(HOME);
    const tall = homeView({ width: 300, height: 600 });
    expect(tall).toEqual({ xMin: -10, xMax: 10, yMin: -20, yMax: 20 });
    expect((tall.xMax - tall.xMin) / 300).toBeCloseTo((tall.yMax - tall.yMin) / 600, 12);
  });
});

describe('a drag and a pinch', () => {
  it('a drag keeps the point under the finger', () => {
    // 40 px a unit: 80 px right and 40 px down is 2 units left and 1 unit up for the view.
    const next = movedView(HOME, SIZE, 100, 100, 180, 140);
    expect(next.xMin).toBeCloseTo(-12, 9);
    expect(next.xMax).toBeCloseTo(8, 9);
    expect(next.yMin).toBeCloseTo(-4, 9);
    expect(next.yMax).toBeCloseTo(6, 9);
    expect(pxToX(next, SIZE, 180)).toBeCloseTo(pxToX(HOME, SIZE, 100), 9);
    expect(pxToY(next, SIZE, 140)).toBeCloseTo(pxToY(HOME, SIZE, 100), 9);
  });

  it('a pinch keeps the point between the fingers and scales about it', () => {
    const next = movedView(HOME, SIZE, 600, 100, 620, 90, 2);
    expect(next.xMax - next.xMin).toBeCloseTo(10, 9);
    expect(next.yMax - next.yMin).toBeCloseTo(5, 9);
    expect(pxToX(next, SIZE, 620)).toBeCloseTo(pxToX(HOME, SIZE, 600), 9);
    expect(pxToY(next, SIZE, 90)).toBeCloseTo(pxToY(HOME, SIZE, 100), 9);
  });

  it('follows a finger that has left the picture', () => {
    const next = movedView(HOME, SIZE, 100, 100, -300, 900);
    expect(pxToX(next, SIZE, -300)).toBeCloseTo(pxToX(HOME, SIZE, 100), 9);
    expect(pxToY(next, SIZE, 900)).toBeCloseTo(pxToY(HOME, SIZE, 100), 9);
  });

  it('stretches one axis about a point and leaves the other', () => {
    const wide = stretchedView(HOME, SIZE, 'x', 2, 200, 100);
    expect(wide.yMin).toBe(HOME.yMin);
    expect(wide.yMax).toBe(HOME.yMax);
    expect(wide.xMax - wide.xMin).toBeCloseTo(10, 9);
    expect(pxToX(wide, SIZE, 200)).toBeCloseTo(-5, 9);
    const high = stretchedView(HOME, SIZE, 'y', 0.5, 200, 100);
    expect(high.xMin).toBe(HOME.xMin);
    expect(high.yMax - high.yMin).toBeCloseTo(20, 9);
    expect(pxToY(high, SIZE, 100)).toBeCloseTo(2.5, 9);
  });
});

describe('views beside each other', () => {
  it('are near when they differ by less than a hundredth of a pixel', () => {
    expect(nearView(HOME, { ...HOME, xMin: -10.0002 }, SIZE)).toBe(true);
    expect(nearView(HOME, { ...HOME, xMin: -10.001 }, SIZE)).toBe(false);
    expect(nearView(HOME, { ...HOME, yMax: 5.001 }, SIZE)).toBe(false);
  });

  it('a zoom about a point keeps that point all the way', () => {
    const to = movedView(HOME, SIZE, 600, 100, 600, 100, 4);
    for (const share of [0, 0.25, 0.5, 0.9, 1]) {
      const between = mixView(HOME, to, share);
      expect(pxToX(between, SIZE, 600)).toBeCloseTo(5, 9);
      expect(pxToY(between, SIZE, 100)).toBeCloseTo(2.5, 9);
    }
    expect(mixView(HOME, to, 0)).toEqual(HOME);
  });

  it('keep the middle and the scales when the size changes', () => {
    const view: Viewport = { xMin: 2, xMax: 6, yMin: -1, yMax: 1 };
    const next = resizedView(view, SIZE, { width: 400, height: 600 });
    expect(next).toEqual({ xMin: 3, xMax: 5, yMin: -1.5, yMax: 1.5 });
    expect(resizedView(view, SIZE, SIZE)).toEqual(view);
  });

  it('are wider by a share on every side', () => {
    expect(widerView(HOME, 0.3)).toEqual({ xMin: -16, xMax: 16, yMin: -8, yMax: 8 });
    // Past the limits of the engine the view stays as it is.
    const huge: Viewport = { xMin: -9e8, xMax: 9e8, yMin: -9e8, yMax: 9e8 };
    expect(widerView(huge, 0.3)).toBe(huge);
  });

  it('show all of the points of a table with room around them', () => {
    const view = viewAround([{ x: 0, y: 10 }, { x: 10, y: 60 }, { x: 4, y: Number.NaN }])!;
    expect(view).toEqual({ xMin: -1.2, xMax: 11.2, yMin: 4, yMax: 66 });
    expect(viewAround([])).toBeNull();
    const one = viewAround([{ x: 3, y: 0 }])!;
    expect(one.xMin).toBeLessThan(3);
    expect(one.xMax).toBeGreaterThan(3);
    expect(one.yMin).toBeLessThan(0);
    expect(one.yMax).toBeGreaterThan(0);
  });
});
