import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon, IconButton } from '../../components';
import { calculatorText, ct } from '../../text/calculator';
import { isDefined, isFailure, isValue, type Failure, type RowOutput } from '../types';
import { describeOutput, failurePlace, failureTitle, formatValue, variableName } from './format';
import type { CalculatorExpression } from './state';

/** The focusable parts of a row, by `data-part`, so focus can be put back on the same control after a change. */
export type RowPart = 'input' | 'visibility' | 'up' | 'down' | 'delete' | 'select';
const PART: { readonly [part in RowPart]: part } = { input: 'input', visibility: 'visibility', up: 'up', down: 'down', delete: 'delete', select: 'select' };

/** An expression is source text: no autofill, autocorrection or capitals, and Enter goes on to the next expression. */
const SOURCE_FIELD = { autoComplete: 'off', autoCapitalize: 'off', autoCorrect: 'off', spellcheck: false, enterKeyHint: 'next', inputMode: 'text' } as const;
const ROW_KEYS = 'Enter ArrowUp ArrowDown Alt+ArrowUp Alt+ArrowDown';

export interface RowHandlers {
  readonly onInput: (id: string, input: HTMLInputElement) => void;
  readonly onFocus: (id: string, input: HTMLInputElement) => void;
  readonly onSelection: (id: string, input: HTMLInputElement) => void;
  readonly onKeyDown: (id: string, event: KeyboardEvent) => void;
  readonly onBeforeInput: (id: string, event: InputEvent) => void;
  readonly onToggle: (id: string) => void;
  readonly onMove: (id: string, by: -1 | 1) => void;
  readonly onDelete: (id: string) => void;
  readonly onSelectProblem: (id: string, failure: Failure) => void;
}

export interface ExpressionRowProps {
  readonly expression: CalculatorExpression;
  readonly number: number;
  readonly total: number;
  /** This row's output for the inputs shown now; undefined while they are computing, which draws the row as pending. */
  readonly output: RowOutput | undefined;
  /** The inputs shown now could not be computed (`Evaluation.failed`): a row with text says so, instead of pending. */
  readonly failed: boolean;
  /** This row is where the keypad types. */
  readonly target: boolean;
  /** Graphing mode: the name the graph draws this row by (`y1`), when the row is a function of x (`graphedAs`). */
  readonly graphed?: string | null;
  readonly idPrefix: string;
  readonly inputRef: (id: string, input: HTMLInputElement | null) => void;
  readonly handlers: RowHandlers;
}

/** Draws a source excerpt with the failure's span marked; an empty span is drawn as a marker between characters. */
function Excerpt({ text, failure }: { text: string; failure: Failure }) {
  const start = Math.min(failure.span.start, text.length);
  const end = Math.min(Math.max(failure.span.end, start), text.length);
  return <code class="CalcRow__excerpt" aria-hidden="true">
    {text.slice(0, start)}
    {end > start ? <mark class="CalcRow__mark">{text.slice(start, end)}</mark> : <mark class="CalcRow__mark CalcRow__mark--point" />}
    {text.slice(end)}
  </code>;
}

/**
 * One expression: its native single-line input, the result line under it and its row actions (show or hide, move up,
 * move down, delete). The result line is the input's description, so a screen reader reads the result with the
 * field. A failure shows its title and sentence in the result line, an excerpt of the source with the span marked,
 * and a Select control that selects the span in the input for correction (ADR 0004 section 3: `{code, span}`).
 *
 * While pending, the row keeps the height it had with its last answer, as empty space: an error's diagnostic is gone
 * at the first keystroke, but the rows below do not jump up and back down with every key while the answer is computed.
 * When the inputs shown could not be computed at all, a row with text says so instead (no older result is shown).
 */
export function ExpressionRow({ expression, number, total, output, failed, target, idPrefix, inputRef, handlers, graphed = null }: ExpressionRowProps) {
  const { id, text, visible } = expression;
  const resultId = `${idPrefix}-result-${id}`;
  const inputId = `${idPrefix}-input-${id}`;
  const failure = output && isFailure(output.result) && graphed === null ? output.result : null;
  const showFailure = visible && failure !== null;
  const state = !visible ? 'hidden' : output ? (failure ? 'error' : output.kind === 'blank' ? 'blank' : 'value')
    : !failed ? 'pending' : text.trim() ? 'failed' : 'blank';
  const main = useRef<HTMLDivElement>(null);
  /** The height of the field and result area with the last answer drawn, in CSS px, and the width it was drawn at. */
  const answered = useRef({ height: 0, width: 0 });
  const [, release] = useState(0);
  useLayoutEffect(() => {
    if (state === 'pending' || !main.current) return;
    const { height, width } = main.current.getBoundingClientRect();
    answered.current = { height, width };
  });
  // A height kept for a pending row holds only at the width it was measured at. When the row's width changes while it
  // waits (the calculator panel resized, #350), the answer would wrap differently, so the row lets the kept height go
  // and takes its own until the answer comes, when it is measured again.
  useLayoutEffect(() => {
    const element = main.current;
    if (state !== 'pending' || !element || typeof ResizeObserver === 'undefined') return undefined;
    const observer = new ResizeObserver(() => {
      const kept = answered.current;
      if (kept.height && Math.abs(element.getBoundingClientRect().width - kept.width) > 0.5) {
        answered.current = { height: 0, width: kept.width };
        release(count => count + 1);
      }
    });
    observer.observe(element);
    return () => observer.disconnect();
  }, [state]);

  let result: ComponentChildren = null;
  if (!visible) result = calculatorText.resultHidden;
  else if (state === 'failed') result = <><Icon icon="warning" class="CalcRow__warning" /><span>{calculatorText.resultFailed}</span></>;
  else if (!output) result = state === 'pending' ? calculatorText.resultPending : null;
  else if (graphed !== null) result = ct('resultGraphed', { name: graphed });
  else if (failure) {
    result = <>
      <Icon icon="warning" class="CalcRow__warning" />
      <span><strong class="CalcRow__title">{failureTitle(failure.code)}.</strong> {failure.message} <span class="Calc__sr">{failurePlace(failure, text)}</span></span>
    </>;
  } else if (isDefined(output.result)) result = describeOutput(output, text);
  else if (isValue(output.result)) {
    const name = output.kind === 'variable' ? variableName(text) : null;
    // The spaces are not drawn (the result line is a flex row with its own gap) but keep the words apart for a
    // screen reader reading the description: "a = 2", not "a=2".
    result = <>
      {name ? <><span class="CalcRow__name">{name}</span>{' '}</> : null}
      <span class="CalcRow__equals">=</span>{' '}
      <span class="CalcRow__value">{formatValue(output.result.value)}</span>
    </>;
  }

  return <li class={`CalcRow CalcRow--${state}${target ? ' CalcRow--target' : ''}`} data-row={id} data-state={state}>
    <span class="CalcRow__number" aria-hidden="true">{number}</span>
    <div class="CalcRow__main" ref={main}
      style={state === 'pending' && answered.current.height ? { minHeight: `${answered.current.height}px` } : undefined}>
      <input id={inputId} ref={element => inputRef(id, element)} class="CalcRow__input" type="text" value={text}
        aria-label={ct('expressionLabel', { number })} aria-describedby={resultId} aria-invalid={showFailure ? 'true' : undefined}
        aria-keyshortcuts={ROW_KEYS} {...SOURCE_FIELD} data-part={PART.input}
        onInput={event => handlers.onInput(id, event.currentTarget as HTMLInputElement)}
        onFocus={event => handlers.onFocus(id, event.currentTarget as HTMLInputElement)}
        onSelect={event => handlers.onSelection(id, event.currentTarget as HTMLInputElement)}
        onKeyUp={event => handlers.onSelection(id, event.currentTarget as HTMLInputElement)}
        onClick={event => handlers.onSelection(id, event.currentTarget as HTMLInputElement)}
        onBlur={event => handlers.onSelection(id, event.currentTarget as HTMLInputElement)}
        onKeyDown={event => handlers.onKeyDown(id, event)}
        onBeforeInput={event => handlers.onBeforeInput(id, event as InputEvent)} />
      <div class="CalcRow__result" id={resultId} aria-busy={state === 'pending' ? 'true' : undefined}>{result}</div>
      {showFailure ? <div class="CalcRow__problem">
        <Excerpt text={text} failure={failure} />
        <button type="button" class="CalcRow__select" data-part={PART.select} aria-label={ct('selectProblem', { number })}
          onClick={() => handlers.onSelectProblem(id, failure)}>{calculatorText.selectProblemShort}</button>
      </div> : null}
    </div>
    <div class="CalcRow__actions">
      <button type="button" class={`CalcRow__toggle${visible ? ' CalcRow__toggle--on' : ''}`} data-part={PART.visibility}
        aria-pressed={visible} aria-label={ct('showExpression', { number })} onClick={() => handlers.onToggle(id)}>
        <Icon icon={visible ? 'eye' : 'eye-off'} class="CalcRow__toggleIcon" />
      </button>
      <span data-part-wrap={PART.up}><IconButton icon="chevron-up" label={ct('moveUp', { number })} disabled={number === 1} onClick={() => handlers.onMove(id, -1)} /></span>
      <span data-part-wrap={PART.down}><IconButton icon="chevron-down" label={ct('moveDown', { number })} disabled={number === total} onClick={() => handlers.onMove(id, 1)} /></span>
      <span data-part-wrap={PART.delete}><IconButton icon="trash" label={ct('deleteExpression', { number })} onClick={() => handlers.onDelete(id)} /></span>
    </div>
  </li>;
}
