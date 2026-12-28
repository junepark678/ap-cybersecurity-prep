import { describe, expect, it } from 'vitest';
import { placeLabels } from './paint';

type Box = { left: number; top: number; width: number; height: number };
type Dot = { x: number; y: number };
const meets = (a: Box, b: Box): boolean => a.left < b.left + b.width && b.left < a.left + a.width && a.top < b.top + b.height && b.top < a.top + a.height;
const inside = (box: Box, width: number, height: number): boolean => box.left >= 0 && box.top >= 0 && box.left + box.width <= width && box.top + box.height <= height;
const away = (box: Box, dot: Dot): number => Math.hypot(Math.max(box.left - dot.x, 0, dot.x - box.left - box.width), Math.max(box.top - dot.y, 0, dot.y - box.top - box.height));
/** The dot that is nearest a label's box. */
const nearest = (box: Box, dots: readonly Dot[]): number => dots.map((dot, index) => [away(box, dot), index] as const).sort((a, b) => a[0] - b[0])[0]![1];

describe('where the labels of points go', () => {
  it('beside the point, above and to the right when that is free', () => {
    const [box] = placeLabels([{ x: 200, y: 150, width: 80, height: 24 }], 400, 300);
    expect(box).toEqual({ left: 210, top: 116, width: 80, height: 24 });
  });

  it('only where its own dot is the nearest one: the five points of x^3 - 3x + 1 at the home view (#720)', () => {
    // Three roots, the maximum (-1, 3) and the minimum (1, -1), 36 pixels a unit, in a picture of 720 by 420.
    const dots: Dot[] = [[-1.8794, 0], [-1, 3], [0.3473, 0], [1, -1], [1.5321, 0]].map(([x, y]) => ({ x: 360 + 36 * x!, y: 210 - 36 * y! }));
    for (const order of [[0, 1, 2, 3, 4], [4, 3, 2, 1, 0], [2, 4, 0, 3, 1]]) {
      const items = order.map(index => ({ ...dots[index]!, width: [106, 62, 98, 62, 98][index]!, height: 24 }));
      const boxes = placeLabels(items, 720, 420, dots);
      for (const [at, box] of boxes.entries()) {
        expect(box, `label of dot ${order[at]}`).toBeTruthy();
        expect(nearest(box!, dots), `label of dot ${order[at]}`).toBe(order[at]);
      }
      for (let a = 0; a < boxes.length; a += 1) for (let b = a + 1; b < boxes.length; b += 1) expect(meets(boxes[a]!, boxes[b]!), `${a} and ${b}`).toBe(false);
    }
  });

  it('with no such place the older label goes, and the newest takes the place that is least near a neighbour', () => {
    // Three dots five pixels apart: nothing beside the middle one is nearer to it than to a neighbour.
    const dots: Dot[] = [{ x: 195, y: 150 }, { x: 200, y: 150 }, { x: 205, y: 150 }];
    const label = (dot: Dot) => ({ ...dot, width: 80, height: 24 });
    const [left, middle, right] = placeLabels([label(dots[0]!), label(dots[1]!), label(dots[2]!)], 400, 300, dots);
    expect(nearest(left!, dots)).toBe(0);
    expect(middle).toBeNull();
    expect(nearest(right!, dots)).toBe(2);
    const [newest] = placeLabels([label(dots[1]!)], 400, 300, dots);
    expect(newest).toBeTruthy();
    expect(meets(newest!, { left: 197, top: 147, width: 6, height: 6 })).toBe(false);
  });

  it('never on each other when many are open in one place: the newest stays, and the others only where they can be told apart', () => {
    const items = Array.from({ length: 12 }, (_, at) => ({ x: 200 + (at % 3) * 5, y: 150 + (at % 4) * 4, width: 110, height: 24 }));
    const boxes = placeLabels(items, 400, 300, items);
    expect(boxes[0]).toBeTruthy();
    const shown = boxes.flatMap((box, index) => (box ? [{ box, index }] : []));
    expect(shown.length).toBeLessThan(12);
    for (const [a, one] of shown.entries()) {
      expect(inside(one.box, 400, 300)).toBe(true);
      if (one.index > 0) expect(away(one.box, items[one.index]!)).toBeLessThan(Math.min(...items.filter(dot => dot.x !== items[one.index]!.x || dot.y !== items[one.index]!.y).map(dot => away(one.box, dot))));
      for (const other of shown.slice(a + 1)) expect(meets(one.box, other.box), `${one.index} and ${other.index}`).toBe(false);
    }
  });

  it('never out of the picture, in any corner', () => {
    for (const [x, y] of [[2, 2], [398, 2], [2, 298], [398, 298], [200, 1], [399, 150]] as const) {
      const [box] = placeLabels([{ x, y, width: 120, height: 24 }], 400, 300) as Box[];
      expect(inside(box!, 400, 300), `${x}, ${y}`).toBe(true);
      // And not on its own dot.
      expect(meets(box!, { left: x - 3, top: y - 3, width: 6, height: 6 }), `${x}, ${y}`).toBe(false);
    }
  });

  it('not where another dot is nearer, when there is a choice', () => {
    const item = { x: 200, y: 150, width: 80, height: 24 };
    const [box] = placeLabels([item], 400, 300, [{ x: 200, y: 150 }, { x: 240, y: 128 }]) as Box[];
    // Above and to the right the other dot is under the label: to the right and below, then.
    expect(box).toEqual({ left: 210, top: 160, width: 80, height: 24 });
  });

  it('well above a finger', () => {
    const [box] = placeLabels([{ x: 200, y: 150, width: 80, height: 24, lift: true }], 400, 300) as Box[];
    expect(box).toEqual({ left: 160, top: 82, width: 80, height: 24 });
    // At the top edge there is no room above: beside the finger then.
    const [top] = placeLabels([{ x: 200, y: 20, width: 80, height: 24, lift: true }], 400, 300) as Box[];
    expect(top!.left).toBe(244);
  });

  it('never under the Home button (#720)', () => {
    // A point left of and below the button, top right: its label would go above and to the right, which is under the button.
    const keep = { left: 356, top: 8, width: 36, height: 36 };
    const item = { x: 330, y: 60, width: 80, height: 24 };
    expect(meets(placeLabels([item], 400, 300)[0]!, keep)).toBe(true);
    const [box] = placeLabels([item], 400, 300, [], keep);
    expect(box).toBeTruthy();
    expect(meets(box!, keep)).toBe(false);
    expect(inside(box!, 400, 300)).toBe(true);
  });

  it('gives nothing for a point that is out of sight, and does not count it as gone', () => {
    expect(placeLabels([{ x: -5, y: 10, width: 60, height: 24 }, { x: 10, y: 400, width: 60, height: 24 }], 400, 300)).toEqual([undefined, undefined]);
  });
});
