import type { ComponentChildren, Ref } from 'preact';
import { useLayoutEffect, useRef } from 'preact/hooks';
import { useRadioFocus } from '../../../components/focus';
import { classes } from '../../../components/state';
import { fill, trainerText } from '../../../text/trainer';
import { nextText } from '../../../text/trainer-next';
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
const ABOUT = 'next-up-about';
/** The switch of Next up in the row of the heading, and under it what it does while it is off. */
export const switchHead = (on: boolean, onSwitch: (on: boolean) => void, move?: Ref<HTMLInputElement>) => ({
  trailing: <NextSwitch on={on} switchRef={move} about={on ? undefined : ABOUT} onChange={onSwitch} />,
  under: on ? null : <p class="TrainerStart__about" id={ABOUT}>{nextText.about}</p>,
});
const LENGTH_GROUP = 'trainer-set-length';

export function SetButton({ words, onClick }: { words: ActionWords; onClick: () => void }) {
  return <button type="button" class="SetButton" aria-label={words.name} onClick={onClick}>
    <span class="SetButton__action">{words.action}</span>
    <span class="SetButton__holds">{words.holds}</span>
  </button>;
}

/** The lengths under the button that will use the chosen one. */
export function SetLengths({ values, minutes, onMinutes, label }: { values: readonly number[]; minutes: number; onMinutes: (minutes: number) => void; label: string }) {
  const radios = useRadioFocus();
  return <fieldset class="SetLengths" {...radios}>
    <legend>{label}</legend>
    {values.map(value => <label key={value} class="SetLengths__option">
      <input type="radio" name={LENGTH_GROUP} value={value} checked={value === minutes} onChange={() => onMinutes(value)} />
      <span>{fill(startText.minutes, { minutes: value })}</span>
    </label>)}
  </fieldset>;
}

/** Start: one tap begins a set of the remembered length, or goes on with the interrupted one. */
export function StartScreen({ state, index, open, now, minutes, choice = EVERYTHING, choiceWords = '', onChoose, switched, onSwitch, notice, resuming, onMinutes, onStart, onContinue, onSettings }: StartScreenProps) {
  const view = outlook(state, index, now, choice);
  const start = startWords(view, minutes);
  const lead = start ? leadWords(view, now, choice) : emptyWords(state, index);
  const rows = [...view.due.map(skill => ({ skill, state: startText.rowDue })), ...view.weak.map(skill => ({ skill, state: startText.rowWeak }))];

  const move = useRef<HTMLInputElement>(null);
  useLayoutEffect(() => { if (switched) move.current?.focus({ preventScroll: true }); }, []);

  const head = onSwitch ? switchHead(false, onSwitch, move) : {};
  // Nothing to tap yet: Continue would come up where Start had just been.
  if (open === undefined) return <Page title={trainerText.area} class="TrainerStart" {...head} notice={notice} />;
  return <Page title={trainerText.area} class="TrainerStart" {...head} notice={notice} action={<>
    {open ? <div class="SetBlock SetBlock--main" aria-busy={resuming}>
      <SetButton words={resuming ? { ...resumeWords(open, index), action: startText.resuming } : resumeWords(open, index)} onClick={onContinue} />
    </div> : null}
    {start ? <div class={classes('SetBlock', !open && 'SetBlock--main')}>
      {onChoose ? <ChoiceButton words={choiceWords} onOpen={onChoose} /> : null}
      <SetButton words={start} onClick={onStart} />
      <SetLengths values={SET_MINUTES} minutes={minutes} onMinutes={onMinutes} label={startText.length} />
    </div> : <Button variant={open ? 'quiet' : 'primary'} onClick={onSettings}>{startText.openSettings}</Button>}
  </>}>
    {lead ? <p>{lead}</p> : null}
    {rows.length ? <section aria-labelledby="trainer-start-skills">
      <h2 id="trainer-start-skills">{!view.weak.length ? startText.dueOnly : !view.due.length ? startText.weakOnly : startText.dueAndWeak}</h2>
      <ul class="TrainerList">
        {rows.slice(0, LISTED).map(row => <li key={row.skill.id}><span>{row.skill.title}</span><span class="TrainerList__state">{row.state}</span></li>)}
      </ul>
      {rows.length > LISTED ? <p class="TrainerStart__more">{fill(startText.more, { count: rows.length - LISTED })}</p> : null}
    </section> : null}
  </Page>;
}
