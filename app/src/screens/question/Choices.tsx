import { useRef, useState } from 'preact/hooks';
import { annotationScope, annotationsFor, type AnnotationStore } from '../../annotations';
import type { OptionId } from '../../engine';
import { CONTROLS_ATTRIBUTE, START_ATTRIBUTE, blocksWithSeparateStops } from '../../render';
import { t } from '../../text/catalogue';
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
}

export interface ChoiceGroupProps extends ChoicesProps {
  press: { current: { x: number; y: number } | null };
  /** The one choice in the Tab order. */
  stop: number;
  /** Focus the choice at an index (arrow keys, Home, End). */
  focusChoice: (index: number) => void;
  onFocusChoice: (index: number) => void;
  onLeave: () => void;
  choiceRef?: (index: number, element: HTMLDivElement | null) => void;
}

/** True while the student has text selected inside `element`: a drag to select words for Annotate is not a choice. */
function selectingTextIn(element: HTMLElement): boolean {
  const selection = element.ownerDocument.getSelection();
  return !!selection && !selection.isCollapsed && !!selection.anchorNode && element.contains(selection.anchorNode);
}

/** The key a handler reads: by name, or by physical code where an engine reports Unidentified (ADR 0002 section 5). */
const keyName = (event: KeyboardEvent) => (event.key === 'Unidentified' ? event.code : event.key);

/**
 * The four choices as drawn: a radio group whose radios are the boxes of UI-CHOICE-01, each named by its letter and
 * then its text. It keeps no state; `Choices` supplies the Tab stop and the focus moves.
 */
export function ChoiceGroup({ question, annotations = {}, editing, exam, selected, onChoose, stop, focusChoice, onFocusChoice, onLeave, choiceRef, press }: ChoiceGroupProps) {
  const onKeyDown = (index: number, option: OptionId) => (event: KeyboardEvent) => {
    // A nested scrolling table owns its own navigation keys.
    if (event.target !== event.currentTarget) return;
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const target = moveFocus(keyName(event), index, OPTION_IDS.length);
    if (target !== null) {
      event.preventDefault();
      focusChoice(target);
    } else if (isChooseKey(event) && !event.shiftKey) {
      // Space would scroll the band and Enter could repeat: both only choose, once per press.
      event.preventDefault();
      if (!event.repeat) onChoose(option);
    }
  };
  return <div class="Choices" role="radiogroup" aria-label={t('answerChoices')}
    onFocusOut={(event: FocusEvent) => {
      // Moving to a highlight button also leaves the radios. Re-enter on the selected choice again.
      const next = event.relatedTarget;
      if (!(next instanceof Element && next.matches('[role="radio"]') && (event.currentTarget as HTMLElement).contains(next))) onLeave();
    }}>
    {OPTION_IDS.map((option, index) => {
      const checked = option === selected;
      const scope = scopeId(question.number, `option-${option}`);
      const { content, stops } = blocksWithSeparateStops({
        blocks: blocksOf(question.options[option]), scope, exam,
        annotations: annotationsFor(annotations, annotationScope.choice(question.number, option), editing),
      });
      return <div key={option} class="Choices__item" {...{ [CONTROLS_ATTRIBUTE]: '' }}>
        <div ref={choiceRef ? (element: HTMLDivElement | null) => choiceRef(index, element) : undefined}
          class={`Choice${checked ? ' Choice--selected' : ''}`} role="radio" aria-checked={checked}
          aria-labelledby={`${scope}--letter ${scope}--text`} tabIndex={index === stop ? 0 : -1} data-option={option}
          onFocus={() => onFocusChoice(index)}
          onKeyDown={onKeyDown(index, option)}
          onPointerDown={(event: PointerEvent) => { press.current = { x: event.clientX, y: event.clientY }; }}
          onPointerCancel={() => { press.current = null; }}
          onClick={(event: MouseEvent) => {
            const start = press.current;
            press.current = null;
            // Browsers can retain highlighted text through the next click.
            const dragged = start && Math.hypot(event.clientX - start.x, event.clientY - start.y) >= 2;
            if ((dragged || event.detail > 1) && selectingTextIn(event.currentTarget as HTMLElement)) return;
            onChoose(option);
          }}>
          <span class="Choice__badge" id={`${scope}--letter`}>{option}</span>
          <div class="Choice__text" id={`${scope}--text`}>{content}</div>
        </div>
        {stops.map(({ order, label }) => <button key={order} type="button" class="Choices__highlight"
          aria-haspopup="dialog" aria-label={label} {...{ [START_ATTRIBUTE]: order }} />)}
      </div>;
    })}
  </div>;
}

/**
 * The four answer choices (UI-CHOICE-01 to UI-CHOICE-05, DEC-33, DEC-34) as one radio group for assistive technology:
 * one Tab stop, which lands on the selected choice or else on A; arrow keys, Home and End move focus inside the group
 * without changing the answer; Space, Enter or a click chooses the focused choice, and choosing the selected one
 * clears it.
 */
export function Choices(props: ChoicesProps) {
  const press = useRef<{ x: number; y: number } | null>(null);
  const elements = useRef<(HTMLDivElement | null)[]>([]);
  const [focused, setFocused] = useState<number | null>(null);
  const selectedIndex = props.selected ? OPTION_IDS.indexOf(props.selected) : -1;
  return <ChoiceGroup {...props} press={press}
    stop={focused ?? (selectedIndex >= 0 ? selectedIndex : 0)}
    focusChoice={index => elements.current[index]?.focus()}
    onFocusChoice={setFocused}
    onLeave={() => setFocused(null)}
    choiceRef={(index, element) => { elements.current[index] = element; }} />;
}
