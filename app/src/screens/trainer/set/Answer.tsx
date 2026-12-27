import type { Ref } from 'preact';
import { useRef } from 'preact/hooks';
import { choiceBox, ChoiceControl, Icon, onChoiceKey } from '../../../components';
import { fill } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import { gradeAnswer } from '../../../trainer/grade';
import type { TrainerItem } from '../../../trainer/types';
import { Content, Sentence } from './Content';
import { choiceLetter, type Choice } from './question';

type Typed = Extract<TrainerItem['answer'], { kind: 'numeric' | 'short' }>;

/** The learner's answer once it is checked: an option id, the typed text, or null for "I don't know". */
export type Given = string | null;

/** The word, its icon and the feedback for the answer given. The word is announced by the screen, not from here. */
export function Verdict({ item, given, ok, id, boxRef }: { item: TrainerItem; given: Given; ok: boolean; id: string; boxRef: Ref<HTMLDivElement> }) {
  const grade = gradeAnswer(item.answer, given);
  // The question may have changed since an old answer. Feedback that goes with the other verdict is not about that answer.
  const feedback = grade.status === (ok ? 'right' : 'wrong') ? grade.feedback : null;
  const { answer } = item;
  return <div ref={boxRef} id={id} class={`TrainerVerdict TrainerVerdict--${ok ? 'right' : 'wrong'}`}>
    <p class="TrainerVerdict__word"><Icon icon={ok ? 'check' : 'close'} />{verdictWord(given, ok)}</p>
    {feedback ? <Sentence item={item} id="feedback" words={feedback} /> : null}
    {!ok && answer.kind !== 'choice' ? <p class="TrainerVerdict__answer">
      {fill(setText.rightAnswer, { answer: [answer.accept[0], answer.kind === 'numeric' && answer.unit].filter(Boolean).join(' ') })}
    </p> : null}
  </div>;
}

export const verdictWord = (given: Given, ok: boolean): string => ok ? setText.right : given === null ? setText.notKnown : setText.wrong;

export interface ChoicesProps {
  item: TrainerItem;
  order: readonly Choice[];
  selected: string | null;
  /** The answer is given, and no choice can be made any more. */
  locked: boolean;
  /** Set once the verdict is shown. */
  verdict: { given: Given; ok: boolean; id: string; boxRef: Ref<HTMLDivElement> } | null;
  onChoose: (option: string) => void;
  /** The choices that are struck out (#714): greyed, with a line across the row, as in the exam. */
  struck?: readonly string[];
  /** Each row shows the exam's control for striking it out, or Undo. */
  strikeMode?: boolean;
  onStrike?: (option: string, struck: boolean) => void;
}

/**
 * The options as one radio group, with the exam's radios and keys, and its letters by the place on the screen. After the
 * check each row keeps its place: the one chosen carries the verdict with its feedback, and the right one is marked.
 * A struck row is the exam's (`ChoiceRow`), and so is the control beside each row while striking out is on: the
 * controls come after the group, so that Tab reaches the chosen answer first.
 */
export function Choices({ item, order, selected, locked, verdict, onChoose, struck = [], strikeMode = false, onStrike }: ChoicesProps) {
  const boxes = useRef<(HTMLDivElement | null)[]>([]);
  const stop = Math.max(0, order.findIndex(({ id }) => id === selected));
  const controls = strikeMode && !locked && !!onStrike;
  return <div class={`TrainerChoices${controls ? ' TrainerChoices--strike' : ''}`} style={{ '--choice-rows': String(order.length) }}>
    <div class="TrainerChoices__group" role="radiogroup" aria-label={setText.choices} aria-readonly={locked ? 'true' : undefined}>{order.map((option, index) => {
      const scope = `${item.id}-option-${option.id}`;
      const chosen = option.id === selected;
      const mark = !verdict ? null : option.correct ? 'right' : chosen ? 'wrong' : 'other';
      // The right answer is shown in full, whatever was thought of it before.
      const out = struck.includes(option.id) && mark !== 'right';
      return <div key={option.id} class={`TrainerChoiceRow ChoiceRow${mark ? ` TrainerChoiceRow--${mark}` : ''}${out ? ' ChoiceRow--eliminated' : ''}`} data-row={option.id}>
        {mark === 'right' && !chosen ? <p class="TrainerChoiceRow__tag" id={`${scope}--tag`}>{setText.rightChoice}</p> : null}
        {choiceBox({
          block: 'TrainerChoice', scope, option: option.id, checked: chosen, struck: out, tabIndex: index === stop ? 0 : -1,
          badge: mark === 'right' ? <Icon icon="check" /> : mark === 'wrong' ? <Icon icon="close" /> : choiceLetter(index),
          // Said after the letter, as a part of the name, as on the phone: a name is always read, a description not.
          state: out ? `${scope}--state` : undefined,
          describedBy: verdict && chosen ? verdict.id : mark === 'right' ? `${scope}--tag` : undefined,
          boxRef: element => { boxes.current[index] = element; },
          onKeyDown: event => {
            // Enter on the chosen option goes on to the check, and after it to the next question.
            if ((event.key === 'Enter' || event.code === 'Enter') && (locked || chosen)) return;
            onChoiceKey(event, index, order.length, to => boxes.current[to]?.focus(), () => { if (!locked) onChoose(option.id); });
          },
          onClick: () => { if (!locked) onChoose(option.id); },
          content: <Content item={item} id={`option-${option.id}`} blocks={option.content} />,
        })}
        {out ? <span class="ChoiceRow__strike" aria-hidden="true" /> : null}
        {out ? <span id={`${scope}--state`} hidden>{setText.struck}</span> : null}
        {verdict && chosen ? <Verdict item={item} {...verdict} /> : null}
      </div>;
    })}</div>
    {controls ? order.map((option, index) =>
      <ChoiceControl key={option.id} option={option.id} struck={struck.includes(option.id)} onEliminate={onStrike} undo={setText.strikeUndo}
        strike={fill(setText.strikeOut, { letter: choiceLetter(index) })} restore={fill(setText.bringBack, { letter: choiceLetter(index) })} />) : null}
  </div>;
}

export interface EntryProps {
  item: TrainerItem;
  answer: Typed;
  value: string;
  locked: boolean;
  problem: string | null;
  fieldRef: Ref<HTMLInputElement>;
  onType: (text: string) => void;
  onEnter: () => void;
}

const PLAIN_FIELD = { autoComplete: 'off', autoCapitalize: 'off', autoCorrect: 'off', spellcheck: false, enterkeyhint: 'done', inputMode: 'text' } as const;

/** A number or a few words, typed. The log takes up to 64 characters. */
export function Entry({ item, answer, value, locked, problem, fieldRef, onType, onEnter }: EntryProps) {
  const id = `${item.id}-answer`;
  const help = answer.kind === 'short' ? answer.format : answer.entry === 'sat' ? setText.formatSat
    : Number(answer.tolerance) >= 0.001 ? setText.formatPlaces : setText.formatPlain;
  return <form class="TrainerEntry" noValidate onSubmit={event => { event.preventDefault(); onEnter(); }}>
    <label class="TrainerEntry__label" for={id}>{setText.answer}</label>
    <div class="TrainerEntry__line">
      {/* A number pad has no slash and often no minus sign, so numbers use the whole keyboard. */}
      <input {...PLAIN_FIELD} ref={fieldRef} class="TrainerEntry__field" id={id} type="text" inputMode={answer.kind === 'short' ? answer.keyboard : PLAIN_FIELD.inputMode}
        maxLength={64} value={value} readOnly={locked}
        aria-describedby={problem ? `${id}--problem ${id}--help` : `${id}--help`} aria-invalid={problem ? true : undefined}
        onInput={event => onType(event.currentTarget.value)}
        onKeyDown={event => {
          if (event.key !== 'Enter' || event.isComposing) return;
          event.preventDefault();
          if (!event.repeat) onEnter();
        }} />
      {answer.kind === 'numeric' && answer.unit ? <span class="TrainerEntry__unit">{answer.unit}</span> : null}
    </div>
    <p class="TrainerSet__problem" id={`${id}--problem`} role="status">{problem ? <><Icon icon="warning" />{problem}</> : null}</p>
    {locked ? null : <p class="TrainerEntry__help" id={`${id}--help`}>{help}</p>}
  </form>;
}
