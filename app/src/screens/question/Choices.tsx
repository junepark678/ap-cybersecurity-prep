import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { annotationScope, annotationsFor, choiceGestures, type AnnotationStore, type ChoiceContext } from '../../annotations';
import { Icon } from '../../components';
import type { OptionId } from '../../engine';
import { CONTROLS_ATTRIBUTE, START_ATTRIBUTE, blocksWithSeparateStops } from '../../render';
import type { HighlightStop } from '../../render/plan';
import { t, text } from '../../text/catalogue';
import { blocksOf, isChooseKey, moveFocus, OPTION_IDS, scopeId, type Question } from './model';

export interface ChoicesProps {
  question: Question;
  annotations?: AnnotationStore;
  /** The highlight an open annotation sheet is editing (DEC-48). */
  editing?: number;
  exam: string;
  selected: OptionId | null;
  /** Activation of a choice; the screen turns it into a select or a clear for the engine (DEC-33). */
  onChoose: (option: OptionId) => void;
  /** The struck choices (UI-CHOICE-09, DEC-35): greyed with a line across the row whether or not the mode is on (DEC-36). */
  eliminated?: readonly OptionId[];
  /** Elimination mode (UI-ELM-01, DEC-36): each row shows its own control outside the right edge of its box. */
  eliminatorMode?: boolean;
  /** A row's outer control: strike (`true`) or restore (`false`) that choice (UI-ELM-02, UI-ELM-03, DEC-35). */
  onEliminate?: (option: OptionId, eliminated: boolean) => void;
  /** The choice letters in order: the profile's option count (#341). The legacy lens's four by default. */
  letters?: readonly OptionId[];
  /** An earlier part's prompt shown to read (#341, ADR 0003 section 5): the choices show the answer and take none. */
  readOnly?: boolean;
  /**
   * Draws one choice's content and returns its highlight stops, in place of the legacy renderer over
   * `question.options`: a plan item's choices are v2 content with formulas (#435, ADR 0005).
   */
  optionContent?: (option: OptionId, scope: string) => { content: ComponentChildren; stops: HighlightStop[] };
  /**
   * This question's context, answer and strikes as the store holds them at the moment of the call, not as last drawn:
   * the gesture rule compares them before and after each click (ADR 0005 section 5).
   */
  read: () => ChoiceState;
}

/**
 * What a gesture on a question's choices is bound to (ADR 0005 section 5): the attempt and the item the choices answer,
 * whether the store takes changes, and the item's answer and struck choices (DEC-33, DEC-35). A gesture records it at
 * its first press; a later click that finds any of it changed does nothing. Only the answer and strikes are put back.
 */
export interface ChoiceState extends ChoiceContext { selected: OptionId | null; eliminated: readonly OptionId[] }

export interface ChoiceGroupProps extends ChoicesProps {
  /** The one choice in the Tab order. */
  stop: number;
  /** Focus the choice at an index (arrow keys, Home, End). */
  focusChoice: (index: number) => void;
  onFocusChoice: (index: number) => void;
  onLeave: () => void;
  choiceRef?: (index: number, element: HTMLDivElement | null) => void;
}

/** The key a group's choices bind under for the gesture rule: their question in its exam. */
const gestureQuestion = (exam: string, number: number) => `${exam}/${scopeId(number, 'choices')}`;

/**
 * Drop an unfinished gesture on a group's choices when the group goes away or shows another question (#447), so the
 * shared rule keeps no element of a question that is gone and carries no gesture onto the next. `ChoiceGroup` stays
 * free of hooks; whatever draws it calls this with the same exam and question number.
 */
export function useChoiceGestureCleanup(exam: string, number: number) {
  const question = gestureQuestion(exam, number);
  useLayoutEffect(() => () => choiceGestures.forget(question), [question]);
}

/** The custom property the choice grid reads for its row count: one row per option letter (#341). */
const CHOICE_ROWS = '--choice-rows';

/** The key a handler reads: by name, or by physical code where an engine reports Unidentified (ADR 0002 section 5). */
const keyName = (event: KeyboardEvent) => (event.key === 'Unidentified' ? event.code : event.key);

/**
 * A row's outer control while elimination mode is on (UI-CHOICE-09, UI-ELM-02, UI-ELM-03): our strike icon button on a
 * choice that stands, the bold underlined text Undo on a struck one. It is its own Tab stop and Enter or Space activates
 * it alone, never the choice beside it (DEC-12). It is one button in both states, so focus stays on it when a press
 * swaps the state, and its name says which choice it acts on.
 */
function ChoiceControl({ option, struck, onEliminate }: { option: OptionId; struck: boolean; onEliminate: (option: OptionId, eliminated: boolean) => void }) {
  return <button type="button" data-control={option}
    class={struck ? 'TextButton TextButton--underlined ChoiceControl ChoiceControl--undo' : 'IconButton IconButton--plain IconButton--choice ChoiceControl'}
    aria-label={struck ? t('undoElimination', { letter: option }) : t('eliminateChoice', { letter: option })}
    onClick={() => onEliminate(option, !struck)}>
    {struck ? <span class="TextButton__label">{text.undo}</span> : <Icon icon="strike" class="IconButton__icon" />}
  </button>;
}

/**
 * The four choices as drawn: a radio group whose radios are the boxes of UI-CHOICE-01, each named by its letter and
 * then its text. Keep the buttons after the radio group in the DOM so Tab reaches the selected answer first
 * even when it is B, C or D. The grid aligns each control with its choice regardless of how many lines it wraps.
 *
 * Each choice binds itself to the shared gesture rule (ADR 0005 section 5), so any screen that draws this group gets
 * it: a pointer gesture that selects words in a choice for Annotate leaves the answer and the strikes as they were
 * before its first press, wherever its release lands, unless something else changed them meanwhile. A plain click
 * and the keyboard still choose at once. The screen's `read` gives the rule the store's state at each click.
 */
export function ChoiceGroup({ question, annotations = {}, editing, exam, selected, onChoose, eliminated = [], eliminatorMode = false, onEliminate, letters = OPTION_IDS, readOnly, read, stop, focusChoice, onFocusChoice, onLeave, choiceRef, optionContent }: ChoiceGroupProps) {
  const onKeyDown = (index: number, option: OptionId) => (event: KeyboardEvent) => {
    // A nested scrolling table owns its own navigation keys.
    if (event.target !== event.currentTarget) return;
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const target = moveFocus(keyName(event), index, letters.length);
    if (target !== null) {
      event.preventDefault();
      focusChoice(target);
    } else if (isChooseKey(event) && !event.shiftKey) {
      // Space would scroll the band and Enter could repeat: both only choose, once per press.
      event.preventDefault();
      if (!event.repeat && !readOnly) onChoose(option);
    }
  };
  /** The question's state with its strikes in letter order, so two reads with nothing changed between them compare equal. */
  const state = (): ChoiceState => {
    const now = read();
    return {
      attempt: now.attempt, item: now.item, readOnly: now.readOnly,
      selected: now.selected, eliminated: letters.filter(option => now.eliminated.includes(option)),
    };
  };
  /**
   * Take the question from `now` back to `before` with the screen's own commands: the answer first, through the same
   * activation (choosing the selected choice clears it, DEC-33; choosing a struck one restores it, DEC-35), then each
   * strike that differs. A selected choice is never struck, so striking after choosing keeps the answer.
   */
  const restore = (before: ChoiceState, now: ChoiceState) => {
    if (readOnly) return;
    if (now.selected !== before.selected) onChoose((before.selected ?? now.selected)!);
    for (const option of letters) {
      const struck = before.eliminated.includes(option);
      if (option !== before.selected && struck !== now.eliminated.includes(option)) onEliminate?.(option, struck);
    }
  };
  const binding = { question: gestureQuestion(exam, question.number), state, restore };
  const rows = letters.map(option => {
    const scope = scopeId(question.number, `option-${option}`);
    const { content, stops } = optionContent ? optionContent(option, scope) : blocksWithSeparateStops({
      blocks: blocksOf(question.options[option]), scope, exam,
      annotations: annotationsFor(annotations, annotationScope.choice(question.number, option), editing),
    });
    return { option, scope, content, stops };
  });
  const group = <div class="Choices__group" role="radiogroup" aria-label={t('answerChoices')} aria-readonly={readOnly ? 'true' : undefined}
    onFocusOut={(event: FocusEvent) => {
      // Leaving the group: the next Tab into it lands on the selected choice again.
      if (!(event.currentTarget as HTMLElement).contains(event.relatedTarget as Node | null)) onLeave();
    }}>
    {rows.map(({ option, scope, content }, index) => {
      const checked = option === selected;
      const struck = eliminated.includes(option);
      return <div key={option} class={`ChoiceRow${struck ? ' ChoiceRow--eliminated' : ''}`} data-row={option}>
        <div ref={(element: HTMLDivElement | null) => {
          choiceRef?.(index, element);
          choiceGestures.bind<ChoiceState>(element, binding);
        }}
          class={`Choice${checked ? ' Choice--selected' : ''}${struck ? ' Choice--eliminated' : ''}`} role="radio" aria-checked={checked}
          aria-labelledby={`${scope}--letter ${scope}--text`} aria-describedby={struck ? `${scope}--state` : undefined}
          tabIndex={index === stop ? 0 : -1} data-option={option}
          onFocus={() => onFocusChoice(index)}
          onKeyDown={onKeyDown(index, option)}
          onClick={(event: MouseEvent) => {
            // A drag, Shift-click, double or triple click that selects words for Annotate is not a choice. Choosing a
            // struck choice restores and selects it in one action (DEC-35); the screen sends one command.
            if (!readOnly) choiceGestures.choose(event, () => onChoose(option));
          }}>
          <span class="Choice__badge" id={`${scope}--letter`}>{option}</span>
          <div class="Choice__text" id={`${scope}--text`}>{content}</div>
        </div>
        {/* UI-CHOICE-09: the thin dark line across the row, from just left of the box to just right of it. */}
        {struck ? <span class="ChoiceRow__strike" aria-hidden="true" /> : null}
        {struck ? <span id={`${scope}--state`} hidden>{text.choiceEliminated}</span> : null}
      </div>;
    })}
  </div>;
  // The grid has a row per letter, so the controls column always starts beside A however many options the profile sets.
  return <div class="Choices" style={{ [CHOICE_ROWS]: String(letters.length) }} {...{ [CONTROLS_ATTRIBUTE]: '' }}>
    {group}
    {eliminatorMode && onEliminate ? letters.map(option =>
      <ChoiceControl key={option} option={option} struck={eliminated.includes(option)} onEliminate={onEliminate} />) : null}
    {/* DEC-12, DEC-50: keep the four elimination controls together, then visit highlights in reading order. */}
    {rows.flatMap(({ stops }, index) => stops.map(({ order, label }) =>
      <button key={order} type="button" class="Choices__highlight" style={{ gridRow: String(index + 1) }}
        aria-haspopup="dialog" aria-label={label} {...{ [START_ATTRIBUTE]: order }} />))}
  </div>;
}

/**
 * The four answer choices (UI-CHOICE-01 to UI-CHOICE-05, DEC-33, DEC-34) as one radio group for assistive technology:
 * one Tab stop, which lands on the selected choice or else on A; arrow keys, Home and End move focus inside the group
 * without changing the answer; Space, Enter or a click chooses the focused choice, and choosing the selected one
 * clears it. The outer eliminate and Undo controls (#83) are separate Tab stops in row order (DEC-12).
 */
export function Choices(props: ChoicesProps) {
  const elements = useRef<(HTMLDivElement | null)[]>([]);
  const [focused, setFocused] = useState<number | null>(null);
  useChoiceGestureCleanup(props.exam, props.question.number);
  const selectedIndex = props.selected ? (props.letters ?? OPTION_IDS).indexOf(props.selected) : -1;
  return <ChoiceGroup {...props}
    stop={focused ?? (selectedIndex >= 0 ? selectedIndex : 0)}
    focusChoice={index => elements.current[index]?.focus()}
    onFocusChoice={setFocused}
    onLeave={() => setFocused(null)}
    choiceRef={(index, element) => { elements.current[index] = element; }} />;
}
