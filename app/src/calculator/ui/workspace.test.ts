// @vitest-environment jsdom
import { h, options, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { calculatorText, ct } from '../../text/calculator';
import { graphText } from '../../text/graph';
import { RowEngine } from '../engine';
import { CalculatorSession } from '../session';
import type { CalculatorPolicy, CalculatorState } from './state';
import { MAX_WAITING_COMMITS } from './evaluation';
import { CalculatorStore } from './store';
import { CalculatorStores, useCalculatorTool } from './tool';
import { CalculatorWorkspace } from './Workspace';

/**
 * The workspace over its real evaluation session, with every evaluation slice held until the test delivers it: the
 * session's scheduler posts each slice through a message channel, and this one keeps the messages. So a test can
 * change the inputs, commit a row, close the workspace or lose access while a job is still queued. Layout in a real
 * browser, and the two browser engines, are e2e/calculator.spec.ts.
 */
class HeldChannels {
  private readonly held: (() => void)[] = [];
  /** Slices that ran: messages delivered to a scheduler that was still open. */
  ran = 0;
  /** Schedulers closed. */
  closed = 0;

  install() {
    const channels = this;
    vi.stubGlobal('MessageChannel', class {
      readonly port1 = { onmessage: null as ((event: unknown) => void) | null, close: () => { channels.closed += 1; } };
      readonly port2 = {
        postMessage: () => {
          channels.held.push(() => {
            const handler = this.port1.onmessage;
            if (!handler) return;
            channels.ran += 1;
            handler({});
          });
        },
        close: () => {}
      };
    });
  }

  get queued(): number { return this.held.length; }

  /**
   * Delivers the held messages, and every message they post in turn, until none is left: each its own task, with the
   * workspace drawn after it, as a browser runs them.
   */
  deliver() {
    while (this.held.length) act(() => { this.held.shift()!(); });
  }

  /** Delivers the oldest held message alone, outside `act`: nothing is drawn until the caller draws. */
  step() {
    this.held.shift()!();
  }

  /** Delivers held messages one at a time until `done` holds; false if none is left first. */
  deliverUntil(done: () => boolean): boolean {
    while (!done()) {
      if (!this.held.length) return false;
      act(() => { this.held.shift()!(); });
    }
    return true;
  }
}

let channels: HeldChannels;
let host: HTMLElement;
beforeEach(() => {
  channels = new HeldChannels();
  channels.install();
  // jsdom has no CSS namespace; ids here need no escaping.
  vi.stubGlobal('CSS', { escape: (value: string) => value });
  host = document.body.appendChild(document.createElement('div'));
});
afterEach(() => {
  act(() => render(null, host));
  host.remove();
  vi.unstubAllGlobals();
});

const $ = <E extends Element = HTMLElement>(selector: string) => host.querySelector<E>(selector);
const field = (number: number) => host.querySelectorAll<HTMLInputElement>('.CalcRow__input')[number - 1]!;
const row = (number: number) => host.querySelectorAll<HTMLElement>('.CalcRow')[number - 1]!;
const result = (number: number) => row(number).querySelector<HTMLElement>('.CalcRow__result')!;
const status = () => $('[role="status"]')!.textContent!.trim();
const keyButton = (id: string) => $<HTMLButtonElement>(`.Key[data-key="${id}"]`)!;
const button = (name: string) => Array.from(host.querySelectorAll<HTMLButtonElement>('button'))
  .find(item => item.getAttribute('aria-label') === name || item.textContent?.trim() === name)!;

function type(input: HTMLInputElement, value: string) {
  act(() => {
    input.focus();
    input.value = value;
    input.setSelectionRange(value.length, value.length);
    input.dispatchEvent(new Event('input', { bubbles: true }));
  });
}
const keydown = (element: Element, key: string, modifiers: KeyboardEventInit = {}) => act(() => {
  element.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true, cancelable: true, ...modifiers }));
});
/**
 * Every message the status region says from the call on, in order, as an observer of the live region sees them: each
 * change of its text is one message, a repeat included (it differs by a trailing no-break space, dropped here). A write
 * of the same text is not one.
 */
function listen(): () => string[] {
  const region = $('[role="status"]')!;
  const records: MutationRecord[] = [];
  const observer = new MutationObserver(list => { records.push(...list); });
  observer.observe(region, { characterData: true, characterDataOldValue: true, childList: true, subtree: true });
  return () => {
    records.push(...observer.takeRecords());
    const said: string[] = [];
    records.forEach((record, index) => {
      if (record.type !== 'characterData') throw new Error('The status region replaced its text instead of changing it');
      // A write of the text it already had is no change, so nothing is heard.
      const after = records[index + 1]?.oldValue ?? region.textContent ?? '';
      if (after !== record.oldValue) said.push(after.trim());
    });
    return said;
  };
}

/**
 * Holds Preact's draws and its after-paint effects until the test asks for them, as a browser orders them: a draw once
 * the task that asked for it ends, and passive effects only after the next paint (or at the start of the component's
 * next draw, if that comes first). A held slice can then run between a draw and its paint, as it can in a browser.
 */
function holdFrames() {
  const before = { draw: options.debounceRendering, frame: options.requestAnimationFrame };
  let draw: (() => void) | null = null;
  let paint: (() => void) | null = null;
  options.debounceRendering = callback => { draw = callback; };
  options.requestAnimationFrame = callback => { paint = callback; };
  return {
    draw() { const next = draw; draw = null; next?.(); },
    paint() { const next = paint; paint = null; next?.(); },
    release() { options.debounceRendering = before.draw; options.requestAnimationFrame = before.frame; }
  };
}

/** Every history entry, newest first, as its text and result. */
const recorded = (store: CalculatorStore) => store.history.map(({ text, result: value }) => [text, value]);
/** Activation from the keyboard: a click with no pointer detail, as Enter or Space on a focused button gives. */
const activate = (element: HTMLElement) => act(() => {
  element.focus();
  element.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 0 }));
});

function mount(stored?: unknown) {
  const store = new CalculatorStore({ stored, modes: ['scientific'] });
  act(() => { render(h(CalculatorWorkspace, { store, id: 'w' }), host); });
  channels.deliver();
  return store;
}

describe('the calculator workspace over a held evaluation (#347)', () => {
  it('shows every row as pending, never a result of older text, until the answer for the text shown arrives', () => {
    mount();
    type(field(1), 'a=42');
    channels.deliver();
    expect(result(1).textContent).toBe('a = 42');

    type(field(1), 'b=2');
    expect(channels.queued).toBeGreaterThan(0);
    expect(row(1).dataset.state).toBe('pending');
    expect(result(1).textContent).toBe(calculatorText.resultPending);
    expect(result(1).getAttribute('aria-busy')).toBe('true');
    channels.deliver();
    expect(result(1).textContent).toBe('b = 2');
    expect(result(1).hasAttribute('aria-busy')).toBe(false);

    // An error is not kept on newer text either: no invalid mark, diagnostic or Select control while pending.
    type(field(1), '2+*3');
    channels.deliver();
    expect(field(1).getAttribute('aria-invalid')).toBe('true');
    expect(row(1).querySelector('.CalcRow__problem')).not.toBeNull();
    type(field(1), '2+3');
    expect(field(1).hasAttribute('aria-invalid')).toBe(false);
    expect(row(1).querySelector('.CalcRow__problem')).toBeNull();
    expect(row(1).dataset.state).toBe('pending');
    channels.deliver();
    expect(result(1).textContent).toBe('= 5');
  });

  it('says and records the committed text and its own result when the row is edited before the answer', () => {
    const store = mount();
    type(field(1), '3+4');
    keydown(field(1), 'Enter');
    expect(document.activeElement).toBe(field(2));
    // Edited again before anything is computed: the rows show 3+5 first, without waiting for the commit...
    type(field(1), '3+5');
    expect(channels.deliverUntil(() => row(1).dataset.state === 'value')).toBe(true);
    expect(result(1).textContent).toBe('= 8');
    expect(store.history).toEqual([]);
    // ...and the commit still answers 3+4 once they are shown, named by its committed text beside the new text.
    channels.deliver();
    expect(store.history.map(({ text, result: value }) => [text, value])).toEqual([['3+4', '= 7']]);
    expect(status()).toBe(ct('announceValueOf', { text: '3+4', result: '= 7' }));
    // The text shown is computed after the commit's answer.
    expect(result(1).textContent).toBe('= 8');

    // Two commits waiting at once are both recorded, each with its own text.
    type(field(2), 'r=2');
    keydown(field(2), 'Enter');
    type(field(3), 'r^3');
    keydown(field(3), 'Enter');
    type(field(3), 'r^4');
    channels.deliver();
    expect(store.history.map(({ text, result: value }) => [text, value])).toEqual([['r^3', '= 8'], ['r=2', 'r = 2'], ['3+4', '= 7']]);
    expect(result(3).textContent).toBe('= 16');
  });

  it('settles held commits in Enter order, though the rows shown are answered first', () => {
    const store = mount();
    type(field(1), '3+4');
    keydown(field(1), 'Enter');
    type(field(2), '3+5');
    keydown(field(2), 'Enter');
    // The rows shown (3+4, 3+5) are computed first, and they are the second commit's inputs: that answer waits for
    // the first commit's.
    expect(channels.deliverUntil(() => row(2).dataset.state === 'value')).toBe(true);
    expect(result(2).textContent).toBe('= 8');
    expect(store.history).toEqual([]);
    channels.deliver();
    expect(recorded(store)).toEqual([['3+5', '= 8'], ['3+4', '= 7']]);
    // Both settle in the same turn, and both are said, in Enter order (#350, from #437): neither replaces the other.
    expect(status()).toBe(`${ct('announceValue', { number: 1, result: '= 7' })} ${ct('announceValue', { number: 2, result: '= 8' })}`);
  });

  it.each([
    ['the session refuses its inputs', () => {
      const request = CalculatorSession.prototype.request;
      vi.spyOn(CalculatorSession.prototype, 'request').mockImplementation(function (this: CalculatorSession, rows, angle) {
        if (!rows.some(({ text }) => text === 'boom')) return request.call(this, rows, angle);
        // As the session does with rows it refuses: the request before is abandoned, then it throws.
        this.cancel();
        throw new TypeError('refused');
      });
    }],
    ['a slice of its job throws', () => {
      const planSteps = RowEngine.prototype.planSteps;
      vi.spyOn(RowEngine.prototype, 'planSteps').mockImplementation(function (this: RowEngine, rows, angle) {
        if (!rows.some(({ text }) => text === 'boom')) return planSteps.call(this, rows, angle);
        return (function* () { throw new Error('slice failed'); })() as ReturnType<RowEngine['planSteps']>;
      });
    }]
  ])('a commit that cannot be computed (%s) is dropped in its turn and never holds back later ones', (_, breakIt) => {
    const reported: unknown[] = [];
    const listener = (event: ErrorEvent) => { reported.push(event.error); event.preventDefault(); };
    window.addEventListener('error', listener);
    try {
      breakIt();
      const store = mount();
      type(field(1), '3+4');
      keydown(field(1), 'Enter');
      type(field(2), 'boom');
      keydown(field(2), 'Enter');
      type(field(2), '5+5');
      keydown(field(2), 'Enter');
      channels.deliver();
      expect(recorded(store)).toEqual([['5+5', '= 10'], ['3+4', '= 7']]);
      // The failed commit says so in its turn, by its committed text (the row reads 5+5 now), before the newer result.
      const failed = ct('announceValueOf', { text: 'boom', result: calculatorText.resultFailed });
      expect(status()).toContain(`${failed} ${ct('announceValue', { number: 2, result: '= 10' })}`);
      expect(status().endsWith(ct('announceValue', { number: 2, result: '= 10' }))).toBe(true);
      expect(result(2).textContent).toBe('= 10');
      // The failure is reported, not swallowed.
      expect(reported.length).toBeGreaterThan(0);
    } finally {
      window.removeEventListener('error', listener);
      vi.restoreAllMocks();
    }
  });

  it('Enter held behind an older commit queues nothing for a blank row, and one commit for Enter repeated on a row (R13)', () => {
    const store = mount();
    type(field(1), '3+4');
    keydown(field(1), 'Enter');
    type(field(1), '3+5');
    // The rows shown are answered first; the commit of 3+4 is still computing, its slice held.
    expect(channels.deliverUntil(() => row(1).dataset.state === 'value')).toBe(true);
    expect(channels.queued).toBeGreaterThan(0);
    const requests = vi.spyOn(CalculatorSession.prototype, 'request');
    const record = vi.spyOn(store, 'record');
    try {
      // Enter held down on the trailing blank row, then Enter again and again on row 1 (as Up and Enter would).
      for (let press = 0; press < 2000; press += 1) keydown(field(2), 'Enter');
      for (let press = 0; press < 2000; press += 1) keydown(field(1), 'Enter');
      expect(requests).not.toHaveBeenCalled();
      channels.deliver();
      // Each Enter that can say or record anything settles once, in Enter order: 3+4, then 3+5 once.
      expect(record).toHaveBeenCalledTimes(2);
      expect(recorded(store)).toEqual([['3+5', '= 8'], ['3+4', '= 7']]);
      expect(status()).toBe(`${ct('announceValueOf', { text: '3+4', result: '= 7' })} ${ct('announceValue', { number: 1, result: '= 8' })}`);
    } finally {
      vi.restoreAllMocks();
    }
  });

  it('Enter on a blank row commits nothing, so it adds no computation while the rows are pending (R13)', () => {
    mount();
    type(field(1), '1+1');
    keydown(field(1), 'Enter');
    channels.deliver();
    const requests = vi.spyOn(CalculatorSession.prototype, 'request');
    try {
      type(field(1), '1+2');
      keydown(field(2), 'Enter');
      type(field(1), '1+3');
      channels.deliver();
      expect(result(1).textContent).toBe('= 4');
      // Only the inputs shown were asked for: 1+2, abandoned at the next key, and 1+3. Nothing for the blank row.
      expect(requests).toHaveBeenCalledTimes(2);
    } finally {
      vi.restoreAllMocks();
    }
  });

  it.each([
    ['the session refuses them once', () => {
      const request = CalculatorSession.prototype.request;
      let refused = false;
      vi.spyOn(CalculatorSession.prototype, 'request').mockImplementation(function (this: CalculatorSession, rows, angle) {
        if (refused || !rows.some(({ text }) => text === '3+4')) return request.call(this, rows, angle);
        refused = true;
        this.cancel();
        throw new TypeError('refused');
      });
    }],
    ['a slice of their job throws once', () => {
      const planSteps = RowEngine.prototype.planSteps;
      let thrown = false;
      vi.spyOn(RowEngine.prototype, 'planSteps').mockImplementation(function (this: RowEngine, rows, angle) {
        if (thrown || !rows.some(({ text }) => text === '3+4')) return planSteps.call(this, rows, angle);
        thrown = true;
        return (function* () { throw new Error('slice failed'); })() as ReturnType<RowEngine['planSteps']>;
      });
    }]
  ])('inputs that failed (%s) are computed again after an edit away and back (R14)', (_, breakIt) => {
    const listener = (event: ErrorEvent) => { event.preventDefault(); };
    window.addEventListener('error', listener);
    try {
      breakIt();
      mount();
      type(field(1), '3+4');
      channels.deliver();
      expect(result(1).textContent).not.toBe('= 7');
      type(field(1), '3+5');
      channels.deliver();
      expect(result(1).textContent).toBe('= 8');
      type(field(1), '3+4');
      expect(channels.queued).toBeGreaterThan(0);
      channels.deliver();
      expect(result(1).textContent).toBe('= 7');
      expect(row(1).dataset.state).toBe('value');
    } finally {
      window.removeEventListener('error', listener);
      vi.restoreAllMocks();
    }
  });

  it.each([
    ['still computing', false],
    ['already answered', true]
  ])('Enter again after a failed commit is a retry, settled in its turn, when the retry is %s at Enter (R15)', (_, answered) => {
    const listener = (event: ErrorEvent) => { event.preventDefault(); };
    window.addEventListener('error', listener);
    const planSteps = RowEngine.prototype.planSteps;
    let thrown = false;
    vi.spyOn(RowEngine.prototype, 'planSteps').mockImplementation(function (this: RowEngine, rows, angle) {
      if (thrown || !rows.some(({ text }) => text === '3+4')) return planSteps.call(this, rows, angle);
      thrown = true;
      return (function* () { throw new Error('slice failed'); })() as ReturnType<RowEngine['planSteps']>;
    });
    try {
      const store = mount();
      type(field(1), '1+1');
      keydown(field(1), 'Enter');
      type(field(1), '3+4');
      keydown(field(1), 'Enter');
      const said = listen();
      // The commit of 3+4 fails in its first slice; the commit of 1+1 is still held, so the failed one waits behind it.
      // It says its failure in its turn, by its row, so the failure is not said in general now as well (#350).
      expect(channels.deliverUntil(() => row(1).dataset.state === 'failed')).toBe(true);
      expect(said()).toEqual([]);
      expect(store.history).toEqual([]);
      type(field(1), '3+5');
      type(field(1), '3+4');
      if (answered) expect(channels.deliverUntil(() => row(1).dataset.state === 'value')).toBe(true);
      expect(store.history).toEqual([]);
      keydown(field(1), 'Enter');
      channels.deliver();
      expect(result(1).textContent).toBe('= 7');
      expect(recorded(store)).toEqual([['3+4', '= 7'], ['1+1', '= 2']]);
      // In Enter order, and said once: 1+1, the commit of 3+4 that failed, and its retry.
      expect(said()).toEqual([[
        ct('announceValueOf', { text: '1+1', result: '= 2' }), ct('announceValue', { number: 1, result: calculatorText.resultFailed }),
        ct('announceValue', { number: 1, result: '= 7' }),
      ].join(' ')]);
    } finally {
      window.removeEventListener('error', listener);
      vi.restoreAllMocks();
    }
  });

  it('Enter on a row that shows it could not be computed, failing again, says so again by its row (#350, from #437)', () => {
    const listener = (event: ErrorEvent) => { event.preventDefault(); };
    window.addEventListener('error', listener);
    const planSteps = RowEngine.prototype.planSteps;
    vi.spyOn(RowEngine.prototype, 'planSteps').mockImplementation(function (this: RowEngine, rows, angle) {
      if (!rows.some(({ text }) => text === 'boom')) return planSteps.call(this, rows, angle);
      return (function* () { throw new Error('slice failed'); })() as ReturnType<RowEngine['planSteps']>;
    });
    try {
      mount();
      type(field(1), 'boom');
      channels.deliver();
      expect(row(1).dataset.state).toBe('failed');
      expect(status()).toBe(calculatorText.resultFailed);
      const said = listen();
      const failure = ct('announceValue', { number: 1, result: calculatorText.resultFailed });
      keydown(field(1), 'Enter');
      channels.deliver();
      expect(said()).toEqual([failure]);
      // And again: each Enter that fails is said, once, by its row, not only the first.
      keydown(field(1), 'Enter');
      channels.deliver();
      expect(said()).toEqual([failure, failure]);
    } finally {
      window.removeEventListener('error', listener);
      vi.restoreAllMocks();
    }
  });

  it('a commit that fails before the draw before it has run its passive effects is said once, by its row, never again in general (#350)', () => {
    const listener = (event: ErrorEvent) => { event.preventDefault(); };
    window.addEventListener('error', listener);
    const planSteps = RowEngine.prototype.planSteps;
    vi.spyOn(RowEngine.prototype, 'planSteps').mockImplementation(function (this: RowEngine, rows, angle) {
      if (!rows.some(({ text }) => text === 'boom')) return planSteps.call(this, rows, angle);
      return (function* () { throw new Error('slice failed'); })() as ReturnType<RowEngine['planSteps']>;
    });
    const frames = holdFrames();
    try {
      mount();
      type(field(1), 'boom');
      channels.deliver();
      expect(status()).toBe(calculatorText.resultFailed);
      const said = listen();
      // Enter on the last row adds one, so the inputs change and the row's failure is no longer shown; the commit's
      // slice fails in the next task, after the draw and before its paint.
      field(1).dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
      frames.draw();
      expect(row(1).dataset.state).not.toBe('failed');
      while (row(1).dataset.state !== 'failed') {
        expect(channels.queued).toBeGreaterThan(0);
        channels.step();
        frames.draw();
      }
      for (let frame = 0; frame < 3; frame += 1) { frames.paint(); frames.draw(); }
      expect(said()).toEqual([ct('announceValue', { number: 1, result: calculatorText.resultFailed })]);
    } finally {
      frames.release();
      window.removeEventListener('error', listener);
      vi.restoreAllMocks();
    }
  });

  it('a row shown again whose inputs could not be computed says so again, after every row was hidden (#350, from #437)', () => {
    const listener = (event: ErrorEvent) => { event.preventDefault(); };
    window.addEventListener('error', listener);
    const planSteps = RowEngine.prototype.planSteps;
    vi.spyOn(RowEngine.prototype, 'planSteps').mockImplementation(function (this: RowEngine, rows, angle) {
      if (!rows.some(({ text }) => text === 'boom')) return planSteps.call(this, rows, angle);
      return (function* () { throw new Error('slice failed'); })() as ReturnType<RowEngine['planSteps']>;
    });
    try {
      mount();
      type(field(1), 'boom');
      channels.deliver();
      expect(row(1).dataset.state).toBe('failed');
      activate(button(ct('showExpression', { number: 1 })));
      expect(row(1).dataset.state).toBe('hidden');
      expect(status()).toBe(ct('announceHidden', { number: 1 }));
      activate(button(ct('showExpression', { number: 1 })));
      expect(row(1).dataset.state).toBe('failed');
      expect(status()).toBe(`${ct('announceShown', { number: 1 })} ${calculatorText.resultFailed}`);
    } finally {
      window.removeEventListener('error', listener);
      vi.restoreAllMocks();
    }
  });

  it('a commit skipped past the cap of waiting commits is said, by its text, and kept out of History (#350, from #437)', () => {
    const store = mount();
    type(field(1), '7*7');
    keydown(field(1), 'Enter');
    // The commit of 7*7 waits, its slice held; sixteen more different commits come after it, one past the cap.
    for (let index = 0; index < MAX_WAITING_COMMITS; index += 1) {
      type(field(1), `${index}+${index}`);
      keydown(field(1), 'Enter');
    }
    expect(status()).toBe(ct('announceSkipped', { text: '7*7' }));
    channels.deliver();
    expect(recorded(store).map(([text]) => text)).not.toContain('7*7');
    expect(recorded(store)[0]).toEqual(['15+15', '= 30']);
    expect(recorded(store)).toHaveLength(MAX_WAITING_COMMITS);
  });

  it('a pending row lets go of the height kept from its last answer when its width changes, as when the panel is resized (#350, from #437)', () => {
    let width = 300;
    const observers: (() => void)[] = [];
    vi.stubGlobal('ResizeObserver', class {
      constructor(private readonly callback: () => void) {}
      observe() { observers.push(this.callback); }
      disconnect() { observers.splice(observers.indexOf(this.callback), 1); }
    });
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() =>
      ({ x: 0, y: 0, top: 0, left: 0, right: width, bottom: 64, width, height: 64, toJSON: () => ({}) }));
    try {
      mount();
      type(field(1), '2+*3');
      channels.deliver();
      const main = () => row(1).querySelector<HTMLElement>('.CalcRow__main')!;
      type(field(1), '2+3');
      expect(row(1).dataset.state).toBe('pending');
      expect(main().style.minHeight).toBe('64px');
      // The same width keeps the height; a new one lets it go until the answer is drawn and measured again.
      act(() => { for (const observer of [...observers]) observer(); });
      expect(main().style.minHeight).toBe('64px');
      width = 240;
      act(() => { for (const observer of [...observers]) observer(); });
      expect(main().style.minHeight).toBe('');
      channels.deliver();
      expect(result(1).textContent).toBe('= 5');
    } finally {
      vi.restoreAllMocks();
    }
  });

  it('inputs shown that cannot be computed say so on each row with text and in the status region, never as pending or an older result (F6)', () => {
    const listener = (event: ErrorEvent) => { event.preventDefault(); };
    window.addEventListener('error', listener);
    const planSteps = RowEngine.prototype.planSteps;
    vi.spyOn(RowEngine.prototype, 'planSteps').mockImplementation(function (this: RowEngine, rows, angle) {
      if (!rows.some(({ text }) => text === 'boom')) return planSteps.call(this, rows, angle);
      return (function* () { throw new Error('slice failed'); })() as ReturnType<RowEngine['planSteps']>;
    });
    try {
      mount();
      type(field(1), '7');
      activate(button(calculatorText.addExpression));
      activate(button(calculatorText.addExpression));
      channels.deliver();
      expect(result(1).textContent).toBe('= 7');
      type(field(2), 'boom');
      channels.deliver();
      for (const number of [1, 2]) {
        expect(row(number).dataset.state).toBe('failed');
        expect(result(number).textContent).toBe(calculatorText.resultFailed);
        expect(result(number).hasAttribute('aria-busy')).toBe(false);
        expect(field(number).hasAttribute('aria-invalid')).toBe(false);
      }
      // Row 1's older result is not kept: these inputs have no answer at all. A blank row has nothing to say.
      expect(host.querySelector('.Calc__rows')!.textContent).not.toContain('= 7');
      expect(row(3).dataset.state).toBe('blank');
      expect(result(3).textContent).toBe('');
      expect(status()).toBe(calculatorText.resultFailed);
      // An edit asks again at once.
      type(field(2), '8');
      expect(row(2).dataset.state).toBe('pending');
      expect(result(2).textContent).toBe(calculatorText.resultPending);
      channels.deliver();
      expect(result(1).textContent).toBe('= 7');
      expect(result(2).textContent).toBe('= 8');
    } finally {
      window.removeEventListener('error', listener);
      vi.restoreAllMocks();
    }
  });

  it('a committed row deleted or edited before its answer is said with its committed text, a definition by its result alone (F7, F8)', () => {
    const store = mount();
    type(field(1), 'r=2');
    keydown(field(1), 'Enter');
    activate(button(ct('deleteExpression', { number: 1 })));
    channels.deliver();
    expect(status()).toBe('r = 2');

    type(field(1), '3+4');
    keydown(field(1), 'Enter');
    type(field(1), '3+5');
    channels.deliver();
    expect(status()).toBe(ct('announceValueOf', { text: '3+4', result: '= 7' }));

    type(field(2), 'k=5');
    keydown(field(2), 'Enter');
    type(field(2), 'k=6');
    channels.deliver();
    expect(status()).toBe('k = 5');

    type(field(3), 'f(x)=x^2');
    keydown(field(3), 'Enter');
    type(field(3), 'f(x)=x^3');
    channels.deliver();
    expect(status()).toBe(ct('resultDefinesFunction', { name: 'f', parameter: 'x' }));

    // Edited and put back before the answer: it reads as it did, so it is named by where it is.
    type(field(4), '2*3');
    keydown(field(4), 'Enter');
    type(field(4), '2*4');
    type(field(4), '2*3');
    channels.deliver();
    expect(status()).toBe(ct('announceValue', { number: 4, result: '= 6' }));
    expect(recorded(store)).toEqual([['2*3', '= 6'], ['f(x)=x^2', 'Defines f(x)'], ['k=5', 'k = 5'], ['3+4', '= 7'], ['r=2', 'r = 2']]);
  });

  it('names a committed row by where it is when its answer arrives, or by its text once it is deleted', () => {
    const store = mount();
    type(field(1), '7*8');
    keydown(field(1), 'Enter');
    keydown(field(1), 'ArrowDown', { altKey: true });
    expect(field(2).value).toBe('7*8');
    channels.deliver();
    expect(status()).toBe(ct('announceValue', { number: 2, result: '= 56' }));

    type(field(1), '6*9');
    keydown(field(1), 'Enter');
    activate(button(ct('deleteExpression', { number: 1 })));
    expect(status()).toBe(ct('announceDeleted', { number: 1 }));
    channels.deliver();
    expect(status()).toBe(ct('announceValueOf', { text: '6*9', result: '= 54' }));
    expect(status()).toBe('6*9 = 54');
    expect(recorded(store)[0]).toEqual(['6*9', '= 54']);
  });

  it('keeps a pending row as tall as it was with its last answer, with nothing of an older error shown', () => {
    // jsdom has no layout: the field and result area measures 96 px with a diagnostic box, 66 px without.
    vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
      const height = this.querySelector('.CalcRow__problem') ? 96 : 66;
      return { x: 0, y: 0, top: 0, left: 0, width: 300, height, right: 300, bottom: height, toJSON: () => ({}) } as DOMRect;
    });
    try {
      mount();
      const main = () => row(1).querySelector<HTMLElement>('.CalcRow__main')!;
      type(field(1), '2+*3');
      channels.deliver();
      expect(row(1).dataset.state).toBe('error');
      expect(main().style.minHeight).toBe('');
      type(field(1), '2+3');
      expect(row(1).dataset.state).toBe('pending');
      expect(main().style.minHeight).toBe('96px');
      expect(field(1).hasAttribute('aria-invalid')).toBe(false);
      expect(row(1).querySelector('.CalcRow__problem')).toBeNull();
      expect(result(1).textContent).toBe(calculatorText.resultPending);
      channels.deliver();
      expect(result(1).textContent).toBe('= 5');
      expect(main().style.minHeight).toBe('');
      // Pending again after a value: the reserved height is the value's.
      type(field(1), '2+4');
      expect(main().style.minHeight).toBe('66px');
    } finally {
      vi.restoreAllMocks();
    }
  });

  it('ends its store subscription while it unmounts, so a workspace that is gone is never notified', () => {
    const store = new CalculatorStore({ modes: ['scientific'] });
    const subscribe = store.subscribe.bind(store);
    let notified = 0;
    store.subscribe = listener => subscribe(() => { notified += 1; listener(); });
    act(() => { render(h(CalculatorWorkspace, { store, id: 'w' }), host); });
    act(() => { store.edit(store.state.expressions[0]!.id, '1'); });
    expect(notified).toBe(1);
    // No act: nothing that Preact defers until after paint has run yet.
    render(null, host);
    store.edit(store.state.expressions[0]!.id, '12');
    expect(notified).toBe(1);
  });

  it('closing the workspace while a job is queued stops it at once: no slice runs after the workspace is gone', () => {
    mount();
    type(field(1), '2^10');
    expect(channels.queued).toBeGreaterThan(0);
    // No act: nothing that Preact defers until after paint has run yet.
    render(null, host);
    expect(channels.closed).toBe(1);
    const ran = channels.ran;
    channels.deliver();
    expect(channels.ran).toBe(ran);
  });

  it.each([
    ['access is lost', { policy: 'scientific', blocked: true }],
    ['the policy turns off', { policy: 'off', blocked: false }]
  ] as const)('the frame panel stops its queued job at once when %s', (_, lost) => {
    const stores = new CalculatorStores();
    function Host({ policy, blocked }: { policy: CalculatorPolicy; blocked: boolean }) {
      const tool = useCalculatorTool({ policy, attempt: 'A', blocked, stores });
      return h('div', null, h('button', { type: 'button', id: 'open', onClick: tool.toggle }, 'Calculator'), tool.panel);
    }
    act(() => { render(h(Host, { policy: 'scientific', blocked: false }), host); });
    act(() => { $('#open')!.click(); });
    channels.deliver();
    type(field(1), '6*7');
    expect(channels.queued).toBeGreaterThan(0);
    render(h(Host, lost), host);
    expect($('.Calc')).toBeNull();
    expect(channels.closed).toBe(1);
    const ran = channels.ran;
    channels.deliver();
    expect(channels.ran).toBe(ran);
  });

  it('a switchable frame panel draws one mode switch, in its title bar, on the tool\'s seam, and says each change once (#377)', () => {
    const stores = new CalculatorStores();
    let seen: { mode: string | null; modes: readonly string[] } = { mode: null, modes: [] };
    function Host({ policy, attempt }: { policy: CalculatorPolicy; attempt: string }) {
      const tool = useCalculatorTool({ policy, attempt, stores });
      seen = { mode: tool.mode, modes: tool.modes };
      return h('div', null, h('button', { type: 'button', id: 'open', onClick: tool.toggle }, 'Calculator'),
        h('button', { type: 'button', id: 'graph', onClick: () => tool.setMode('graphing') }, 'Graph'), tool.panel);
    }
    act(() => { render(h(Host, { policy: 'switchable', attempt: 'A' }), host); });
    act(() => { $('#open')!.click(); });
    channels.deliver();
    const radios = () => Array.from(host.querySelectorAll<HTMLInputElement>('input[type="radio"]')).filter(radio => /mode/.test(radio.name));
    expect(radios().map(radio => [radio.name, radio.value, radio.checked])).toEqual([
      ['calculator-panel-mode', 'scientific', true], ['calculator-panel-mode', 'graphing', false]]);
    expect(radios().every(radio => radio.closest('.CalcPanel__bar'))).toBe(true);
    expect($('.Calc__toolbar input[name$="mode"]')).toBeNull();
    expect($('.CalcPanel__mode')).toBeNull();
    const said = listen();
    act(() => { radios()[1]!.click(); });
    expect(seen).toEqual({ mode: 'graphing', modes: ['scientific', 'graphing'] });
    expect(radios()[1]!.checked).toBe(true);
    expect($('.Calc__graph')).not.toBeNull();
    // The seam itself moves the same switch, and a change from either is said once.
    act(() => { radios()[0]!.click(); });
    act(() => { $('#graph')!.click(); });
    expect(radios()[1]!.checked).toBe(true);
    expect(said()).toEqual([
      ct('announceMode', { mode: calculatorText.modeGraphing }), ct('announceMode', { mode: calculatorText.modeScientific }),
      ct('announceMode', { mode: calculatorText.modeGraphing })]);
    // A policy of one mode names it in the bar and offers no switch anywhere.
    act(() => { render(null, host); });
    act(() => { render(h(Host, { policy: 'scientific', attempt: 'B' }), host); });
    act(() => { $('#open')!.click(); });
    channels.deliver();
    expect(radios()).toEqual([]);
    expect($('.CalcPanel__mode')!.textContent).toBe(calculatorText.modeScientific);
  });

  it('a crowded frame panel floats at the band\'s right without Dock, and docks again once there is room (#377)', () => {
    const stores = new CalculatorStores();
    let docked: boolean | null = null;
    function Host({ crowded }: { crowded: boolean }) {
      const tool = useCalculatorTool({ policy: 'switchable', attempt: 'A', stores, crowded });
      docked = tool.docked;
      return h('div', null, h('button', { type: 'button', id: 'open', onClick: tool.toggle }, 'Calculator'), tool.panel);
    }
    act(() => { render(h(Host, { crowded: false }), host); });
    act(() => { $('#open')!.click(); });
    channels.deliver();
    const panel = () => $('.CalcPanel')!;
    expect([panel().dataset.placement, docked]).toEqual(['docked', true]);
    act(() => { render(h(Host, { crowded: true }), host); });
    expect([panel().dataset.placement, docked]).toEqual(['floating', false]);
    expect(panel().style.getPropertyValue('--calc-panel-x')).toBe('100%');
    expect(panel().style.getPropertyValue('--calc-panel-width')).toBe('var(--tool-panel-width)');
    expect(button(calculatorText.dockPanel)).toBeUndefined();
    expect(button(calculatorText.movePanel)).toBeDefined();
    // Nothing was kept: with room again it docks where it was.
    act(() => { render(h(Host, { crowded: false }), host); });
    expect([panel().dataset.placement, docked]).toEqual(['docked', true]);
    // Moved while crowded, it keeps the box it was moved to, and offers Dock once there is room.
    act(() => { render(h(Host, { crowded: true }), host); });
    keydown(button(calculatorText.movePanel), 'ArrowLeft');
    act(() => { render(h(Host, { crowded: false }), host); });
    expect([panel().dataset.placement, docked]).toEqual(['floating', false]);
    expect(button(calculatorText.dockPanel)).toBeDefined();
    // Narrowed again with focus on Dock: Dock goes, and focus moves to Move calculator, not to the page.
    act(() => { button(calculatorText.dockPanel)!.focus(); });
    act(() => { render(h(Host, { crowded: true }), host); });
    expect(button(calculatorText.dockPanel)).toBeUndefined();
    expect(document.activeElement).toBe(button(calculatorText.movePanel));
    // Focus elsewhere in the panel stays where it is.
    act(() => { render(h(Host, { crowded: false }), host); });
    act(() => { button(calculatorText.closeCalculator)!.focus(); });
    act(() => { render(h(Host, { crowded: true }), host); });
    expect(document.activeElement).toBe(button(calculatorText.closeCalculator));
    // Dock itself still hands focus to Move calculator once the panel is docked.
    act(() => { render(h(Host, { crowded: false }), host); });
    act(() => { button(calculatorText.dockPanel)!.click(); });
    expect([panel().dataset.placement, docked]).toEqual(['docked', true]);
    expect(document.activeElement).toBe(button(calculatorText.movePanel));
  });

  it('a workspace on its own keeps its toolbar mode switch (#347)', () => {
    const store = new CalculatorStore({ modes: ['scientific', 'graphing'] });
    act(() => { render(h(CalculatorWorkspace, { store, id: 'w' }), host); });
    expect(Array.from(host.querySelectorAll<HTMLInputElement>('.Calc__toolbar input[name="w-mode"]')).map(radio => radio.value)).toEqual(['scientific', 'graphing']);
    act(() => { render(h(CalculatorWorkspace, { store, id: 'w', modeSwitch: false }), host); });
    expect($('.Calc__toolbar input[name="w-mode"]')).toBeNull();
  });

  it('keypad caret keys from the keyboard move the field\'s own caret, keep focus on the key and say where it is', () => {
    mount();
    type(field(1), '23');
    const left = keyButton('left');
    activate(left);
    expect(document.activeElement).toBe(left);
    expect([field(1).selectionStart, field(1).selectionEnd]).toEqual([1, 1]);
    expect(status()).toBe(ct('announceCaret', { number: 1, position: 1, length: 2 }));
    activate(left);
    expect(status()).toBe(ct('announceCaretStart', { number: 1 }));
    activate(keyButton('right'));
    activate(keyButton('plus'));
    expect(field(1).value).toBe('2+3');
    // New text resets a field's selection; the caret is put back after the inserted key.
    expect([field(1).selectionStart, field(1).selectionEnd]).toEqual([2, 2]);
    expect(status()).toBe(ct('announceTyped', { number: 1, text: '2+3' }));
    activate(keyButton('right'));
    expect(status()).toBe(ct('announceCaretEnd', { number: 1 }));
    activate(keyButton('left'));
    // Focus coming back to the field keeps the caret where the keys left it.
    act(() => { field(1).focus(); });
    expect([field(1).selectionStart, field(1).selectionEnd]).toEqual([2, 2]);
    activate(keyButton('digit-4'));
    expect(field(1).value).toBe('2+43');
  });

  it('keypad Backspace from the keyboard at the start of a field says there is nothing to delete', () => {
    mount();
    type(field(1), '23');
    activate(keyButton('left'));
    activate(keyButton('left'));
    expect(status()).toBe(ct('announceCaretStart', { number: 1 }));
    activate(keyButton('backspace'));
    expect(field(1).value).toBe('23');
    expect(status()).toBe(calculatorText.announceNothingToDelete);
    // An empty field has nothing to delete either.
    type(field(1), '');
    activate(keyButton('backspace'));
    expect(field(1).value).toBe('');
    expect(status()).toBe(calculatorText.announceNothingToDelete);
  });

  it('Clear history moves focus to the History disclosure and says the history is cleared', () => {
    mount();
    type(field(1), '6*7');
    keydown(field(1), 'Enter');
    channels.deliver();
    const disclosure = button(calculatorText.historyCountOne);
    activate(disclosure);
    const clear = button(calculatorText.historyClear);
    activate(clear);
    expect(clear.isConnected).toBe(false);
    expect(document.activeElement).toBe(disclosure);
    expect(disclosure.getAttribute('aria-label')).toBe(ct('historyCount', { count: 0 }));
    expect(status()).toBe(calculatorText.announceHistoryCleared);
  });
});

describe('the workspace graph (#349, G5)', () => {
  /** Delivers held slices until none is left, the jobs that start after a render included (the points after the drawing). */
  const settle = () => { while (channels.queued) channels.deliver(); };
  const points = () => Array.from(host.querySelectorAll('.Calc__graph [role="option"]')).map(option => option.textContent);

  it('draws the store\'s rows in its angle unit, lists their points, and saves its view in the store across a reopening', () => {
    const saved: CalculatorState[] = [];
    const store = new CalculatorStore({ modes: ['graphing'], onChange: state => { saved.push(state); } });
    store.edit('e1', 'sin(x)');
    act(() => { render(h(CalculatorWorkspace, { store, id: 'w' }), host); });
    settle();
    // Radians: sin(x) is zero at -3 pi to 3 pi in the default view.
    expect(points().filter(text => text!.startsWith('Root'))).toHaveLength(7);
    act(() => { store.setAngle('degrees'); });
    settle();
    // Degrees: only x = 0 is a root between -10 and 10, and there is no turn.
    expect(points()).toEqual(['Root of y1(0, 0)']);

    act(() => { button(graphText.zoomIn).click(); });
    const zoomed = store.state.viewport as { xMin: number; xMax: number; yMin: number; yMax: number };
    for (const [bound, value] of Object.entries({ xMin: -20 / 3, xMax: 20 / 3, yMin: -20 / 3, yMax: 20 / 3 })) {
      expect(zoomed[bound as keyof typeof zoomed]).toBeCloseTo(value, 9);
    }
    expect(saved[saved.length - 1]!.viewport).toEqual(zoomed);
    expect(store.canUndo).toBe(true);
    // Undo takes back the angle unit, not the view.
    act(() => { store.undo(); });
    expect(store.state.angle).toBe('radians');
    expect(store.state.viewport).toEqual(zoomed);

    // Closed and opened again: the same view, read back from the store.
    act(() => render(null, host));
    act(() => { render(h(CalculatorWorkspace, { store, id: 'w' }), host); });
    settle();
    expect($('.Graph__view')!.textContent).toContain('x from -6.66667 to 6.66667');
    expect(points().filter(text => text!.startsWith('Root'))).toHaveLength(5);
  });

  it('says a row in x is graphed, by the graph\'s name for it, in graphing mode only; a real problem is still a problem', () => {
    const store = new CalculatorStore({ modes: ['scientific', 'graphing'] });
    act(() => { render(h(CalculatorWorkspace, { store, id: 'w' }), host); });
    type(field(1), 'x^2-2');
    keydown(field(1), 'Enter');
    type(field(2), 'x+q');
    settle();
    // Scientific: x has no value.
    expect(row(1).dataset.state).toBe('error');
    expect(field(1).getAttribute('aria-invalid')).toBe('true');
    act(() => { store.setMode('graphing'); });
    settle();
    expect(row(1).dataset.state).toBe('value');
    expect(result(1).textContent).toBe(ct('resultGraphed', { name: 'y1' }));
    expect(field(1).hasAttribute('aria-invalid')).toBe(false);
    expect(row(1).querySelector('.CalcRow__problem')).toBeNull();
    // q is unknown to the graph too: still a problem, and the only one counted.
    expect(row(2).dataset.state).toBe('error');
    expect($('.Calc')!.dataset.failures).toBe('1');
    // Enter on it says it is graphed, and records nothing in the history.
    keydown(field(1), 'Enter');
    settle();
    expect($('.Calc > [role="status"]')!.textContent).toBe(ct('announceValue', { number: 1, result: ct('resultGraphed', { name: 'y1' }) }));
    expect(store.history).toEqual([]);
  });

  it('is not drawn in scientific mode', () => {
    const store = new CalculatorStore({ modes: ['scientific', 'graphing'] });
    act(() => { render(h(CalculatorWorkspace, { store, id: 'w' }), host); });
    expect($('.Calc__graph')).toBeNull();
    act(() => { store.setMode('graphing'); });
    expect($('.Calc__graph .Graph')).not.toBeNull();
  });
});
