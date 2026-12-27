import { describe, expect, it } from 'vitest';
import { placeLabels } from './paint';

type Box = { left: number; top: number; width: number; height: number };
const meets = (a: Box, b: Box): boolean => a.left < b.left + b.width && b.left < a.left + a.width && a.top < b.top + b.height && b.top < a.top + a.height;
const inside = (box: Box, width: number, height: number): boolean => box.left >= 0 && box.top >= 0 && box.left + box.width <= width && box.top + box.height <= height;

describe('where the labels of points go', () => {
  it('beside the point, above and to the right when that is free', () => {
    const [box] = placeLabels([{ x: 200, y: 150, width: 80, height: 24 }], 400, 300);
    expect(box).toEqual({ left: 210, top: 116, width: 80, height: 24 });
  });

  it('never on each other, for points close together', () => {
    const items = [0, 1, 2, 3].map(at => ({ x: 180 + at * 14, y: 150 + (at % 2) * 6, width: 90, height: 24 }));
    const boxes = placeLabels(items, 400, 300) as Box[];
    for (let a = 0; a < boxes.length; a += 1) for (let b = a + 1; b < boxes.length; b += 1) expect(meets(boxes[a]!, boxes[b]!), `${a} and ${b}`).toBe(false);
  });

  it('never on each other when many are open in one place, and left out when the picture is full', () => {
    const items = Array.from({ length: 12 }, (_, at) => ({ x: 200 + (at % 3) * 5, y: 150 + (at % 4) * 4, width: 110, height: 24 }));
    const boxes = placeLabels(items, 400, 300);
    const shown = boxes.filter((box): box is Box => box !== null);
    expect(shown.length).toBeGreaterThanOrEqual(10);
    for (let a = 0; a < shown.length; a += 1) {
      expect(inside(shown[a]!, 400, 300)).toBe(true);
      for (let b = a + 1; b < shown.length; b += 1) expect(meets(shown[a]!, shown[b]!), `${a} and ${b}`).toBe(false);
    }
    // 30 labels of 190 by 40 do not fit in 400 by 300: some are left out, none overlap.
    const many = placeLabels(Array.from({ length: 30 }, (_, at) => ({ x: 20 + at * 12, y: 150, width: 190, height: 40 })), 400, 300);
    const there = many.filter((box): box is Box => box !== null);
    expect(there.length).toBeLessThan(30);
    expect(there.length).toBeGreaterThanOrEqual(3);
    for (let a = 0; a < there.length; a += 1) for (let b = a + 1; b < there.length; b += 1) expect(meets(there[a]!, there[b]!)).toBe(false);
  });

  it('never out of the picture, in any corner', () => {
    for (const [x, y] of [[2, 2], [398, 2], [2, 298], [398, 298], [200, 1], [399, 150]] as const) {
      const [box] = placeLabels([{ x, y, width: 120, height: 24 }], 400, 300) as Box[];
      expect(inside(box!, 400, 300), `${x}, ${y}`).toBe(true);
      // And not on its own dot.
      expect(meets(box!, { left: x - 3, top: y - 3, width: 6, height: 6 }), `${x}, ${y}`).toBe(false);
    }
  });

  it('off the other dots where there is a choice', () => {
    const item = { x: 200, y: 150, width: 80, height: 24 };
    const [box] = placeLabels([item], 400, 300, [{ x: 200, y: 150 }, { x: 240, y: 128 }]) as Box[];
    expect(meets(box!, { left: 234, top: 122, width: 12, height: 12 })).toBe(false);
    // To the right and below, then.
    expect(box).toEqual({ left: 210, top: 160, width: 80, height: 24 });
  });

  it('well above a finger', () => {
    const [box] = placeLabels([{ x: 200, y: 150, width: 80, height: 24, lift: true }], 400, 300) as Box[];
    expect(box).toEqual({ left: 160, top: 82, width: 80, height: 24 });
    // At the top edge there is no room above: beside the finger then.
    const [top] = placeLabels([{ x: 200, y: 20, width: 80, height: 24, lift: true }], 400, 300) as Box[];
    expect(top!.left).toBe(244);
  });

  it('gives nothing for a point that is out of sight', () => {
    expect(placeLabels([{ x: -5, y: 10, width: 60, height: 24 }, { x: 10, y: 400, width: 60, height: 24 }], 400, 300)).toEqual([null, null]);
  });
});
