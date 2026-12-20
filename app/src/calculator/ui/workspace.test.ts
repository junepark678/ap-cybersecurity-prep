// @vitest-environment jsdom
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { calculatorText, ct } from '../../text/calculator';
import type { CalculatorPolicy } from './state';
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

  /** Delivers the held messages, and every message they post in turn, until none is left. */
  deliver() {
    act(() => { while (this.held.length) this.held.shift()!(); });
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
const keydown = (element: Element, key: string) => act(() => {
  element.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true, cancelable: true }));
});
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
    // ...and the commit still answers 3+4 once they are shown.
    channels.deliver();
    expect(store.history.map(({ text, result: value }) => [text, value])).toEqual([['3+4', '= 7']]);
    expect(status()).toBe(ct('announceValue', { number: 1, result: '= 7' }));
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
