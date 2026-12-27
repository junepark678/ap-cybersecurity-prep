import type { ComponentChildren, Ref } from 'preact';
import { useLayoutEffect, useRef } from 'preact/hooks';
import { useRadioFocus } from '../../../components/focus';
import { fill, trainerText } from '../../../text/trainer';
import { startText } from '../../../text/trainer-start';
import type { LearnerState, OpenSet, TrainerIndex } from '../../../trainer/types';
import { Button, Page } from '../layout';
import { ChoiceButton, NextSwitch } from '../next/NextBar';
import { EVERYTHING, type Choice } from './choice';
import { emptyWords, leadWords, outlook, resumeWords, SET_MINUTES, startWords, type ActionWords } from './plan';
import './Start.css';

export interface StartScreenProps {
  state: LearnerState;
  index: TrainerIndex;
  /** The set to continue, as the set controller gives it, or null. Undefined for the moment until it has. */
  open: OpenSet | null | undefined;
  now: number;
  /** The set length to offer, in minutes: the remembered one. */
  minutes: number;
  /** What a set is made of, its words, and the way to the page that changes it. Without the last there is nothing to choose. */
  choice?: Choice;
  choiceWords?: string;
  onChoose?: () => void;
  /** Next up, which is off while this page shows. `switched`: it was switched off just now, so it keeps the focus. Without `onSwitch` there is no switch. */
  switched?: boolean;
  onSwitch?: () => void;
  notice?: ComponentChildren;
  /** Continue has been tapped and its set is not on screen yet. */
  resuming?: boolean;
  onMinutes(minutes: number): void;
  onStart(): void;
  onContinue(): void;
  onSettings(): void;
}

const LISTED = 5;
/** The switch of Next up, in the row of the heading. */
export const switchHead = (on: boolean, onSwitch: (on: boolean) => void, move?: Ref<HTMLInputElement>) => ({
  trailing: <NextSwitch on={on} switchRef={move} onChange={onSwitch} />,
});
const LENGTH_GROUP = 'trainer-set-length';

/** A button and, beside it, what it will ask. The button's name says both. */
export function SetButton({ words, main = false, idle, onClick }: { words: ActionWords; main?: boolean; idle?: boolean; onClick: () => void }) {
  return <>
    <button type="button" class={`TrainerButton TrainerButton--${main ? 'primary' : 'quiet'}`} aria-label={words.name} aria-disabled={idle || undefined} onClick={idle ? undefined : onClick}>{words.action}</button>
    <span class="SetRow__holds" aria-hidden="true">{words.holds}</span>
  </>;
}

/** The lengths before the button that will use the chosen one: a row of numbers, and "min" once after them. */
export function SetLengths({ values, minutes, onMinutes, label }: { values: readonly number[]; minutes: number; onMinutes: (minutes: number) => void; label: string }) {
  const radios = useRadioFocus();
  return <fieldset class="SetLengths" {...radios}>
    <legend>{label}</legend>
    <span class="SetLengths__row">{values.map(value => <label key={value} class="SetLengths__option">
      <input type="radio" name={LENGTH_GROUP} value={value} checked={value === minutes} aria-label={fill(startText.minutes, { minutes: value })} onChange={() => onMinutes(value)} />
      <span aria-hidden="true">{value}</span>
    </label>)}</span>
    <span aria-hidden="true">{startText.unit}</span>
  </fieldset>;
}

/** Start: one tap begins a set of the remembered length, or goes on with the interrupted one. */
export function StartScreen({ state, index, open, now, minutes, choice = EVERYTHING, choiceWords = '', onChoose, switched, onSwitch, notice, resuming, onMinutes, onStart, onContinue, onSettings }: StartScreenProps) {
  const view = outlook(state, index, now, choice);
  const start = startWords(view, minutes);
  const lead = start ? leadWords(view, now) : emptyWords(state, index);
  const rows = [...view.due.map(skill => ({ skill, state: startText.rowDue })), ...view.weak.map(skill => ({ skill, state: startText.rowWeak }))];

  const move = useRef<HTMLInputElement>(null);
  useLayoutEffect(() => { if (switched) move.current?.focus({ preventScroll: true }); }, []);

  const head = onSwitch ? switchHead(false, onSwitch, move) : {};
  // Nothing to tap yet: Continue would come up where Start had just been.
  if (open === undefined) return <Page title={trainerText.area} class="TrainerStart" {...head} notice={notice} />;
  const words = open ? resumeWords(open, index) : null, both = view.due.length > 0 && view.weak.length > 0;
  return <Page title={trainerText.area} class="TrainerStart" {...head} notice={notice}>
    {words ? <div class="SetRow" aria-busy={resuming}>
      <SetButton main words={resuming ? { ...words, action: startText.resuming } : words} onClick={onContinue} />
    </div> : null}
    {start ? <div class="SetRow">
      {onChoose ? <ChoiceButton words={choiceWords} onOpen={onChoose} /> : null}
      <SetLengths values={SET_MINUTES} minutes={minutes} onMinutes={onMinutes} label={startText.length} />
      <SetButton main={!open} words={start} onClick={onStart} />
    </div> : null}
    {lead ? <p>{lead}</p> : null}
    {start ? null : <Button variant={open ? 'quiet' : 'primary'} onClick={onSettings}>{startText.openSettings}</Button>}
    {rows.length ? <section aria-labelledby="trainer-start-skills">
      <h2 id="trainer-start-skills">{both ? startText.dueAndWeak : view.due.length ? startText.rowDue : startText.rowWeak}</h2>
      <ul class="TrainerList">
        {rows.slice(0, LISTED).map(row => <li key={row.skill.id}><span>{row.skill.title}</span>{both ? <span class="TrainerList__state">{row.state}</span> : null}</li>)}
      </ul>
      {rows.length > LISTED ? <p class="TrainerStart__more">{fill(startText.more, { count: rows.length - LISTED })}</p> : null}
    </section> : null}
  </Page>;
}
