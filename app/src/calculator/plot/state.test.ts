import { describe, expect, it } from 'vitest';
import { defaultPlotState, restorePlotState } from './state';
import { tableForView } from './table';

describe('saved graph state', () => {
  it('restores exactly what was saved, as JSON round-trips it', () => {
    const saved = { viewport: { xMin: -2.5, xMax: 7.25, yMin: -1, yMax: 30 }, tables: [{ start: 0.5, step: 0.25 }] };
    const restored = restorePlotState(JSON.parse(JSON.stringify(saved.viewport)), JSON.parse(JSON.stringify(saved.tables)));
    expect(restored).toEqual({ state: saved, reset: false });
  });

  it('replaces anything unusable with the defaults and says so, without throwing', () => {
    const fresh = defaultPlotState();
    for (const bad of [undefined, null, 5, 'x', [], { xMin: 1 }, { xMin: 5, xMax: 5, yMin: 0, yMax: 1 }, { xMin: 'a', xMax: 1, yMin: 0, yMax: 1 }, { xMin: 0, xMax: 1e12, yMin: 0, yMax: 1 }]) {
      expect(restorePlotState(bad, [{ start: 0, step: 1 }])).toEqual({ state: { viewport: fresh.viewport, tables: [{ start: 0, step: 1 }] }, reset: true });
    }
    expect(restorePlotState({ xMin: 0, xMax: 4, yMin: 0, yMax: 1 }, [{ start: 0, step: 0 }]).state.tables).toEqual([tableForView({ xMin: 0, xMax: 4, yMin: 0, yMax: 1 })]);
  });
});
