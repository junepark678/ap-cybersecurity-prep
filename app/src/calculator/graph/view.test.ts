import { describe, expect, it } from 'vitest';
import { pxToX, pxToY, type Viewport } from '../plot/viewport';
import { CORNER } from './corner';
import { homeView, mixView, movedView, nearView, resizedView, slidWithin, stretchedView, viewAround, widerView } from './view';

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

describe('a pan inside what was sampled around the view (#720)', () => {
  it('is a view of the same scales that has not gone far', () => {
    const dragged = (dx: number, dy: number): Viewport => movedView(HOME, SIZE, 400, 200, 400 + dx, 200 + dy);
    expect(slidWithin(HOME, HOME, 0.15)).toBe(true);
    // 800 pixels wide: 0.15 of the view is 120 pixels, and 60 of its 400 in height.
    expect(slidWithin(dragged(110, -50), HOME, 0.15)).toBe(true);
    expect(slidWithin(dragged(-130, 0), HOME, 0.15)).toBe(false);
    expect(slidWithin(dragged(0, 70), HOME, 0.15)).toBe(false);
  });

  it('is not a pinch or a stretch, however small', () => {
    expect(slidWithin(movedView(HOME, SIZE, 400, 200, 400, 200, 1.01), HOME, 0.15)).toBe(false);
    expect(slidWithin(stretchedView(HOME, SIZE, 'x', 1.01, 400, 200), HOME, 0.15)).toBe(false);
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

describe('a view around points, in a picture of a size (#720)', () => {
  const at = (view: Viewport, size: { width: number; height: number }, point: { x: number; y: number }) =>
    ({ x: (point.x - view.xMin) / (view.xMax - view.xMin) * size.width, y: (view.yMax - point.y) / (view.yMax - view.yMin) * size.height });
  const underHome = (view: Viewport, size: { width: number; height: number }, point: { x: number; y: number }): boolean => {
    const place = at(view, size, point);
    return place.x > size.width - CORNER && place.y < CORNER;
  };

  it('leaves no point under the Home button, in a wide picture, a narrow one and a low one', () => {
    const points = [{ x: -2, y: 0 }, { x: 0, y: 2 }, { x: 2, y: 4 }];
    for (const size of [{ width: 800, height: 400 }, { width: 400, height: 157 }, { width: 343, height: 350 }, { width: 412, height: 300 }]) {
      // As it was: the point at the top right is under the button in the smaller pictures.
      if (size.width <= 412) expect(underHome(viewAround(points)!, size, points[2]!), `${size.width} before`).toBe(true);
      const view = viewAround(points, { size, equal: false })!;
      for (const point of points) {
        const place = at(view, size, point);
        expect(underHome(view, size, point), `${size.width}`).toBe(false);
        expect(place.x > 8 && place.x < size.width - 8 && place.y > 8 && place.y < size.height - 8).toBe(true);
      }
    }
  });

  it('is the view of the points alone where none of them is in that corner', () => {
    const points = [{ x: 0, y: 10 }, { x: 10, y: 0 }];
    expect(viewAround(points, { size: SIZE, equal: false })).toEqual(viewAround(points));
  });

  it('has equal scales when asked, with every point still in it', () => {
    const points = [{ x: -5, y: 0 }, { x: 5, y: 0 }, { x: 0, y: 5 }, { x: 0, y: -5 }];
    for (const size of [{ width: 800, height: 400 }, { width: 400, height: 157 }, { width: 343, height: 350 }, { width: 300, height: 600 }]) {
      const view = viewAround(points, { size, equal: true })!;
      expect((view.xMax - view.xMin) / size.width).toBeCloseTo((view.yMax - view.yMin) / size.height, 9);
      for (const point of points) {
        expect(point.x > view.xMin && point.x < view.xMax && point.y > view.yMin && point.y < view.yMax).toBe(true);
        expect(underHome(view, size, point)).toBe(false);
      }
    }
  });
});
