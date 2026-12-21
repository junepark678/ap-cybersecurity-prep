// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it } from 'vitest';
import { GraphPanel } from './GraphPanel';
import { defaultPlotState } from './state';
import type { PlotFunction } from './compile';
import { graphText } from '../../text/graph';

/**
 * The points of the graph panel (#349) in a DOM: found in scheduled turns after the drawing, listed in a single-select
 * list box, chosen by Up and Down (the trace follows and the readout says the point), filtered by kind, and the rows
 * that cannot be listed said in words. The browsers, the canvas markers and a pointer on them are e2e/graph-points.spec.ts.
 */
describe('the graph panel lists the points it finds and lets the student choose one', () => {
  let host: HTMLElement | null = null;
  const queue: (() => void)[] = [];
  afterEach(() => { if (host) render(null, host); host?.remove(); host = null; queue.length = 0; });

  function mount(functions: PlotFunction[], state = defaultPlotState()): void {
    host = document.createElement('div');
    document.body.append(host);
    act(() => { render(h(GraphPanel, { functions, state, onStateChange: () => {}, schedule: task => queue.push(task), now: () => 0 }), host!); });
  }
  /** Runs every scheduled turn, and the turns of the jobs that start once those have rendered (the points after the drawing). */
  const runTurns = (): void => {
    while (queue.length) act(() => { while (queue.length) queue.shift()!(); });
  };
  const list = (): HTMLElement | null => host!.querySelector('[role="listbox"]');
  const options = (): string[] => [...host!.querySelectorAll('[role="option"]')].map(option => option.textContent ?? '');
  const status = (): string => host!.querySelector('.Graph__pointsStatus')!.textContent ?? '';
  const readout = (): string => host!.querySelector('.Graph__readout')!.textContent ?? '';
  const key = (name: string): void => { act(() => { list()!.dispatchEvent(new KeyboardEvent('keydown', { key: name, bubbles: true, cancelable: true })); }); };
  const selected = (): string => host!.querySelector('[role="option"][aria-selected="true"]')?.textContent ?? '';

  it('says it is finding points until its turns have run, then lists every point in order along x', () => {
    mount([{ id: 'p', text: 'x^2-2' }, { id: 'q', text: 'x' }]);
    expect(status()).toBe(graphText.pointsBusy);
    expect(list()).toBeNull();
    runTurns();
    expect(status()).toBe('6 points found.');
    expect(options()).toEqual([
      'Root of y1(-1.41421356237, 0)',
      'Intersection of y1 and y2(-1, -1)',
      'Root of y2(0, 0)',
      'Minimum of y1(0, -2)',
      'Root of y1(1.41421356237, 0)',
      'Intersection of y1 and y2(2, 2)'
    ]);
    expect(list()!.getAttribute('aria-activedescendant')).toBeNull();
  });

  it('chooses with Up, Down, Home and End: the choice follows, the trace moves to the point and the readout says it', () => {
    mount([{ id: 'p', text: 'x^2-2' }, { id: 'q', text: 'x' }]);
    runTurns();
    key('ArrowDown');
    expect(selected()).toBe('Root of y1(-1.41421356237, 0)');
    expect(readout()).toBe('Root of y1: x = -1.41421356237, y = 0.');
    const active = list()!.getAttribute('aria-activedescendant')!;
    expect(host!.querySelector(`#${CSS.escape(active)}`)!.getAttribute('aria-selected')).toBe('true');
    // The trace is on the point: its function and its x.
    expect(host!.querySelector<HTMLSelectElement>('select.Graph__input')!.value).toBe('p');
    expect(host!.querySelector<HTMLInputElement>('input[type="text"].Graph__input')!.value).toBe('-1.41421356237');
    key('ArrowDown');
    expect(readout()).toBe('Intersection of y1 and y2: x = -1, y = -1.');
    key('End');
    expect(selected()).toBe('Intersection of y1 and y2(2, 2)');
    key('ArrowDown');
    expect(selected()).toBe('Intersection of y1 and y2(2, 2)');
    key('Home');
    key('ArrowDown');
    key('ArrowDown');
    key('ArrowDown');
    expect(readout()).toBe('Minimum of y1: x = 0, y = -2.');
    key('ArrowUp');
    expect(readout()).toBe('Root of y2: x = 0, y = 0.');
    // Moving the trace by other means lets the point go.
    const x = host!.querySelector<HTMLInputElement>('input[type="text"].Graph__input')!;
    act(() => { x.value = '3'; x.dispatchEvent(new Event('change', { bubbles: true })); });
    expect(selected()).toBe('');
    runTurns();
    expect(readout()).toBe('y2: x = 3, y = 3.');
  });

  it('chooses by click too, and says when a tangent point touches rather than crosses', () => {
    mount([{ id: 'p', text: 'x^2' }, { id: 'q', text: '2x-1' }]);
    runTurns();
    const tangent = [...host!.querySelectorAll<HTMLElement>('[role="option"]')].find(option => option.textContent!.startsWith('Intersection'))!;
    act(() => { tangent.click(); });
    expect(selected()).toBe('Intersection of y1 and y2(1, 1)');
    expect(readout()).toMatch(/^Intersection of y1 and y2: x = 1, y = 1\. .*touch/);
  });

  it('filters by kind, and keeps a point that is two kinds under each', () => {
    mount([{ id: 'p', text: 'x^2' }, { id: 'q', text: 'x+2' }]);
    runTurns();
    const filter = host!.querySelector<HTMLSelectElement>('.Graph__points select')!;
    const choose = (value: string): void => { act(() => { filter.value = value; filter.dispatchEvent(new Event('change', { bubbles: true })); }); };
    choose('roots');
    expect(options()).toEqual(['Root of y2(-2, 0)', 'Root and minimum of y1(0, 0)']);
    choose('extrema');
    expect(options()).toEqual(['Root and minimum of y1(0, 0)']);
    choose('intersections');
    expect(options()).toEqual(['Intersection of y1 and y2(-1, 1)', 'Intersection of y1 and y2(2, 4)']);
    choose('endpoints');
    expect(options()).toEqual([]);
    expect(status()).toBe(graphText.pointsEmptyKind);
  });

  it('lists and announces cancellation uncertainty as an interval', () => {
    const state = defaultPlotState();
    mount([{ id: 'p', text: 'x^5-5*x^4+10*x^3-10*x^2+5*x-1' }],
      { ...state, viewport: { ...state.viewport, xMin: 0.99, xMax: 1.01 } });
    runTurns();
    const notes = host!.querySelector('.Graph__notes');
    expect(notes?.textContent).toMatch(/possible root between [\d.]+ and [\d.]+/);
    expect(status()).toContain(notes!.textContent!);
    expect(options().some(option => option.startsWith('Root'))).toBe(false);
  });

  it('steps between the roots the list and the legend show, and between no others: (x-1)(x-1.001953125) has two roots less than two thousandths apart', () => {
    mount([{ id: 'p', text: '(x-1)(x-1.001953125)' }]);
    const button = (name: string): HTMLButtonElement => [...host!.querySelectorAll<HTMLButtonElement>('button')].find(candidate => candidate.textContent === name)!;
    const press = (name: string): void => { act(() => { button(name).click(); }); };
    const facts = (): string => host!.querySelector('.Graph__facts')!.textContent ?? '';
    // Drawn, but its roots not yet checked: the legend and the buttons say so, and use no roots of their own.
    act(() => { while (queue.length) queue.shift()!(); });
    expect(host!.querySelector('canvas')!.dataset.render).toBe('done');
    expect(facts()).toContain(graphText.rootsChecking);
    press(graphText.traceNext);
    expect(readout()).toBe(graphText.traceRootsPending);
    runTurns();
    expect(options().filter(option => option.startsWith('Root'))).toEqual(['Root of y1(1, 0)', 'Root of y1(1.001953125, 0)']);
    expect(facts()).toContain('Roots at x = 1, 1.00195.');
    press(graphText.traceNext);
    expect(readout()).toBe('Root of y1: x = 1, y = 0.');
    expect(selected()).toBe('Root of y1(1, 0)');
    press(graphText.traceNext);
    expect(readout()).toBe('Root of y1: x = 1.001953125, y = 0.');
    // Back from 1.001953125 is 1, a thousandth away (found by review: the drawing alone had only 1.001953125, so there was no root behind it).
    press(graphText.tracePrevious);
    expect(readout()).toBe('Root of y1: x = 1, y = 0.');
    press(graphText.tracePrevious);
    expect(readout()).toBe(graphText.traceNoRoot);
  });

  it('says in words what it could not list: a malformed row, and a function with no points', () => {
    mount([{ id: 'p', text: '2x+' }, { id: 'q', text: '1/x' }]);
    runTurns();
    expect(status()).toBe(graphText.pointsEmptyAll);
    const notes = [...host!.querySelectorAll('.Graph__notes li')].map(item => item.textContent);
    expect(notes).toHaveLength(1);
    expect(notes[0]).toMatch(/^y1 has no points listed: /);
  });
});
