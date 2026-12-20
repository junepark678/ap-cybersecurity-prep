// @vitest-environment jsdom
import { h, render } from 'preact';
import { useState } from 'preact/hooks';
import { act } from 'preact/test-utils';
import { afterEach, describe, expect, it } from 'vitest';
import { choiceGestures } from '../../annotations';
import type { OptionId } from '../../engine';
import { full } from '../../testing/session-support';
import { ChoiceGroup, Choices, type ChoicesProps } from './Choices';

/**
 * The choice group binds each choice to the shared gesture rule (ADR 0005 section 5, #447), so a screen that draws it
 * needs no gesture code of its own. A small screen keeps the answer and the strikes as the engine would (DEC-33, DEC-35).
 */
const host = document.body.appendChild(document.createElement('div'));
let log: string[] = [];

interface ScreenProps { selected: OptionId | null; eliminated?: OptionId[]; readOnly?: boolean; at?: number; wrapped?: boolean }

/** The group as drawn bare, or (`wrapped`) through `Choices`, which forgets a gesture when its question goes. */
function Screen({ selected: initial, eliminated: struck = [], readOnly, at = 0, wrapped }: ScreenProps) {
  const [selected, setSelected] = useState<OptionId | null>(initial);
  const [eliminated, setEliminated] = useState<OptionId[]>(struck);
  const props: ChoicesProps = {
    question: full.pack.section1.questions[at], exam: full.pack.exam, selected, eliminated, eliminatorMode: true, readOnly,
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
  };
  return wrapped ? h(Choices, props) : h(ChoiceGroup, { ...props, stop: 0, focusChoice: () => {}, onFocusChoice: () => {}, onLeave: () => {} });
}

const draw = (props: ScreenProps) => act(() => { render(h(Screen, props), host); });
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
const key = (target: Element, name: string) =>
  act(() => { target.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, cancelable: true, key: name })); });
const control = (letter: string) => host.querySelector<HTMLElement>(`.ChoiceControl[data-control="${letter}"]`)!;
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

  it.each([['Enter'], [' ']])('keeps the answer %j gives while a selecting press is held (R24)', name => {
    draw({ selected: 'C', eliminated: ['B'] });
    pointer('pointerdown', choice('B'));
    selectWord('B');
    key(choice('B'), name);
    expect(state(), 'the key restores and selects B (DEC-35)').toEqual({ checked: ['B'], struck: [] });
    pointer('pointerup', choice('B'));
    click(choice('B'), 1);
    expect(state()).toEqual({ checked: ['B'], struck: [] });
    expect(log).toEqual(['choose B']);
  });

  it('keeps a strike made from the keyboard between the clicks of a double click', () => {
    draw({ selected: 'C', eliminated: ['B'] });
    step(choice('B'), 1);
    // Enter or Space on a button sends it a click with no count.
    click(control('A'), 0);
    step(choice('B'), 2, () => selectWord('B'));
    expect(state()).toEqual({ checked: ['B'], struck: ['A'] });
    expect(log).toEqual(['choose B', 'strike A']);
  });

  it('forgets an unfinished gesture when the choices go away or show another question (R26)', () => {
    draw({ selected: 'C', eliminated: ['B'], wrapped: true });
    step(choice('B'), 1);
    expect(choiceGestures.pending(), 'the gesture waits for a second click').toBe(true);
    act(() => { render(null, host); });
    expect(choiceGestures.pending(), 'nothing holds the choices that went').toBe(false);
    // The same elements drawing the next question: a second click counted with the first is a gesture of its own.
    draw({ selected: 'C', eliminated: ['B'], wrapped: true });
    step(choice('B'), 1);
    log = [];
    draw({ selected: 'C', eliminated: ['B'], wrapped: true, at: 1 });
    expect(choiceGestures.pending()).toBe(false);
    step(choice('B'), 2, () => selectWord('B'));
    expect(log, 'nothing from the last question is put back').toEqual([]);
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
