// @vitest-environment jsdom
import { h, render } from 'preact';
import { useState } from 'preact/hooks';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it } from 'vitest';
import { choiceGestures } from '../../annotations';
import type { OptionId } from '../../engine';
import { full } from '../../testing/session-support';
import { ChoiceGroup } from './Choices';

/**
 * The choice group binds each choice to the shared gesture rule (ADR 0005 section 5, #447), so a screen that draws it
 * needs no gesture code of its own. A small screen keeps the answer and the strikes as the engine would (DEC-33, DEC-35).
 */
const host = document.body.appendChild(document.createElement('div'));
const question = full.pack.section1.questions[0];
let log: string[] = [];

function Screen({ selected: initial, eliminated: struck = [], readOnly }: { selected: OptionId | null; eliminated?: OptionId[]; readOnly?: boolean }) {
  const [selected, setSelected] = useState<OptionId | null>(initial);
  const [eliminated, setEliminated] = useState<OptionId[]>(struck);
  return h(ChoiceGroup, {
    question, exam: full.pack.exam, selected, eliminated, eliminatorMode: true, readOnly, stop: 0,
    focusChoice: () => {}, onFocusChoice: () => {}, onLeave: () => {},
    // Commands apply in order, each to the state the one before left, as the engine applies them.
    onChoose: option => {
      log.push(`choose ${option}`);
      setSelected(current => (current === option ? null : option));
      setEliminated(current => current.filter(letter => letter !== option));
    },
    onEliminate: (option, on) => {
      log.push(`${on ? 'strike' : 'restore'} ${option}`);
      setEliminated(current => (on ? [...current, option] : current.filter(letter => letter !== option)));
      if (on) setSelected(current => (current === option ? null : current));
    },
  });
}

const draw = (props: Parameters<typeof Screen>[0]) => act(() => { render(h(Screen, props), host); });
afterEach(() => {
  act(() => { render(null, host); });
  document.getSelection()!.removeAllRanges();
  choiceGestures.reset();
  log = [];
});

const choice = (letter: string) => host.querySelector<HTMLElement>(`.Choice[data-option="${letter}"]`)!;
/** The first text of a choice's own words. */
const words = (letter: string) => {
  const walker = document.createTreeWalker(choice(letter).querySelector('.Choice__text')!, NodeFilter.SHOW_TEXT);
  return walker.nextNode() as Text;
};
const state = () => ({
  checked: [...host.querySelectorAll('.Choice[aria-checked="true"]')].map(element => element.getAttribute('data-option')),
  struck: [...host.querySelectorAll('.Choice--eliminated')].map(element => element.getAttribute('data-option')),
});
const pointer = (type: string, target: EventTarget) =>
  act(() => { target.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, button: 0, isPrimary: true })); });
const click = (target: EventTarget, detail: number) =>
  act(() => { target.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail })); });
/** One click of a gesture: the press, the selection the browser makes then, the release and its click. */
function step(press: Element, detail: number, select?: () => void, release: Element = press) {
  pointer('pointerdown', press);
  select?.();
  pointer('pointerup', release);
  click(release, detail);
}
const selectWord = (letter: string) => {
  const text = words(letter);
  document.getSelection()!.setBaseAndExtent(text, 0, text, Math.min(5, text.length));
};

describe('the choice group under the gesture rule', () => {
  it('puts back the answer and the strike after a double click that selects a word in a struck choice', () => {
    draw({ selected: 'C', eliminated: ['B'] });
    step(choice('B'), 1);
    expect(state(), 'the first click restores and selects B (DEC-35)').toEqual({ checked: ['B'], struck: [] });
    step(choice('B'), 2, () => selectWord('B'));
    expect(state()).toEqual({ checked: ['C'], struck: ['B'] });
    expect(log).toEqual(['choose B', 'choose C', 'strike B']);
  });

  it('puts them back when the second press is released outside the choice (R19)', () => {
    draw({ selected: 'C', eliminated: ['B'] });
    step(choice('B'), 1);
    step(choice('B'), 2, () => selectWord('B'), host.querySelector('.Choices')!);
    expect(state()).toEqual({ checked: ['C'], struck: ['B'] });
  });

  it('chooses nothing on a click that ends a selecting press, and chooses on a plain click', () => {
    draw({ selected: 'C', eliminated: ['B'] });
    step(choice('B'), 1, () => selectWord('B'));
    expect(state()).toEqual({ checked: ['C'], struck: ['B'] });
    document.getSelection()!.removeAllRanges();
    step(choice('D'), 1);
    expect(state()).toEqual({ checked: ['D'], struck: ['B'] });
    click(choice('A'), 0);
    expect(state(), 'assistive technology chooses (R22)').toEqual({ checked: ['A'], struck: ['B'] });
  });

  it('keeps a read-only group as it is under every gesture', () => {
    draw({ selected: 'C', readOnly: true });
    step(choice('B'), 1);
    step(choice('B'), 2, () => selectWord('B'), host.querySelector('.Choices')!);
    click(choice('D'), 0);
    expect(state()).toEqual({ checked: ['C'], struck: [] });
    expect(log).toEqual([]);
  });
});
