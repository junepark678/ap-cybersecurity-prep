// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { createChoiceGestures, type ChoiceGestures } from './choice-gesture';

/**
 * The gesture rule of ADR 0005 section 5 as a state machine (#447). jsdom does not select text itself, so each test
 * moves the document selection where the browser would: at a press (a word or line for a double or triple click, an
 * extension for a Shift-click) or during a drag.
 */
const host = document.body.appendChild(document.createElement('div'));
let gestures: ChoiceGestures;
let detach: () => void;
/** The screen's answer: a click that may choose toggles it (DEC-33). */
let answer: string | null;
let log: string[];
let stem: Text;
let group: HTMLElement;
const choices: Record<string, HTMLElement> = {};

beforeEach(() => {
  gestures = createChoiceGestures({ attachOnBind: false });
  detach = gestures.attach(document);
  answer = 'C';
  log = [];
  const paragraph = host.appendChild(document.createElement('p'));
  stem = paragraph.appendChild(document.createTextNode('Which word is right?'));
  group = host.appendChild(document.createElement('div'));
  for (const letter of ['A', 'B', 'C', 'D']) {
    const element = group.appendChild(document.createElement('div'));
    element.append(`Option ${letter} has words`);
    gestures.bind<string | null>(element, {
      state: () => answer,
      restore: before => { log.push(`restore ${before}`); answer = before; },
    });
    element.addEventListener('click', event => {
      if (!gestures.chooses(event)) return;
      log.push(`choose ${letter}`);
      answer = answer === letter ? null : letter;
    });
    choices[letter] = element;
  }
});
afterEach(() => {
  detach();
  document.getSelection()!.removeAllRanges();
  host.replaceChildren();
});

const textOf = (letter: string) => choices[letter].firstChild as Text;
const select = (from: Node, start: number, to: Node = from, end = start) => {
  document.getSelection()!.setBaseAndExtent(from, start, to, end);
};
const pointer = (type: string, target: EventTarget, init: PointerEventInit = {}) =>
  target.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, button: 0, isPrimary: true, ...init }));
const press = (target: EventTarget, init?: PointerEventInit) => pointer('pointerdown', target, init);
const release = (target: EventTarget) => pointer('pointerup', target);
/** The click that ends a release, where the browser sends it: the choice, or the common ancestor of press and release. */
function click(target: EventTarget, detail: number) {
  const event = new MouseEvent('click', { bubbles: true, cancelable: true, detail });
  target.dispatchEvent(event);
  return event;
}
/** A press and release on one spot, and its click; `during` moves the selection as the browser would at the press. */
function tap(letter: string, detail = 1, during?: () => void) {
  press(choices[letter]);
  during?.();
  release(choices[letter]);
  return click(choices[letter], detail);
}

describe('the choice gesture rule (ADR 0005 section 5)', () => {
  it('chooses at once on a plain click, and clears on a second plain click', () => {
    tap('B');
    expect(answer).toBe('B');
    tap('B');
    expect(answer).toBeNull();
    expect(log).toEqual(['choose B', 'choose B']);
  });

  it('chooses nothing when a press selects text in the choice, however short the drag (R20)', () => {
    // One character: a 1 px drag across a character's middle. No distance is measured.
    const event = tap('B', 1, () => select(textOf('B'), 3, textOf('B'), 4));
    expect(answer).toBe('C');
    expect(event.defaultPrevented, 'a native label inside would not activate').toBe(true);
    expect(log, 'nothing was chosen, so putting back changes nothing').toEqual(['restore C']);
  });

  it('chooses nothing when a Shift-click extends a selection into the choice (R20)', () => {
    select(stem, 0, stem, 5);
    tap('B', 1, () => select(stem, 0, textOf('B'), 6));
    expect(answer).toBe('C');
    expect(log).not.toContain('choose B');
    // An extension inside the choice is the same.
    select(textOf('B'), 0, textOf('B'), 3);
    tap('B', 1, () => select(textOf('B'), 0, textOf('B'), 12));
    expect(answer).toBe('C');
  });

  it('chooses when an earlier selection stays as it was, or the click collapses it', () => {
    // A selection in the stem that the click leaves alone.
    select(stem, 0, stem, 5);
    tap('B');
    expect(answer).toBe('B');
    // Text a drag left selected in the choice: a click inside it that collapses it chooses, as does one that keeps it.
    select(textOf('D'), 0, textOf('D'), 6);
    tap('D', 1, () => select(textOf('D'), 3));
    expect(answer).toBe('D');
    select(textOf('A'), 0, textOf('A'), 6);
    tap('A');
    expect(answer).toBe('A');
    expect(log).toEqual(['choose B', 'choose D', 'choose A']);
  });

  it('puts back the state from before a double click that selects a word, once, and a triple click chooses nothing more', () => {
    tap('B', 1);
    expect(answer).toBe('B');
    tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
    expect(answer, 'C, from before the first press').toBe('C');
    tap('B', 3, () => select(textOf('B'), 0, textOf('B'), textOf('B').length));
    expect(answer).toBe('C');
    expect(log).toEqual(['choose B', 'restore C']);
  });

  it('puts the state back when the second press is released outside the choice, on the gap or another element (R19)', () => {
    tap('B', 1);
    expect(answer).toBe('B');
    press(choices.B);
    select(textOf('B'), 7, textOf('B'), 10);
    // A drag into the gap below B: the release and its click land on the group, the common ancestor.
    release(group);
    const event = click(group, 2);
    expect(answer).toBe('C');
    expect(log).toEqual(['choose B', 'restore C']);
    expect(event.defaultPrevented, 'only a click inside the choice is cancelled').toBe(false);
    // The same in one click: a press on B dragged out of it, selecting text in it, chooses nothing.
    log = [];
    press(choices.B);
    select(textOf('B'), 0, stem, 4);
    release(host);
    click(host, 1);
    expect(answer).toBe('C');
    expect(log).toEqual(['restore C']);
  });

  it('treats a double click that selects nothing as two clicks', () => {
    tap('B', 1);
    tap('B', 2);
    expect(answer, 'chosen, then cleared (DEC-33)').toBeNull();
    expect(log).toEqual(['choose B', 'choose B']);
  });

  it('puts back the first press\'s state when only the third click of a triple click selects', () => {
    tap('B', 1);
    tap('B', 2);
    tap('B', 3, () => select(textOf('B'), 0, textOf('B'), textOf('B').length));
    expect(answer).toBe('C');
    expect(log).toEqual(['choose B', 'choose B', 'restore C']);
  });

  it('never puts back one choice\'s state for a gesture that selects in another', () => {
    tap('B', 1);
    // A second press counted with the first but landing on C, which selects there, is C's own gesture.
    tap('C', 2, () => select(textOf('C'), 7, textOf('C'), 10));
    expect(answer, 'B stays chosen').toBe('B');
    expect(log).toEqual(['choose B', 'restore B']);
  });

  it('ignores a press that began outside every choice, even one dragged into a choice', () => {
    press(stem.parentNode!);
    select(stem, 3, textOf('B'), 5);
    release(choices.B);
    click(host, 1);
    expect(answer).toBe('C');
    expect(log).toEqual([]);
  });

  it('always chooses on a click with no count, whatever pointer state is left over (R22)', () => {
    // A drag that selected text in B, released outside it: its click lands on the group and chooses nothing.
    press(choices.B);
    select(textOf('B'), 0, textOf('B'), 6);
    release(group);
    click(group, 1);
    expect(answer).toBe('C');
    // With that text still selected, assistive technology activates B.
    click(choices.B, 0);
    expect(answer).toBe('B');
    // An activation while a press that selects text is held chooses too. The press's own click, when its release
    // comes, neither chooses nor puts back the state from before the activation.
    press(choices.D);
    select(textOf('D'), 0, textOf('D'), 6);
    click(choices.D, 0);
    expect(answer).toBe('D');
    release(group);
    click(group, 1);
    expect(answer).toBe('D');
    // So with a press that selects nothing: its click on a choice is overtaken, and B is not chosen.
    press(choices.B);
    click(choices.A, 0);
    release(choices.B);
    const overtaken = click(choices.B, 1);
    expect(answer).toBe('A');
    expect(overtaken.defaultPrevented).toBe(true);
    expect(log).toEqual(['restore C', 'choose B', 'choose D', 'choose A']);
  });

  it('chooses on a counted click that no press began, such as a script\'s', () => {
    select(textOf('B'), 0, textOf('B'), 6);
    click(choices.B, 1);
    expect(answer).toBe('B');
  });

  it('ignores presses of other buttons and other pointers', () => {
    press(choices.B, { button: 2 });
    press(choices.B, { isPrimary: false });
    select(textOf('B'), 0, textOf('B'), 6);
    click(choices.B, 1);
    expect(answer, 'no press of the primary pointer began this click').toBe('B');
  });

  it.each([
    ['pointercancel', () => pointer('pointercancel', choices.B)],
    ['blur', () => document.defaultView!.dispatchEvent(new FocusEvent('blur'))],
    ['visibilitychange', () => document.dispatchEvent(new Event('visibilitychange'))],
  ])('forgets an abandoned press and gesture on %s', (_, abandon) => {
    // A press that selected text and was abandoned: a later click it would have refused chooses.
    press(choices.B);
    select(textOf('B'), 0, textOf('B'), 6);
    release(choices.B);
    abandon();
    click(choices.B, 1);
    expect(answer).toBe('B');
    // A double click abandoned between its clicks: the second press starts afresh, from B.
    abandon();
    tap('D', 1);
    abandon();
    tap('D', 2, () => select(textOf('D'), 7, textOf('D'), 10));
    expect(answer, 'not C, from before the abandoned first click').toBe('D');
  });

  it('keeps a blur inside the page from ending a press', () => {
    press(choices.B);
    choices.B.dispatchEvent(new FocusEvent('blur'));
    select(textOf('B'), 0, textOf('B'), 6);
    release(choices.B);
    click(choices.B, 1);
    expect(answer).toBe('C');
  });

  it('stops listening when detached', () => {
    detach();
    press(choices.B);
    select(textOf('B'), 0, textOf('B'), 6);
    release(choices.B);
    click(choices.B, 1);
    expect(answer, 'nothing refuses the click').toBe('B');
    detach = gestures.attach(document);
  });
});
