import { describe, expect, it } from 'vitest';
import type { Viewport } from '../plot/viewport';
import { CORNER, cornerBox, freeCorner } from './corner';

const SIZE = { width: 412, height: 300 };
const HOME: Viewport = { xMin: -10, xMax: 10, yMin: -7.5, yMax: 7.5 };
const at = (view: Viewport, x: number, y: number) =>
  ({ x: (x - view.xMin) / (view.xMax - view.xMin) * SIZE.width, y: (view.yMax - y) / (view.yMax - view.yMin) * SIZE.height });
const free = (view: Viewport, dots: { x: number; y: number }[] = [], notes = false) => freeCorner(view, SIZE, { dots, type: 12, notes });

describe('the corner of the Home button (#720)', () => {
  it('is the top right while nothing is there', () => {
    expect(free(HOME)).toBe('top-right');
    expect(free(HOME, [at(HOME, 0, 0), at(HOME, -9, 7), at(HOME, 9, -7)])).toBe('top-right');
  });

  it('leaves the corner where a dot is, however near the edge of the button the dot is', () => {
    expect(free(HOME, [at(HOME, 9, 7)])).toBe('top-left');
    expect(free(HOME, [{ x: SIZE.width - CORNER + 1, y: CORNER - 1 }])).toBe('top-left');
    expect(free(HOME, [{ x: SIZE.width - CORNER - 1, y: CORNER - 1 }])).toBe('top-right');
    expect(free(HOME, [at(HOME, 9, 7), at(HOME, -9, 7)])).toBe('bottom-right');
    expect(free(HOME, [at(HOME, 9, 7), at(HOME, -9, 7), at(HOME, 9, -7)])).toBe('bottom-left');
  });

  it('is not at the top left over a sentence', () => {
    expect(free(HOME, [at(HOME, 9, 7)], true)).toBe('bottom-right');
  });

  it('leaves the numbers of the y axis alone when the axis is at the right edge, or has left by it', () => {
    // The y axis 20 pixels from the right edge: its numbers run down the right side, under both corners there.
    const right = { ...HOME, xMin: -19, xMax: 1 };
    expect(free(right)).toBe('top-left');
    expect(free({ ...HOME, xMin: -40, xMax: -20 })).toBe('top-left');
  });

  it('leaves the numbers of the x axis alone when the axis is near the top, or above it', () => {
    const top = { ...HOME, yMin: -14, yMax: 1 };
    expect(free(top)).toBe('bottom-right');
    expect(free({ ...HOME, yMin: -40, yMax: -25 })).toBe('bottom-right');
    // Both: the x axis at the top and the y axis at the right.
    expect(free({ xMin: -19, xMax: 1, yMin: -14, yMax: 1 })).toBe('bottom-left');
  });

  it('with no corner free of numbers takes one that is free of dots; with none, the top right', () => {
    const crowded = { xMin: -19, xMax: 1, yMin: -14, yMax: 1 };
    expect(free(crowded, [at(crowded, -18.5, -13.5)])).toBe('top-right');
    const everywhere = [[9, 7], [-9, 7], [9, -7], [-9, -7]].map(([x, y]) => at(HOME, x!, y!));
    expect(free(HOME, everywhere)).toBe('top-right');
  });

  it('gives the box of the button, 36 pixels and 8 from the edges', () => {
    expect(cornerBox('top-right', SIZE)).toEqual({ left: 368, top: 8, width: 36, height: 36 });
    expect(cornerBox('bottom-left', SIZE)).toEqual({ left: 8, top: 256, width: 36, height: 36 });
    expect(cornerBox('top-left', SIZE, 8)).toEqual({ left: 0, top: 0, width: 52, height: 52 });
  });
});
