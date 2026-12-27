import { describe, expect, it } from 'vitest';
import { layoutOf, MEASURES, padHeight, splitAt, type Look } from './layout';

const at = (width: number, height: number, look: Look = 'exam', keypad = look === 'phone', split: number | null = null) =>
  layoutOf({ width, height, graph: true, keypad, look, split });

describe('where the calculator puts its parts (#717)', () => {
  it('gives the rows everything while nothing is drawn', () => {
    const layout = layoutOf({ width: 400, height: 600, graph: false, keypad: false, look: 'exam', split: null });
    expect(layout).toMatchObject({ arrangement: 'rows', pad: 'none', graph: null, rows: { width: 400, height: 600 } });
  });

  it('stacks the graph over the rows in a narrow box and puts them side by side in a wide one', () => {
    expect(at(400, 620).arrangement).toBe('stacked');
    expect(at(360, 320).arrangement).toBe('stacked');
    expect(at(640, 480).arrangement).toBe('side');
    expect(at(960, 540)).toMatchObject({ arrangement: 'side', graph: { width: 576, height: 540 }, rows: { width: 384, height: 540 } });
  });

  it('keeps a row and the curve in sight together at every size from 360 by 320 up, in both looks', () => {
    for (const look of ['exam', 'phone'] as const) {
      for (let width = 320; width <= 1440; width += 20) {
        for (let height = 320; height <= 900; height += 20) {
          const layout = at(width, height, look);
          const { bar, row } = MEASURES[look];
          expect(layout.graph, `${look} ${width}x${height}`).not.toBeNull();
          expect(Math.min(layout.graph!.width, layout.graph!.height), `${look} ${width}x${height} graph`).toBeGreaterThanOrEqual(96);
          expect(layout.rows.height, `${look} ${width}x${height} rows`).toBeGreaterThanOrEqual(bar + row - 10);
          expect(layout.rows.width, `${look} ${width}x${height} rows`).toBeGreaterThanOrEqual(150);
          const used = layout.arrangement === 'side' ? layout.rows.width + layout.graph!.width : layout.rows.height + layout.graph!.height;
          expect(used).toBe(layout.arrangement === 'side' ? width - (layout.pad === 'beside' ? layout.padWidth : 0) : height - (layout.pad === 'below' ? layout.padHeight : 0));
        }
      }
    }
  });

  it('puts the keypad under the rest, and at the right of a box that is wide and short', () => {
    expect(at(412, 870, 'phone')).toMatchObject({ pad: 'below', padHeight: padHeight('phone'), padWidth: 412 });
    expect(at(800, 360, 'phone').pad).toBe('beside');
    expect(at(800, 360, 'phone').padWidth).toBe(336);
    expect(padHeight('phone')).toBe(200);
  });

  it('follows the share a person chose, within what leaves both in sight', () => {
    expect(at(400, 620, 'exam', false, 0.25).graph!.height).toBe(155);
    expect(at(400, 620, 'exam', false, 0.99).rows.height).toBe(MEASURES.exam.bar + MEASURES.exam.row);
    expect(at(960, 540, 'exam', false, 0.05).graph!.width).toBe(96);
    expect(splitAt(at(400, 620), 200)).toBe(0.323);
    expect(splitAt(at(960, 540), 300)).toBe(0.688);
  });
});
