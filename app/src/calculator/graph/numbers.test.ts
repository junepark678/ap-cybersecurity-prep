import { describe, expect, it } from 'vitest';
import type { Viewport } from '../plot/viewport';
import { cornerBox } from './corner';
import { axesOf, placeNumbers, type NumberFrame, type WrittenNumber } from './numbers';

/** Type of 12 pixels, each sign about 6.6 wide: near enough to the graph's own. */
const frameOf = (view: Viewport, width: number, height: number): NumberFrame => ({ view, width, height, type: 12, measure: text => text.length * 6.6 });
/** The view a graph of this size opens with: -10 to 10 across, the same scale up. */
const home = (width: number, height: number): Viewport => ({ xMin: -10, xMax: 10, yMin: -10 * height / width, yMax: 10 * height / width });
const written = (view: Viewport, width: number, height: number, lines: readonly (readonly number[])[] = [], keep = cornerBox('top-right', { width, height })): WrittenNumber[] => {
  const frame = frameOf(view, width, height);
  const { xAxis, yAxis } = axesOf(frame);
  return placeNumbers(frame, xAxis, yAxis, lines, keep);
};
const on = (numbers: readonly WrittenNumber[], axis: 'x' | 'y'): string[] => numbers.filter(number => number.axis === axis).map(number => number.text);
/** y = f(x) across the view, as a curve is drawn. */
const curve = (f: (x: number) => number, view: Viewport): number[] => Array.from({ length: 801 }, (_, k) => view.xMin + (view.xMax - view.xMin) * k / 800).flatMap(x => [x, f(x)]);

describe('the numbers of the axes (#720, T2)', () => {
  it('a graph 200 by 182 from -10 to 10 has two numbers on each axis, where a step of 10 left none', () => {
    const numbers = written(home(200, 182), 200, 182);
    expect(on(numbers, 'x')).toEqual(['−5', '5']);
    expect(on(numbers, 'y')).toEqual(['−5', '5']);
    expect(numbers.filter(number => number.axis === 'origin').map(number => number.text)).toEqual(['0']);
  });

  it('at every size from 200 by 180 to 1100 by 700, each axis in view has two numbers or more beside zero', () => {
    for (const width of [200, 230, 260, 300, 343, 360, 400, 412, 480, 560, 720, 900, 1100]) {
      for (const height of [180, 200, 240, 300, 350, 420, 560, 700]) {
        for (const zoom of [1, 0.37, 2.6, 14, 0.004, 730]) {
          const view = home(width, height);
          const scaled = { xMin: view.xMin * zoom, xMax: view.xMax * zoom, yMin: view.yMin * zoom, yMax: view.yMax * zoom };
          const numbers = written(scaled, width, height);
          expect(on(numbers, 'x').length, `x at ${width}x${height} times ${zoom}: ${on(numbers, 'x').join(' ')}`).toBeGreaterThanOrEqual(2);
          expect(on(numbers, 'y').length, `y at ${width}x${height} times ${zoom}: ${on(numbers, 'y').join(' ')}`).toBeGreaterThanOrEqual(2);
        }
      }
    }
  });

  it('a view that is off to one side has them too, at the edge the axis left by', () => {
    for (const [width, height] of [[200, 180], [343, 350], [720, 420]] as const) {
      const numbers = written({ xMin: 37.2, xMax: 61.9, yMin: -1840, yMax: -1210 }, width, height);
      expect(on(numbers, 'x').length, `x at ${width}x${height}`).toBeGreaterThanOrEqual(2);
      expect(on(numbers, 'y').length, `y at ${width}x${height}`).toBeGreaterThanOrEqual(2);
    }
  });

  it('the view the graph opens with at its usual size keeps the lines it had', () => {
    const numbers = written(home(720, 420), 720, 420);
    expect(on(numbers, 'x')).toEqual(['−5', '5']);
    expect(on(numbers, 'y')).toEqual(['−5', '5']);
  });

  it('a fitted parabola has more on its y axis than -20 and 0', () => {
    // x^2 - 5x - 14 and -2x + 4 fitted into 343 by 280: y from about -25 to 14.
    const view = { xMin: -4.2, xMax: 8.4, yMin: -25.1, yMax: 14.2 };
    const numbers = written(view, 343, 280, [curve(x => x * x - 5 * x - 14, view), curve(x => -2 * x + 4, view)]);
    expect(on(numbers, 'y').length).toBeGreaterThanOrEqual(3);
    expect(on(numbers, 'y')).toContain('−20');
    expect(on(numbers, 'x').length).toBeGreaterThanOrEqual(3);
  });

  it('a number that a curve passes on its own side of the axis goes to the other side before it is left out', () => {
    const view = home(720, 420), frame = frameOf(view, 720, 420);
    const { xAxis, yAxis } = axesOf(frame);
    const plain = placeNumbers(frame, xAxis, yAxis, []);
    const five = plain.find(number => number.axis === 'y' && number.value === 5)!;
    // Left of the y axis.
    expect(five.left + frame.measure('5')).toBeLessThan(360);
    // A curve that runs down the left side of the y axis, close to it, through all the places there.
    const beside = [-0.3, 5.83, -0.3, -5.83];
    const moved = placeNumbers(frame, xAxis, yAxis, [beside]);
    expect(on(moved, 'y')).toEqual(['−5', '5']);
    for (const number of moved.filter(one => one.axis === 'y')) expect(number.left, number.text).toBeGreaterThan(360);
    // And one along the underside of the x axis: its numbers stand over it.
    const under = placeNumbers(frame, xAxis, yAxis, [[-10, -0.35, 10, -0.35]]);
    expect(on(under, 'x')).toEqual(['−5', '5']);
    for (const number of under.filter(one => one.axis === 'x')) expect(number.top + frame.type, number.text).toBeLessThan(210);
    // With both sides taken it is left out, and never written on a line.
    expect(on(placeNumbers(frame, xAxis, yAxis, [beside, [0.3, 5.83, 0.3, -5.83]]), 'y')).toEqual([]);
  });

  it('no two numbers stand on each other, and none under Home', () => {
    for (const [width, height] of [[200, 180], [343, 280], [720, 420]] as const) {
      const view = home(width, height), keep = cornerBox('top-right', { width, height });
      const numbers = written(view, width, height, [curve(x => x * x - 3, view), curve(x => 2 * x + 5, view), curve(x => -x / 3, view)], keep);
      const boxes = numbers.map(number => ({ left: number.left, top: number.top, right: number.left + number.text.length * 6.6, bottom: number.top + 12 }));
      for (const [i, a] of boxes.entries()) {
        expect(a.left < keep.left + keep.width && a.right > keep.left && a.top < keep.top + keep.height && a.bottom > keep.top, `${numbers[i]!.text} under Home`).toBe(false);
        for (const b of boxes.slice(i + 1)) expect(a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom).toBe(false);
      }
    }
  });
});
