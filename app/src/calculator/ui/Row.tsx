import type { Ref } from 'preact';
import { Icon } from '../../components';
import { MathField, type MathFieldHandle } from '../field';
import { rowText, type ParameterRow, type ParameterSpec } from '../plot/parameters';
import { SIGNS, wt } from '../../text/calculator-workspace';
import type { Names } from '../names';
import { isFailure, isValue, type Failure, type RowOutput } from '../types';
import { Cell, type Typing } from './Cell';
import { Digits, Result } from './Result';
import type { Offer } from './reading';
import { VALUE_ROWS } from './sheet';
import { Slider } from './Slider';
import type { CalculatorExpression } from './state';
import { problemWords } from './words';
import { PART } from './parts';

const THETA = 'theta';

/** What stands at the right end of a row. */
export type Shown =
  | { readonly kind: 'none' }
  | { readonly kind: 'value'; readonly value: number }
  | { readonly kind: 'problem'; readonly failure: Failure };

/** What a row shows of its output: a number, a problem, or nothing (a curve, a definition, a number it only states). */
export function shownOf(row: CalculatorExpression, output: RowOutput | undefined, curve: boolean, stated: boolean, offered: boolean): Shown {
  if (!row.text.trim() || curve || !output) return { kind: 'none' };
  if (isValue(output.result)) return stated ? { kind: 'none' } : { kind: 'value', value: output.result.value };
  if (isFailure(output.result)) {
    // A letter without a value is offered a slider instead of being called a problem.
    if (offered && output.result.code === 'unknownName') return { kind: 'none' };
    return { kind: 'problem', failure: output.result };
  }
  return { kind: 'none' };
}

export interface RowHandlers {
  readonly onText: (id: string, text: string) => void;
  readonly onEnter: (id: string) => void;
  readonly onMove: (id: string, direction: 'up' | 'down', x: number) => void;
  readonly onEmptyBackspace: (id: string) => void;
  readonly onFocus: (id: string) => void;
  readonly onBlur: (id: string) => void;
  readonly onDot: (id: string) => void;
  readonly onDotDown: (id: string, event: PointerEvent) => void;
  readonly onDelete: (id: string) => void;
  readonly onMenu: (id: string, opener: Element) => void;
  readonly onOffer: (id: string, name: string) => void;
  readonly onFraction: (id: string) => void;
  readonly onSlide: (id: string, text: string) => void;
  readonly onSlideDone: () => void;
  readonly onRange: (spec: ParameterSpec) => void;
  readonly onValueCell: (id: string, index: number, text: string) => void;
  readonly onTyping: (typing: Typing) => void;
  readonly fieldRef: (id: string, handle: MathFieldHandle | null) => void;
}

export interface RowProps {
  readonly row: CalculatorExpression;
  readonly number: number;
  readonly idPrefix: string;
  /** The row's colour as CSS. */
  readonly colour: string;
  readonly curve: boolean;
  readonly shown: Shown;
  /** The row has the caret. */
  readonly caret: boolean;
  /** The mark of a problem is drawn: the row was left, or nothing was typed for a moment. */
  readonly marked: boolean;
  /** False for the one empty row of an empty calculator: there is nothing to take away. */
  readonly removable: boolean;
  readonly kind: RowOutput['kind'] | undefined;
  readonly asFraction: boolean;
  readonly slider: { readonly row: ParameterRow; readonly spec: ParameterSpec } | undefined;
  readonly offers: readonly Offer[];
  /** The row can be shown as a table of values. */
  readonly isFunction: boolean;
  /** Its table of values, when it is shown: the x's typed and what the function gives at each. */
  readonly values: { readonly xs: readonly string[]; readonly ys: readonly (number | null)[] } | undefined;
  /** What the rows define, for the field. */
  readonly names: Names;
  readonly systemKeyboard: boolean;
  readonly handlers: RowHandlers;
  readonly itemRef?: Ref<HTMLLIElement>;
}

/**
 * One row (#717): its dot, the formula, and at its right end the number it has. Under it, whatever belongs to it: the
 * slider of the letter it states, the letters it lacks, its table of values, or a few words once it was left unfinished.
 */
export function Row({ row, number, idPrefix, colour, curve, shown, caret, marked, removable, kind, asFraction, slider, offers, isFunction, values, names, systemKeyboard, handlers, itemRef }: RowProps) {
  const fieldId = `${idPrefix}-field-${row.id}`;
  const noteId = `${idPrefix}-note-${row.id}`;
  const wordsId = `${idPrefix}-words-${row.id}`;
  const described = [noteId, wordsId].join(' ');
  const problem = shown.kind === 'problem' ? shown.failure : null;
  const words = problem && !caret ? problemWords(problem, row.text, kind ?? 'invalid') : null;
  const xs = values ? [...values.xs, ...(values.xs.length < VALUE_ROWS ? [''] : [])] : [];
  return <li class="WkRow" ref={itemRef} data-row={row.id} data-caret={caret ? '' : undefined} data-curve={curve ? '' : undefined}
    data-hidden={row.visible ? undefined : ''} data-problem={problem && marked ? problem.code : undefined} data-tools={caret && isFunction && removable ? 2 : undefined}>
    <div class="WkRow__line">
      {/* The dot shows and hides the curve; dragged, it carries the row to another place. */}
      <button type="button" class="WkRow__dot" style={{ '--wk-curve': colour }} aria-label={wt(curve ? 'showCurve' : 'handle', { number })}
        aria-pressed={curve ? row.visible : undefined} data-part={PART.dot}
        onPointerDown={event => handlers.onDotDown(row.id, event)} onClick={() => handlers.onDot(row.id)}>
        <span class="WkRow__dotMark" />
      </button>
      <div class="WkRow__field">
        <MathField id={fieldId} text={row.text} names={names} label={wt('rowLabel', { number })} problem={problem && marked ? problem.span : null}
          systemKeyboard={systemKeyboard} describedBy={described} ref={handle => handlers.fieldRef(row.id, handle)}
          onText={text => handlers.onText(row.id, text)} onEnter={() => handlers.onEnter(row.id)}
          onMove={(direction, x) => handlers.onMove(row.id, direction, x)} onEmptyBackspace={() => handlers.onEmptyBackspace(row.id)}
          onFocus={() => handlers.onFocus(row.id)} onBlur={() => handlers.onBlur(row.id)} />
      </div>
      <div class="WkRow__end" id={noteId}>
        {shown.kind === 'value' ? <Result value={shown.value} asFraction={asFraction} onToggle={() => handlers.onFraction(row.id)} /> : null}
        {problem && marked ? <span class="WkRow__mark" data-part={PART.mark} aria-hidden={words ? 'true' : undefined} role={words ? undefined : 'img'}
          aria-label={words ? undefined : problemWords(problem, row.text, kind ?? 'invalid')}><Icon icon="warning" /></span> : null}
      </div>
      <div class="WkRow__tools">
        {caret && isFunction ? <button type="button" class="WkTool" data-part={PART.menu} aria-label={wt('rowMenu', { number })} aria-haspopup="menu"
          onMouseDown={event => event.preventDefault()} onClick={event => handlers.onMenu(row.id, event.currentTarget)}><Icon icon="more" /></button> : null}
        {caret && removable ? <button type="button" class="WkTool" data-part={PART.delete} aria-label={wt('deleteRow', { number })}
          onMouseDown={event => event.preventDefault()} onClick={() => handlers.onDelete(row.id)}><Icon icon="close" /></button> : null}
      </div>
    </div>
    {slider ? <div class="WkRow__under">
      <Slider name={slider.row.name} value={slider.row.value} spec={slider.spec} systemKeyboard={systemKeyboard} onTyping={handlers.onTyping}
        onValue={value => handlers.onSlide(row.id, rowText(slider.row.name, value, slider.spec))} onDone={handlers.onSlideDone} onRange={handlers.onRange} />
    </div> : null}
    {offers.length ? <div class="WkRow__under WkRow__offers">
      {offers.map(offer => <button key={offer.name} type="button" class="WkChip" data-offer={offer.name} aria-label={wt('offer', { name: offer.name })}
        onMouseDown={event => event.preventDefault()} onClick={() => handlers.onOffer(row.id, offer.name)}>
        <span class="WkChip__letter">{offer.name === THETA ? SIGNS.theta : offer.name}</span>
      </button>)}
    </div> : null}
    {values ? <div class="WkRow__under">
      <div class="WkValues" role="group" aria-label={wt('valuesOf', { number })}>
        <span class="WkValues__head" aria-hidden="true">{wt('x')}</span>
        <span class="WkValues__head" aria-hidden="true">{wt('y')}</span>
        {xs.map((x, index) => [
          <Cell key={index * 2} class="WkValues__x" value={x} label={wt('cell', { column: wt('x'), row: index + 1 })} systemKeyboard={systemKeyboard}
            onTyping={handlers.onTyping} onValue={text => handlers.onValueCell(row.id, index, text)}
            onEnter={() => (document.querySelector<HTMLElement>(`[data-row="${CSS.escape(row.id)}"] .WkValues__x[data-at="${index + 1}"]`))?.focus()}
            inputRef={element => { if (element) element.dataset.at = String(index); }} />,
          <span key={index * 2 + 1} class="WkValues__y" data-at={index}>
            {index < (values.ys.length) && values.ys[index] !== null && values.ys[index] !== undefined ? <Digits value={values.ys[index]!} />
              : x.trim() ? <span class="WkValues__none">{SIGNS.dash}</span> : null}
          </span>
        ])}
      </div>
    </div> : null}
    <span class="WkRow__away" aria-hidden="true"><Icon icon="trash" /></span>
    {words ? <p class="WkRow__words" id={wordsId} data-part={PART.words}>{words}</p> : null}
  </li>;
}
