import type { ComponentChildren, Ref } from 'preact';
import { Icon } from './Icon';

/** Keys that move focus inside the choice group, and the keys that choose the focused choice (DEC-33). */
export type GroupKey = 'ArrowDown' | 'ArrowRight' | 'ArrowUp' | 'ArrowLeft' | 'Home' | 'End';
const MOVES: Record<GroupKey, (index: number, count: number) => number> = {
  ArrowDown: (index, count) => (index + 1) % count,
  ArrowRight: (index, count) => (index + 1) % count,
  ArrowUp: (index, count) => (index - 1 + count) % count,
  ArrowLeft: (index, count) => (index - 1 + count) % count,
  Home: () => 0,
  End: (_, count) => count - 1,
};

/**
 * Where a key moves focus in the choice group, wrapping at either end, or null when the key does not move it. Moving
 * never changes the answer: Space or Enter chooses, so reading the choices with the arrow keys cannot change a
 * stored answer by accident.
 */
export function moveFocus(key: string, index: number, count: number): number | null {
  return Object.prototype.hasOwnProperty.call(MOVES, key) ? MOVES[key as GroupKey](index, count) : null;
}

/** Space and Enter choose the focused choice; a second press on the selected choice clears it (DEC-33). */
export const isChooseKey = (event: Pick<KeyboardEvent, 'key' | 'code'>): boolean =>
  event.key === ' ' || event.key === 'Enter' || event.code === 'Space' || event.code === 'Enter' || event.code === 'NumpadEnter';

/** The key a handler reads: by name, or by physical code where an engine reports Unidentified (ADR 0002 section 5). */
const keyName = (event: KeyboardEvent) => (event.key === 'Unidentified' ? event.code : event.key);

/** A key pressed on the choice at `index` of `count`: arrows, Home and End move focus, Space and Enter choose. */
export function onChoiceKey(event: KeyboardEvent, index: number, count: number, focusChoice: (index: number) => void, choose?: () => void): void {
  // A nested scrolling table owns its own navigation keys.
  if (event.target !== event.currentTarget) return;
  if (event.altKey || event.ctrlKey || event.metaKey) return;
  const target = moveFocus(keyName(event), index, count);
  if (target !== null) {
    event.preventDefault();
    focusChoice(target);
  } else if (isChooseKey(event) && !event.shiftKey) {
    // Space would scroll the band and Enter could repeat: both only choose, once per press.
    event.preventDefault();
    if (!event.repeat) choose?.();
  }
}

export interface ChoiceBoxProps {
  /** Prefix of the class names: `Choice` in the exam (UI-CHOICE-01), `TrainerChoice` in the Trainer. */
  block: string;
  /** Unique on the page: the prefix of the badge's and the content's ids, which together name the radio. */
  scope: string;
  option: string;
  badge: ComponentChildren;
  checked: boolean;
  struck?: boolean;
  /** The id of words that belong to the name, between the badge and the content: the Trainer says "Struck out" there. */
  state?: string;
  describedBy?: string;
  tabIndex: number;
  boxRef?: Ref<HTMLDivElement>;
  onFocus?: () => void;
  onKeyDown: (event: KeyboardEvent) => void;
  onClick: (event: MouseEvent) => void;
  content: ComponentChildren;
}

/** One answer choice: a radio named by its badge and then its content. Its group is a `radiogroup` of the caller's. */
export function choiceBox({ block, scope, option, badge, checked, struck = false, state, describedBy, tabIndex, boxRef, onFocus, onKeyDown, onClick, content }: ChoiceBoxProps) {
  return <div ref={boxRef} class={`${block}${checked ? ` ${block}--selected` : ''}${struck ? ` ${block}--eliminated` : ''}`} role="radio" aria-checked={checked}
    aria-labelledby={state ? `${scope}--letter ${state} ${scope}--text` : `${scope}--letter ${scope}--text`} aria-describedby={describedBy} tabIndex={tabIndex} data-option={option}
    onFocus={onFocus} onKeyDown={onKeyDown} onClick={onClick}>
    <span class={`${block}__badge`} id={`${scope}--letter`}>{badge}</span>
    <div class={`${block}__text`} id={`${scope}--text`}>{content}</div>
  </div>;
}

/**
 * A row's outer control while elimination mode is on (UI-CHOICE-09, UI-ELM-02, UI-ELM-03): our strike icon button on a
 * choice that stands, the bold underlined text Undo on a struck one. It is its own Tab stop and Enter or Space activates
 * it alone, never the choice beside it (DEC-12). It is one button in both states, so focus stays on it when a press
 * swaps the state, and its name says which choice it acts on. The exam and the Trainer (#714) each give it their own
 * words: its name on a choice that stands (`strike`) and on a struck one (`restore`), and what a struck one shows (`undo`).
 */
export function ChoiceControl<Option extends string>({ option, struck, strike, restore, undo, onEliminate }: {
  option: Option; struck: boolean; strike: string; restore: string; undo: string; onEliminate: (option: Option, eliminated: boolean) => void;
}) {
  return <button type="button" data-control={option}
    class={struck ? 'TextButton TextButton--underlined ChoiceControl ChoiceControl--undo' : 'IconButton IconButton--plain IconButton--choice ChoiceControl'}
    aria-label={struck ? restore : strike} onClick={() => onEliminate(option, !struck)}>
    {struck ? <span class="TextButton__label">{undo}</span> : <Icon icon="strike" class="IconButton__icon" />}
  </button>;
}
