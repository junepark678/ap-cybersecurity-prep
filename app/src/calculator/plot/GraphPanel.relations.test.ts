// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { graphText } from '../../text/graph';
import type { PlotFunction } from './compile';
import { GraphPanel } from './GraphPanel';
import { defaultPlotState } from './state';

/**
 * Relations in the graph panel (#376), in a DOM: the legend says how each is drawn and why one is not, the overlap of shaded
 * regions is said under it, points on relations are listed and chosen like any other, and the panel follows the system's
 * forced colours. The canvas itself, in two browsers, is e2e/graph-relations.spec.ts.
 */
describe('the graph panel draws relations and says how', () => {
  let host: HTMLElement | null = null;
  const queue: (() => void)[] = [];
  afterEach(() => { if (host) render(null, host); host?.remove(); host = null; queue.length = 0; vi.unstubAllGlobals(); });

  function mount(functions: PlotFunction[]): void {
    host = document.createElement('div');
    document.body.append(host);
    act(() => { render(h(GraphPanel, { functions, state: defaultPlotState(), onStateChange: () => {}, schedule: task => queue.push(task), now: () => 0 }), host!); });
  }
  const runTurns = (): void => {
    while (queue.length) act(() => { while (queue.length) queue.shift()!(); });
  };
  const legend = (): string[] => [...host!.querySelectorAll('.Graph__function')].map(item => item.textContent ?? '');
  const overlap = (): string | null => host!.querySelector('.Graph__overlap')?.textContent ?? null;
  const options = (): string[] => [...host!.querySelectorAll('[role="option"]')].map(option => option.textContent ?? '');
  const readout = (): string => host!.querySelector('.Graph__readout')!.textContent ?? '';

  it('says which side each inequality shades, how it is hatched and what its boundary\'s dash means', () => {
    mount([{ id: 'a', text: 'y<2x+1' }, { id: 'b', text: 'y>=-x-2' }]);
    runTurns();
    const [first, second] = legend();
    expect(first).toContain('r1');
    expect(first).toContain('Shaded below its boundary. Hatched with lines rising to the right. Its boundary is dashed: points on it are not included.');
    expect(second).toContain('Shaded above its boundary. Hatched with lines falling to the right. Its boundary is solid: points on it are included.');
  });

  it('says where the shaded regions overlap, with a point checked to be in both, and says so when they cannot', () => {
    mount([{ id: 'a', text: 'y<2x+1' }, { id: 'b', text: 'y>=-x-2' }]);
    expect(overlap()).toBe(null);
    runTurns();
    expect(overlap()).toMatch(/^The shaded regions of r1 and r2 overlap, where their hatching crosses\. For example, \(-?[\d.]+, -?[\d.]+\) is in all of them\.$/);
    render(null, host!);
    host!.remove();
    mount([{ id: 'a', text: 'y>x+1' }, { id: 'b', text: 'y<x-1' }]);
    runTurns();
    expect(overlap()).toBe('Sampling every 4 pixels found no point that is in all the shaded regions of r1 and r2 in this view. They may still meet along a boundary or in a strip narrower than that. Zoom in to look closer, or out to look further.');
  });

  it('never says that regions which touch do not overlap: the lattice can miss a shared boundary (review of #376)', () => {
    // The disc x^2 + y^2 <= 4 and the half-plane y >= 2 share only (0, 2), which the points list finds; x >= 2 and x <= 2 share
    // the line x = 2. A 4-pixel lattice need not land on either, so the panel says what sampling found and no more.
    mount([{ id: 'a', text: 'x^2+y^2<=4' }, { id: 'b', text: 'y>=2' }]);
    runTurns();
    expect(options()).toContain('Intersection of r1 and r2(0, 2)');
    expect(overlap()).toBe('Sampling every 4 pixels found no point that is in all the shaded regions of r1 and r2 in this view. They may still meet along a boundary or in a strip narrower than that. Zoom in to look closer, or out to look further.');
    expect(overlap()).not.toMatch(/do not overlap|no overlap/);
    render(null, host!);
    host!.remove();
    mount([{ id: 'a', text: 'x>=2' }, { id: 'b', text: 'x<=2' }]);
    runTurns();
    expect(options()).toEqual(['Root of r1(2, 0)', 'Root of r2(2, 0)']);
    expect(overlap()).toBe('Sampling every 4 pixels found no point that is in all the shaded regions of r1 and r2 in this view. They may still meet along a boundary or in a strip narrower than that. Zoom in to look closer, or out to look further.');
    expect(overlap()).not.toMatch(/do not overlap|no overlap/);
  });

  it('says plainly that a comparison it does not draw is not graphed, and why', () => {
    mount([{ id: 'a', text: '1<x<3' }, { id: 'b', text: '2<3' }, { id: 'c', text: 'x^2+y^2<9' }]);
    expect(legend()[0]).toContain('Not graphed. A chain of comparisons, such as 1 < x < 3, is not graphed.');
    runTurns();
    const [chain, constant, disc] = legend();
    expect(chain).toContain('Not graphed. A chain of comparisons');
    expect(constant).toContain('Not graphed. This comparison has no x or y in it, so there is nothing to graph.');
    expect(disc).toContain('Shaded where it holds.');
    expect(host!.querySelector('canvas')!.getAttribute('aria-label')).toBe('Graph of r3. x from -10 to 10, y from -10 to 10.');
  });

  it('lists where a vertical line meets a circle, and chooses such a point though neither is a function of x', () => {
    mount([{ id: 'a', text: 'x=3' }, { id: 'b', text: 'x^2+y^2=25' }]);
    runTurns();
    expect(options()).toEqual([
      'Root of r2(-5, 0)',
      'Root of r1(3, 0)',
      'Intersection of r1 and r2(3, -4)',
      'Intersection of r1 and r2(3, 4)',
      'Root of r2(5, 0)'
    ]);
    expect(readout()).toBe(graphText.traceNone);
    act(() => { (host!.querySelectorAll('[role="option"]')[3] as HTMLElement).click(); });
    expect(readout()).toBe('Intersection of r1 and r2: x = 3, y = 4.');
  });

  it('traces the boundary of an inequality in y, and finds where it meets a circle', () => {
    mount([{ id: 'a', text: 'x^2+y^2=25' }, { id: 'b', text: 'y<x+1' }]);
    runTurns();
    expect(options()).toEqual(expect.arrayContaining(['Intersection of r1 and r2(-4, -3)', 'Intersection of r1 and r2(3, 4)']));
    act(() => { (host!.querySelectorAll('[role="option"]')[1] as HTMLElement).click(); });
    runTurns();
    expect(readout()).toBe('Intersection of r1 and r2: x = -4, y = -3.');
    expect((host!.querySelector('input[type=range]') as HTMLInputElement).disabled).toBe(false);
  });

  it('draws in forced colours when the system forces them, and follows the change', () => {
    const listeners: (() => void)[] = [];
    let forced = false;
    vi.stubGlobal('matchMedia', (query: string) => ({
      get matches() { return query === '(forced-colors: active)' ? forced : false; },
      addEventListener: (_: string, listener: () => void) => { listeners.push(listener); },
      removeEventListener: () => {}
    }));
    const contexts: { strokeStyle: unknown }[] = [];
    const strokes: unknown[] = [];
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
      const context = new Proxy({} as Record<string, unknown>, {
        get: (object, name: string) => (name in object ? object[name] : name === 'measureText' ? () => ({ width: 10 }) : () => {}),
        set: (object, name: string, value) => { object[name] = value; if (name === 'strokeStyle') strokes.push(value); return true; }
      });
      contexts.push(context as never);
      return context as never;
    });
    mount([{ id: 'a', text: 'y<2x+1' }]);
    runTurns();
    expect(strokes).toContain('#00569e');
    strokes.length = 0;
    forced = true;
    act(() => { for (const listener of listeners) listener(); });
    runTurns();
    expect(strokes.length).toBeGreaterThan(0);
    expect(strokes).not.toContain('#00569e');
  });
});
