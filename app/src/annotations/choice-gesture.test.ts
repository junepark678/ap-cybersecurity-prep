// @vitest-environment jsdom
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { createChoiceGestures, watchSelectingPress, type ChoiceContext, type ChoiceGestures } from './choice-gesture';

/**
 * The gesture rule of ADR 0005 section 5 as a state machine (#447). jsdom does not select text itself, so each test
 * moves the document selection where the browser would: at a press (a word or line for a double or triple click, an
 * extension for a Shift-click) or during a drag.
 */
const host = document.body.appendChild(document.createElement('div'));
let gestures: ChoiceGestures;
let detach: () => void;
/** The store's answer, which the bindings read at once: a click that chooses toggles it (DEC-33). */
let answer: string | null;
/** Where the answer lives: the attempt, the item the choices show, and whether the window owns the attempt. */
let context: ChoiceContext;
type State = ChoiceContext & { answer: string | null };
/** A binding as a choice component makes it, for the item `item` in the current attempt and ownership. */
const binding = (item = 'q1') => ({
  question: item,
  state: (): State => ({ ...context, item, answer }),
  restore: (before: State) => { log.push(`restore ${before.answer}`); answer = before.answer; },
});
let log: string[];
let stem: Text;
let group: HTMLElement;
const choices: Record<string, HTMLElement> = {};

beforeEach(() => {
  gestures = createChoiceGestures({ attachOnBind: false });
  detach = gestures.attach(document);
  answer = 'C';
  context = { attempt: 'attempt-1', item: 'q1', readOnly: false };
  log = [];
  const paragraph = host.appendChild(document.createElement('p'));
  stem = paragraph.appendChild(document.createTextNode('Which word is right?'));
  group = host.appendChild(document.createElement('div'));
  for (const letter of ['A', 'B', 'C', 'D']) {
    const element = group.appendChild(document.createElement('div'));
    element.append(`Option ${letter} has words`);
    gestures.bind<State>(element, binding());
    element.addEventListener('click', event => {
      gestures.choose(event, () => {
        log.push(`choose ${letter}`);
        answer = answer === letter ? null : letter;
      });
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
    expect(log, 'a gesture whose first press selects has chosen nothing, so nothing is put back').toEqual([]);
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

  describe('whether a click on a saved highlight ends a press that selected (#452, review)', () => {
    const at = (x: number) => ({ clientX: x, clientY: 10 });
    const clickOn = (target: Element, detail = 1) => new MouseEvent('click', { bubbles: true, cancelable: true, detail });
    let presses: ReturnType<typeof watchSelectingPress>;
    // The highlight is all of D; presses elsewhere are not kept.
    beforeEach(() => {
      choices.D.setAttribute('data-highlight', '');
      presses = watchSelectingPress(document, '[data-highlight]');
    });
    afterEach(() => presses.detach());

    it('takes a drag that selected the highlighted words as a selection, and one click inside them, kept, as a click', () => {
      // The highlight is "Option D"; B is the answer.
      tap('B');
      expect(answer).toBe('B');
      // Drag across it: the selection now holds it, and the pointer moved.
      press(choices.D, at(10));
      pointer('pointermove', choices.D, at(40));
      select(textOf('D'), 0, textOf('D'), 8);
      release(choices.D);
      expect(presses.selecting(clickOn(choices.D))).toBe(true);
      // One click inside the selection, which it keeps: not a selection, so the highlight opens and nothing chooses.
      press(choices.D, at(20));
      release(choices.D);
      expect(presses.selecting(clickOn(choices.D))).toBe(false);
    });

    it('takes a drag over the same words again as a selection, by movement or a selection change, and no press as a click', () => {
      select(textOf('D'), 0, textOf('D'), 8);
      press(choices.D, at(10));
      pointer('pointermove', choices.D, at(11));
      release(choices.D);
      expect(presses.selecting(clickOn(choices.D))).toBe(true);
      press(choices.D, at(10));
      document.dispatchEvent(new Event('selectionchange'));
      release(choices.D);
      expect(presses.selecting(clickOn(choices.D))).toBe(true);
      // A change after the release is not the press's; a click with no count has no press of its own.
      press(choices.D, at(10));
      release(choices.D);
      document.dispatchEvent(new Event('selectionchange'));
      pointer('pointermove', choices.D, at(30));
      expect(presses.selecting(clickOn(choices.D))).toBe(false);
      press(choices.D, at(10));
      pointer('pointermove', choices.D, at(30));
      release(choices.D);
      expect(presses.selecting(clickOn(choices.D, 0))).toBe(false);
      // Nothing selected at the click: a click, however the press moved.
      press(choices.D, at(10));
      pointer('pointermove', choices.D, at(30));
      release(choices.D);
      document.getSelection()!.removeAllRanges();
      expect(presses.selecting(clickOn(choices.D))).toBe(false);
    });

    it('keeps no press that starts outside the highlight, and judges a press at its release', () => {
      select(textOf('D'), 0, textOf('D'), 8);
      press(choices.C, at(10));
      pointer('pointermove', choices.C, at(40));
      release(choices.C);
      expect(presses.selecting(clickOn(choices.D))).toBe(false);
      // Still held: not yet a selection. Released after moving: one.
      press(choices.D, at(10));
      pointer('pointermove', choices.D, at(40));
      expect(presses.selecting(clickOn(choices.D))).toBe(false);
      release(choices.D);
      expect(presses.selecting(clickOn(choices.D))).toBe(true);
      // A cancelled press is forgotten.
      press(choices.D, at(10));
      pointer('pointermove', choices.D, at(40));
      pointer('pointercancel', choices.D);
      release(choices.D);
      expect(presses.selecting(clickOn(choices.D))).toBe(false);
    });
  });

  describe('a drag over exactly the range already selected (#452)', () => {
    const at = (x: number, y = 10) => ({ clientX: x, clientY: y });
    /** Select the first word of B, then press there and release on the same spot, after `during`. */
    function again(during: () => void) {
      select(textOf('B'), 0, textOf('B'), 6);
      press(choices.B, at(10));
      during();
      release(choices.B);
      return click(choices.B, 1);
    }

    it('chooses nothing when the pointer moved while held, by any distance', () => {
      const event = again(() => pointer('pointermove', choices.B, at(11)));
      expect(answer).toBe('C');
      expect(event.defaultPrevented).toBe(true);
      expect(log).toEqual([]);
    });

    it('chooses nothing when the selection changed while held, even back to the same range', () => {
      again(() => document.dispatchEvent(new Event('selectionchange')));
      expect(answer).toBe('C');
      expect(log).toEqual([]);
    });

    it('still chooses on a stationary click that leaves that selection as it was', () => {
      again(() => pointer('pointermove', choices.B, at(10)));
      expect(answer).toBe('B');
      // A selection change or movement after the release is not the press's.
      select(textOf('A'), 0, textOf('A'), 6);
      press(choices.A, at(10));
      release(choices.A);
      pointer('pointermove', choices.A, at(30));
      document.dispatchEvent(new Event('selectionchange'));
      click(choices.A, 1);
      expect(answer).toBe('A');
      expect(log).toEqual(['choose B', 'choose A']);
    });

    it('still chooses on a moved click that leaves no text selected', () => {
      press(choices.D, at(10));
      pointer('pointermove', choices.D, at(12));
      document.dispatchEvent(new Event('selectionchange'));
      select(textOf('D'), 4);
      release(choices.D);
      click(choices.D, 1);
      expect(answer).toBe('D');
    });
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
    expect(log).toEqual([]);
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
    expect(log, 'C\'s gesture chose nothing before it selected').toEqual(['choose B']);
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
    // So with a press that selects nothing: the answer changed while it was held, so its click on B chooses nothing.
    press(choices.B);
    click(choices.A, 0);
    release(choices.B);
    const overtaken = click(choices.B, 1);
    expect(answer).toBe('A');
    expect(overtaken.defaultPrevented).toBe(true);
    expect(log).toEqual(['choose B', 'choose D', 'choose A']);
  });

  describe('a change the gesture did not make, from any source (R24, R25, R28, R29)', () => {
    /** Any other writer: a key on a choice, a shell shortcut, a script. The store changes and nothing tells the rule. */
    const change = (to: string | null) => {
      log.push(`change ${to}`);
      answer = to;
    };

    it('keeps an answer made while a selecting press is held (R24)', () => {
      press(choices.B);
      select(textOf('B'), 0, textOf('B'), 6);
      change('B');
      release(choices.B);
      const event = click(choices.B, 1);
      expect(answer).toBe('B');
      expect(event.defaultPrevented).toBe(true);
      // From no answer: Space mid-drag chooses D, and the release takes nothing back.
      answer = null;
      press(choices.D);
      select(textOf('D'), 0, textOf('D'), 6);
      change('D');
      release(group);
      click(group, 1);
      expect(answer).toBe('D');
      expect(log).toEqual(['change B', 'change D']);
    });

    it('keeps an answer made between the clicks of a double click, and the gesture chooses nothing more (R28)', () => {
      tap('B', 1);
      change('A');
      tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
      expect(answer).toBe('A');
      tap('B', 3, () => select(textOf('B'), 0, textOf('B'), textOf('B').length));
      expect(answer).toBe('A');
      expect(log).toEqual(['choose B', 'change A']);
    });

    it('keeps an activation with no count made between the presses of a gesture (R25)', () => {
      tap('B', 1);
      click(choices.A, 0);
      expect(answer).toBe('A');
      tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
      expect(answer).toBe('A');
      expect(log).toEqual(['choose B', 'choose A']);
    });

    it('keeps one made during the second press, and the third click chooses nothing either (R25)', () => {
      tap('B', 1);
      press(choices.B);
      select(textOf('B'), 7, textOf('B'), 10);
      click(choices.A, 0);
      release(choices.B);
      const second = click(choices.B, 2);
      tap('B', 3, () => select(textOf('B'), 0, textOf('B'), textOf('B').length));
      expect(answer).toBe('A');
      expect(second.defaultPrevented).toBe(true);
      expect(log).toEqual(['choose B', 'choose A']);
    });

    it('lets no later click of a superseded gesture choose, even one that selects nothing', () => {
      tap('B', 1);
      click(choices.A, 0);
      const second = tap('B', 2);
      expect(answer).toBe('A');
      expect(second.defaultPrevented).toBe(true);
      expect(log).toEqual(['choose B', 'choose A']);
    });

    it('keeps a script\'s click made inside the gesture\'s own click (R29)', () => {
      // A listener further along the first click's path clicks B again, synchronously, which clears it (DEC-33).
      group.addEventListener('click', event => { if (event.detail) click(choices.B, 0); }, { once: true });
      tap('B', 1);
      expect(answer).toBeNull();
      tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
      expect(answer).toBeNull();
      expect(log).toEqual(['choose B', 'choose B']);
    });

    it('still puts back after an activation that changed no answer (R30)', () => {
      const button = host.appendChild(document.createElement('button'));
      tap('B', 1);
      click(button, 0);
      tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
      expect(answer).toBe('C');
      expect(log).toEqual(['choose B', 'restore C']);
    });

    it('puts back when another writer left the same answer the gesture had made (the accepted ABA case)', () => {
      tap('B', 1);
      change('A');
      change('B');
      tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
      expect(answer).toBe('C');
      expect(log).toEqual(['choose B', 'change A', 'change B', 'restore C']);
    });
  });

  describe('the click a label hands to its own radio', () => {
    let label: HTMLLabelElement;
    let radio: HTMLInputElement;
    beforeEach(() => {
      // A label around a native radio, as in the formula lab. jsdom hands the click on (with the click's count, as
      // Chromium does; WebKit sends `detail` 0, which the rule treats the same).
      label = group.appendChild(document.createElement('label'));
      radio = label.appendChild(document.createElement('input'));
      radio.type = 'radio';
      label.append('Option E has words');
      gestures.bind<State>(label, binding());
      radio.addEventListener('click', event => { gestures.choose(event, () => { log.push('check E'); answer = 'E'; }); });
    });
    const words = () => label.lastChild as Text;
    function tapLabel(detail: number, during?: () => void) {
      press(label);
      during?.();
      release(label);
      return click(words(), detail);
    }

    it('is the same activation as the click on the label, so a double click that selects still puts back the answer', () => {
      tapLabel(1);
      expect(answer).toBe('E');
      const second = tapLabel(2, () => select(words(), 7, words(), 10));
      expect(answer).toBe('C');
      expect(second.defaultPrevented, 'the refused click is not handed on').toBe(true);
      expect(log).toEqual(['check E', 'restore C']);
    });

    it('is the only such click: a script choosing another answer inside it is a change of its own (R29)', () => {
      radio.addEventListener('click', () => { click(choices.A, 0); }, { once: true });
      tapLabel(1);
      expect(answer).toBe('A');
      tapLabel(2, () => select(words(), 7, words(), 10));
      expect(answer).toBe('A');
      expect(log).toEqual(['check E', 'choose A']);
    });
  });

  describe('a change of context between a press and its click (R33, R34, R35)', () => {
    it.each<[string, boolean, () => void]>([
      ['another attempt drawn in the same choices', false, () => { context = { ...context, attempt: 'attempt-2' }; answer = null; }],
      ['another item drawn in the same choices', false, () => {
        for (const element of Object.values(choices)) gestures.bind<State>(element, binding('q2'));
        answer = null;
      }],
      ['the window losing the attempt to another', false, () => { context = { ...context, readOnly: true }; }],
      ['the window taking the attempt back', true, () => { context = { ...context, readOnly: false }; }],
    ])('supersedes the gesture on %s: its click chooses nothing and puts nothing back', (_, readOnly, change) => {
      context = { ...context, readOnly };
      press(choices.B);
      change();
      const before = answer;
      release(choices.B);
      const event = click(choices.B, 1);
      expect(answer).toBe(before);
      expect(log).toEqual([]);
      expect(event.defaultPrevented, 'a native label inside would not activate').toBe(true);
      // The next press is a gesture of its own, in the context it finds.
      tap('B');
      expect(log).toEqual(['choose B']);
    });

    it('puts nothing back into another attempt when a double click\'s second press selects after the switch', () => {
      tap('B', 1);
      expect(answer).toBe('B');
      // The other attempt, drawn in the same choices, answers D.
      context = { ...context, attempt: 'attempt-2' };
      answer = 'D';
      tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
      expect(answer, 'C from the first attempt is not put back here').toBe('D');
      expect(log).toEqual(['choose B']);
    });

    it('refuses the click that ends a press its question forgot, wherever the choices now are (R34)', () => {
      press(choices.B);
      // The choices are drawn again for the next question, and the component forgets the last one's gesture.
      for (const element of Object.values(choices)) gestures.bind<State>(element, binding('q2'));
      gestures.forget('q1');
      answer = null;
      expect(gestures.pending(), 'nothing holds the forgotten choice').toBe(false);
      release(choices.B);
      const event = click(choices.B, 1);
      expect(answer).toBeNull();
      expect(event.defaultPrevented).toBe(true);
      expect(log).toEqual([]);
      // Only that click: the next press chooses, and so does a click with no count.
      tap('B');
      expect(answer).toBe('B');
      press(choices.D);
      gestures.forget('q2');
      press(choices.A);
      release(choices.A);
      click(choices.A, 1);
      expect(answer, 'a later press clears the forgotten one').toBe('A');
    });

    it('lets a click with no count through after a forgotten press, and refuses only the press\'s own', () => {
      press(choices.B);
      gestures.forget('q1');
      click(choices.D, 0);
      expect(answer).toBe('D');
      release(choices.B);
      click(choices.B, 1);
      expect(answer).toBe('D');
      expect(log).toEqual(['choose D']);
    });
  });

  it('keeps nothing of a press outside every choice, and that press ends any gesture (R32)', () => {
    tap('B', 1);
    expect(gestures.pending()).toBe(true);
    press(stem.parentNode!);
    expect(gestures.pending(), 'no press and no gesture held').toBe(false);
    release(stem.parentNode!);
    click(stem.parentNode!, 1);
    tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
    expect(answer, 'the second press is a gesture of its own, with nothing to put back').toBe('B');
  });

  it('forgets the press and gesture of a question that has gone, and only that question\'s (R26)', () => {
    tap('B', 1);
    expect(gestures.pending(), 'the gesture waits for a second click').toBe(true);
    gestures.forget('q2');
    expect(gestures.pending()).toBe(true);
    gestures.forget('q1');
    expect(gestures.pending()).toBe(false);
    // The second press then starts a gesture of its own, which has chosen nothing to put back.
    tap('B', 2, () => select(textOf('B'), 7, textOf('B'), 10));
    expect(answer).toBe('B');
    press(choices.D);
    gestures.forget('q1');
    expect(gestures.pending(), 'a held press is dropped too').toBe(false);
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
