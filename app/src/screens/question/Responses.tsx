import type { ComponentChildren } from 'preact';
import { useState } from 'preact/hooks';
import { Checkbox, Disclosure, Icon } from '../../components';
import type { MathNode } from '../../content/math';
import { readEntry, type EntryCheck, type EntryProblem } from '../../contracts/numeric-entry';
import { mathElement, mathLayout, speak } from '../../render/math';
import '../../render/Math.css';
import { t, text } from '../../text/catalogue';

/**
 * Responses for plan items. A numeric answer (#372) is kept exactly as typed: the field never trims, rewrites or cuts
 * it short, and grading happens later, in routing and results, through the shared grader. While the student works, the
 * field checks only the format, against the certified entry rules (`contracts/numeric-entry.ts`); it never says whether
 * an answer is right. A paper item takes no typed answer; the student marks it done so review shows it as answered. A
 * typed item names the response box it will open once the form can be sat.
 */

const TEXT = 'text';
const OFF = 'off';
const NUMERIC = 'numeric';
const PAPER = 'paper';
const TYPED = 'typed';
const POLITE = 'polite';
const MATH_ROLE = 'math';
const MINUS = '−';

/** What the numeric field shows: nothing yet, a start still being typed, a format problem, or a readable answer. */
export type NumericState = 'empty' | 'typing' | 'invalid' | 'valid';

// No message names the character count: the count beside the field stays current, while the live region below it
// changes only when the problem does, so typing past the limit is announced once and not on every keystroke.
const PROBLEMS: Record<EntryProblem, keyof typeof text> = {
  space: 'numericProblemSpace', mixed: 'numericProblemMixed', comma: 'numericProblemComma',
  percent: 'numericProblemPercent', symbol: 'numericProblemSymbol', minus: 'numericProblemMinus',
  sign: 'numericProblemSign', unfinished: 'numericProblemUnfinished', room: 'numericProblemRoom',
  shape: 'numericProblemShape', zero: 'numericProblemZero', long: 'numericProblemLong',
};

const GUIDE: (keyof typeof text)[] = [
  'numericGuideOne', 'numericGuideLimit', 'numericGuideFraction', 'numericGuideDecimal', 'numericGuideMixed',
  'numericGuideSymbols', 'numericGuideScoring',
];

/**
 * The field's state. A start that one more digit finishes ("3/", "-", "4.") is only a problem once the field loses
 * focus, so the student is not told off halfway through typing a fraction. A start with no character left to finish
 * it ("1234/") is a problem at once.
 */
export function numericState(check: EntryCheck, focused: boolean): NumericState {
  if (check.status === 'blank') return 'empty';
  if (check.status === 'valid') return 'valid';
  return (check.problem === 'unfinished' || check.problem === 'sign') && focused ? 'typing' : 'invalid';
}

/** The answer as it reads: a fraction stacked, with a true minus sign in front of a negative one. */
function previewNode(check: Extract<EntryCheck, { status: 'valid' }>, raw: string): MathNode {
  const sign: MathNode[] = check.negative ? [{ t: 'mo', text: MINUS, role: 'ord' }] : [];
  const body: MathNode = check.form === 'fraction'
    ? { t: 'frac', num: { t: 'mn', text: check.numerator! }, den: { t: 'mn', text: check.denominator! } }
    : { t: 'mn', text: check.negative ? raw.slice(1) : raw };
  return { t: 'row', items: [...sign, body] };
}

function Preview({ check, raw }: { check: Extract<EntryCheck, { status: 'valid' }>; raw: string }) {
  const node = previewNode(check, raw);
  const label = speak(node);
  const linear = (check.negative ? MINUS : '') + (check.negative ? raw.slice(1) : raw);
  return <p class="Response__preview">
    <span class="Response__previewLabel">{text.numericPreview}</span>
    <span class="Math Math--inline Response__previewValue">
      {mathLayout() ? mathElement(node, { display: true, label }) : <span class="Math__fallback" role={MATH_ROLE} aria-label={label}>{linear}</span>}
    </span>
  </p>;
}

export interface NumericResponseProps {
  /** Unique on the page: the field's id and the prefix of its hint's, count's, guide's and status's ids. */
  id: string;
  number: number;
  /** The response exactly as typed. */
  value: string;
  onInput: (value: string) => void;
  /** An earlier part's prompt shown to read (ADR 0003 section 5): the answer shows and cannot change. */
  readOnly?: boolean;
}

export function NumericResponse({ id, number, value, onInput, readOnly = false }: NumericResponseProps) {
  const [focused, setFocused] = useState(false);
  const [guide, setGuide] = useState(false);
  const check = readEntry(value);
  const state = numericState(check, focused && !readOnly);
  const hint = `${id}--hint`;
  const count = `${id}--count`;
  const status = `${id}--status`;
  const rules = `${id}--guide`;
  const problem = state === 'invalid' && check.status === 'invalid'
    ? readOnly ? text.numericGuideScoring : t(PROBLEMS[check.problem], { limit: check.limit })
    : '';
  const described = [hint, readOnly ? null : count, problem ? status : null].filter(Boolean).join(' ');
  return <div class="Response Response--numeric" data-kind={NUMERIC} data-state={state} data-readonly={readOnly ? '' : undefined}>
    <label class="Response__label" for={id}>{t('numericName', { number })}</label>
    <p class="Response__hint" id={hint}>
      {readOnly ? (check.status === 'blank' ? text.numericReadOnlyEmpty : text.numericReadOnlyHint) : text.numericHint}
    </p>
    {readOnly ? null : <div class="Response__guide">
      <Disclosure open={guide} onToggle={() => setGuide(open => !open)} controls={rules}>{text.numericGuide}</Disclosure>
      <ul class="Response__rules" id={rules} hidden={!guide}>
        {GUIDE.map(key => <li key={key}>{text[key]}</li>)}
      </ul>
    </div>}
    <div class="Response__entry">
      <input class="Response__field Response__field--numeric" id={id} type={TEXT} autoComplete={OFF} autoCapitalize={OFF}
        spellcheck={false} aria-describedby={described} aria-invalid={problem ? true : undefined} value={value} readOnly={readOnly}
        onFocus={() => setFocused(true)} onBlur={() => setFocused(false)}
        onInput={event => onInput((event.currentTarget as HTMLInputElement).value)} />
      {readOnly ? null : <span class="Response__count" id={count} data-over={check.length > check.limit ? '' : undefined}>
        {t('numericCount', { count: check.length, limit: check.limit })}
      </span>}
    </div>
    {/* One row, kept in place while it is empty, holds the preview of a readable answer or the problem with one that
        is not, so nothing below moves as the student types. The problem's live region is always there to announce. */}
    <div class="Response__feedback">
      {check.status === 'valid' ? <Preview check={check} raw={value} /> : null}
      <p class="Response__status" id={status} aria-live={readOnly ? undefined : POLITE}>
        {problem ? <><Icon icon="warning" class="Response__statusIcon" />{problem}</> : null}
      </p>
    </div>
  </div>;
}

export interface PaperResponseProps {
  done: boolean;
  onDone: (done: boolean) => void;
  /**
   * An earlier part's prompt shown to read: the done mark shows and cannot change, and the guidance says so in place
   * of asking for the mark.
   */
  readOnly?: boolean;
}

export function PaperResponse({ done, onDone, readOnly = false }: PaperResponseProps) {
  return <div class="Response Response--paper" data-kind={PAPER} data-readonly={readOnly ? '' : undefined}>
    <p class="Response__lead">{readOnly ? text.paperReadOnlyLead : text.paperLead}</p>
    <p class="Response__hint">{readOnly ? text.paperReadOnlyHint : text.paperHint}</p>
    <Checkbox checked={done} disabled={readOnly} onChange={onDone}>{text.paperDone}</Checkbox>
  </div>;
}

/** One written part of a handwritten question (#360): its letter and its stem, drawn by the host. */
export interface PaperPartView { part: string; content: ComponentChildren }

export interface PaperPartsProps {
  /** Unique on the page: the prefix of each part's heading id. */
  id: string;
  /** The question's display number, which the booklet's page headings repeat. */
  number: number;
  parts: readonly PaperPartView[];
  /** The letters of the parts marked complete. */
  done: readonly string[];
  /** The calculator rule of the question's own section, stated for every part. */
  calculator: string;
  /** The name of the question's own section, for a prompt shown to read in a later one. */
  section: string;
  onDone: (part: string, done: boolean) => void;
  /** An earlier part's prompt shown to read: the marks show and cannot change. */
  readOnly?: boolean;
}

/**
 * A handwritten question in written parts (#360, ADR 0006). The guide says the work is done by hand in the response
 * booklet, with nothing typed, and states the section's calculator rule once for every part. Each part follows under
 * its own heading, "Part (a)", with its stem, the booklet page it is written on (the booklet prints the same
 * heading), and its completion mark. The count of parts marked complete closes the list. Keys and rubrics never load
 * here: they come only with the results.
 */
export function PaperParts({ id, number, parts, done, calculator, section, onDone, readOnly = false }: PaperPartsProps) {
  const marked = parts.filter(part => done.includes(part.part)).length;
  const total = parts.length;
  return <div class="Response Response--paper PaperParts" data-kind={PAPER} data-readonly={readOnly ? '' : undefined}>
    <div class="PaperParts__guide">
      <Icon icon="pencil" class="PaperParts__guideIcon" />
      <div class="PaperParts__guideText">
        <p class="PaperParts__lead">{readOnly ? t('paperPartsReadOnlyLead', { section }) : t('paperPartsLead', { number })}</p>
        <p class="PaperParts__hint">{readOnly ? text.paperPartsReadOnlyHint : text.paperPartsHint}</p>
        {readOnly ? null : <p class="PaperParts__calculator" data-calculator={calculator}>
          <Icon icon="calculator" class="PaperParts__calculatorIcon" />
          <span>{calculator === OFF ? text.paperPartsNoCalculator : t('paperPartsCalculator', { mode: calculatorWords(calculator) })}</span>
        </p>}
      </div>
    </div>
    <ol class="PaperParts__list" aria-label={t('paperPartsList', { number })}>
      {parts.map(({ part, content }) => {
        const complete = done.includes(part);
        const heading = `${id}--${part}`;
        return <li class="PaperPart" key={part} data-part={part} data-done={complete ? '' : undefined}>
          <section class="PaperPart__section" aria-labelledby={heading}>
            <div class="PaperPart__bar">
              <h2 class="PaperPart__title" id={heading}>{t('paperPart', { part })}</h2>
              {complete ? <span class="PaperPart__state"><Icon icon="check" class="PaperPart__stateIcon" />{text.reviewPartsDone}</span> : null}
            </div>
            <div class="PaperPart__stem">{content}</div>
            <div class="PaperPart__foot">
              <p class="PaperPart__where">
                <Icon icon="pencil" class="PaperPart__whereIcon" />
                <span>{t(readOnly ? 'paperPartWhereReadOnly' : 'paperPartWhere', { part, number })}</span>
              </p>
              <Checkbox checked={complete} disabled={readOnly} onChange={value => onDone(part, value)}>{t('paperPartDone', { part })}</Checkbox>
            </div>
          </section>
        </li>;
      })}
    </ol>
    <p class="PaperParts__progress" data-done={marked === total ? '' : undefined}>
      {marked === total ? t('paperPartsProgressAll', { total }) : t('paperPartsProgress', { done: marked, total })}
    </p>
  </div>;
}

/** A calculator mode as the sentence names it: scientific, graphing, or scientific or graphing. */
function calculatorWords(mode: string) {
  return mode === 'scientific' ? text.calculatorScientific : mode === 'switchable' ? text.calculatorSwitchable : text.calculatorGraphing;
}

export interface TypedResponseProps {
  /** Unique on the page: the field's id and the prefix of its hint's id. */
  id: string;
  number: number;
  value: string;
  /** The most UTF-16 units the response may hold, named in the hint. */
  limit: number;
  onInput: (value: string) => void;
  /** A paste the host checks before it lands, so one that would pass the limit can be refused whole. */
  onPaste?: (event: ClipboardEvent, field: HTMLTextAreaElement) => void;
  /** An earlier part's prompt shown to read: the response shows and cannot change. */
  readOnly?: boolean;
}

/**
 * A typed plan item's response box (#435): plain text in paragraphs, one per line, kept as the student types it. The
 * plan session (#339) holds the response and its limit; the hint names the limit.
 */
export function TypedResponse({ id, number, value, limit, onInput, onPaste, readOnly = false }: TypedResponseProps) {
  const hint = `${id}--hint`;
  return <div class="Response Response--typed Response--editor" data-kind={TYPED}>
    <label class="Response__label" for={id}>{t('planTypedName', { number })}</label>
    <textarea class="Response__field Response__area" id={id} spellcheck={false} aria-describedby={hint} value={value} readOnly={readOnly}
      onPaste={onPaste ? event => onPaste(event, event.currentTarget as HTMLTextAreaElement) : undefined}
      onInput={event => onInput((event.currentTarget as HTMLTextAreaElement).value)} />
    <p class="Response__hint" id={hint}>{t('planResponseLimit', { limit: limit.toLocaleString('en-US') })}</p>
  </div>;
}

export function TypedPending() {
  return <div class="Response Response--typed" data-kind={TYPED}>
    <p class="Response__hint">{text.typedPending}</p>
  </div>;
}
