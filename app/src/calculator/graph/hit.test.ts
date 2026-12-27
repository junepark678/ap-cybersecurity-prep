import { describe, expect, it } from 'vitest';
import type { PlotEntry } from '../plot/jobs';
import { followsX, linesOf, nearestOn, nearestRow, placeAbove } from './hit';

const SIZE = { width: 400, height: 400 };
const VIEW = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };

/** A row with only what the hit test reads. */
const row = (id: string, lines: { curve?: number[][]; path?: number[][]; border?: number[][] }): PlotEntry => ({
  id,
  curve: lines.curve ? { segments: lines.curve } : null,
  path: lines.path ? { segments: lines.path } : null,
  relation: lines.border ? { boundary: lines.border } : null
}) as unknown as PlotEntry;

const LINE = row('line', { curve: [[-10, -10, 0, 0, 10, 10]] });
const FLAT = row('flat', { curve: [[-10, 2, 10, 2]] });
const BROKEN = row('broken', { curve: [[-10, 1, -2, 1], [2, 5, 10, 5]] });
const RING = row('ring', { path: [[4, 0, 0, 4, -4, 0, 0, -4, 4, 0]] });

describe('the nearest place on a row', () => {
  it('is the foot on the line, with the distance in pixels', () => {
    // 20 px a unit; the pixel (240, 200) is the point (2, 0), whose foot on y = x is (1, 1): √2 units = 28.28 px away.
    const near = nearestOn(LINE, VIEW, SIZE, 240, 200)!;
    expect(near.x).toBeCloseTo(1, 9);
    expect(near.y).toBeCloseTo(1, 9);
    expect(near.distance).toBeCloseTo(20 * Math.SQRT2, 9);
    expect(near.id).toBe('line');
  });

  it('stays on the piece when the pixel is past its end', () => {
    const near = nearestOn(BROKEN, VIEW, SIZE, 200, 180)!;
    // (0, 1): the ends (-2, 1) and (2, 5) are 40 and 89 px away.
    expect(near.x).toBe(-2);
    expect(near.y).toBe(1);
    expect(near.distance).toBeCloseTo(40, 9);
  });

  it('reads paths and the borders of relations, and nothing of a row without lines', () => {
    expect(nearestOn(RING, VIEW, SIZE, 290, 200)!.distance).toBeLessThan(11);
    expect(nearestOn(row('border', { border: [[0, 0, 0, 5]] }), VIEW, SIZE, 210, 150)!.distance).toBeCloseTo(10, 9);
    expect(nearestOn(row('none', {}), VIEW, SIZE, 0, 0)).toBeNull();
    expect(linesOf(null)).toEqual([]);
    expect(followsX(LINE)).toBe(true);
    expect(followsX(RING)).toBe(false);
  });

  it('takes a lone point as a place', () => {
    const near = nearestOn(row('dot', { curve: [[3, 4]] }), VIEW, SIZE, 260, 120)!;
    expect(near).toMatchObject({ x: 3, y: 4, distance: 0 });
  });
});

describe('the row under a finger', () => {
  it('is the nearest one within reach', () => {
    // The pixel (300, 150) is (5, 2.5): on neither line; y = 2 is 10 px away, y = x is 35 px away.
    expect(nearestRow([LINE, FLAT], VIEW, SIZE, 300, 150, 16)!.id).toBe('flat');
    expect(nearestRow([LINE, FLAT], VIEW, SIZE, 300, 150, 8)).toBeNull();
    expect(nearestRow([], VIEW, SIZE, 300, 150, 16)).toBeNull();
  });

  it('is the chosen one where two cross within reach', () => {
    // (2.5, 2.1), near where the lines meet: y = 2 is 2 px away, y = x 5.7 px.
    expect(nearestRow([LINE, FLAT], VIEW, SIZE, 250, 158, 16, 'line')!.id).toBe('line');
    expect(nearestRow([LINE, FLAT], VIEW, SIZE, 250, 158, 16, 'flat')!.id).toBe('flat');
    expect(nearestRow([LINE, FLAT], VIEW, SIZE, 250, 158, 16)!.id).toBe('flat');
  });
});

describe('the place on a curve above an x', () => {
  it('is on the line between two samples', () => {
    expect(placeAbove(LINE, 2.5)).toEqual({ x: 2.5, y: 2.5 });
    expect(placeAbove(row('bend', { curve: [[0, 0, 1, 10, 2, 0]] }), 1.25)).toEqual({ x: 1.25, y: 7.5 });
  });

  it('is the nearest end in a gap and past the ends', () => {
    expect(placeAbove(BROKEN, -1)).toEqual({ x: -2, y: 1 });
    expect(placeAbove(BROKEN, 1.5)).toEqual({ x: 2, y: 5 });
    expect(placeAbove(BROKEN, 50)).toEqual({ x: 10, y: 5 });
    expect(placeAbove(BROKEN, 4)).toEqual({ x: 4, y: 5 });
  });

  it('is none for a row that is not a function of x', () => {
    expect(placeAbove(RING, 0)).toBeNull();
  });
});
