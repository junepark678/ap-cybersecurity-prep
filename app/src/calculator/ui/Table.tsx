import type { Ref } from 'preact';
import { Icon } from '../../components';
import type { FitResult, FittedModel } from '../fit/fit';
import { DATA_ROWS } from '../fit/state';
import { SIGNS, wt } from '../../text/calculator-workspace';
import { Cell, type Typing } from './Cell';
import { numberText } from './numbers';
import { cellNumber, type FitLine } from './reading';
import { Digits } from './Result';
import type { DataTable } from './sheet';
import { PART } from './parts';

export interface TableHandlers {
  readonly onCell: (id: string, row: number, column: 0 | 1, text: string) => void;
  readonly onFocus: (id: string) => void;
  /** `left`: the caret went out of the table, and not to another of its cells. */
  readonly onBlur: (id: string, left: boolean) => void;
  readonly onDot: (id: string) => void;
  readonly onDotDown: (id: string, event: PointerEvent) => void;
  readonly onDelete: (id: string) => void;
  readonly onFit: (id: string, opener: Element) => void;
  /** The caret leaves the table at its top or bottom. */
  readonly onLeave: (id: string, direction: 'up' | 'down') => void;
  readonly onTyping: (typing: Typing) => void;
}

export interface TableProps {
  readonly table: DataTable;
  readonly number: number;
  readonly colour: string;
  readonly caret: boolean;
  readonly fit: FitLine | undefined;
  readonly systemKeyboard: boolean;
  readonly handlers: TableHandlers;
  readonly itemRef?: Ref<HTMLLIElement>;
}

const DIGITS = 5;

/** One term of a fitted equation: its sign, its size and what it multiplies. */
interface Term { readonly value: number; readonly unit: 'x2' | 'x' | '' }

/** A coefficient: five digits, in brackets where it has a power of ten. */
function Coefficient({ value }: { value: number }) {
  const text = numberText(value, DIGITS);
  return text.includes(SIGNS.times) ? <span>({<Digits value={value} digits={DIGITS} />})</span> : <Digits value={value} digits={DIGITS} />;
}

/** `f(x) = 1.5x − 0.2`, as a person writes it: no 1 before x, no term of 0, a real minus between the terms. */
function Equation({ name, fit }: { name: string; fit: FittedModel }) {
  const head = <><span class="WkMath__name">{name}</span>(<span class="WkMath__name">{wt('x')}</span>) {SIGNS.equals} </>;
  if (fit.model === 'exponential') {
    return <span class="WkMath">{head}<Coefficient value={fit.a} /> {SIGNS.dot} <Coefficient value={fit.b} /><sup class="WkMath__name">{wt('x')}</sup></span>;
  }
  const all: Term[] = fit.model === 'linear' ? [{ value: fit.m, unit: 'x' }, { value: fit.b, unit: '' }]
    : [{ value: fit.a, unit: 'x2' }, { value: fit.b, unit: 'x' }, { value: fit.c, unit: '' }];
  const rounded = all.map(term => ({ ...term, value: Number(term.value.toPrecision(DIGITS)) }));
  const terms = rounded.filter(term => term.value !== 0);
  if (!terms.length) return <span class="WkMath">{head}<Digits value={0} /></span>;
  return <span class="WkMath">{head}{terms.map((term, index) => {
    const size = Math.abs(term.value);
    const sign = term.value < 0 ? (index ? ` ${SIGNS.minus} ` : SIGNS.minus) : index ? ' + ' : '';
    return <span key={term.unit}>{sign}{size === 1 && term.unit ? null : <Coefficient value={size} />}
      {term.unit ? <span class="WkMath__name">{wt('x')}</span> : null}{term.unit === 'x2' ? <sup>2</sup> : null}</span>;
  })}</span>;
}

/** Why a table has no fit, in a few words. */
function fitWords(result: FitResult): string | null {
  if (result.status === 'fit') return null;
  if (result.status === 'empty') return wt('needsPoints');
  if (result.issues.some(issue => issue.code === 'positive')) return wt('needsPositive');
  if (result.issues.some(issue => issue.code === 'insufficientData' || issue.code === 'missing' || issue.code === 'numeric')) return wt('needsPoints');
  return wt('noFitFound');
}

const MODEL_WORD = { linear: 'linear', quadratic: 'quadratic', exponential: 'exponential' } as const;

/**
 * A table (#717): typed into like a sheet, its points drawn in its colour. Enter and the arrows go from cell to cell,
 * and the last line is always empty, to go on in. "Fit" puts a curve through the points, with its equation and r².
 */
export function Table({ table, number, colour, caret, fit, systemKeyboard, handlers, itemRef }: TableProps) {
  const lines = table.rows.length < DATA_ROWS && table.rows[table.rows.length - 1]!.some(cell => cell.trim() !== '')
    ? [...table.rows, ['', ''] as const] : table.rows;
  const go = (row: number, column: number): boolean => {
    const cell = document.querySelector<HTMLInputElement>(`[data-table="${CSS.escape(table.id)}"] [data-cell="${row}:${column}"]`);
    if (!cell) return false;
    cell.focus();
    cell.select();
    return true;
  };
  const edge = (row: number, column: 0 | 1) => (direction: 'up' | 'down' | 'left' | 'right') => {
    if (direction === 'left') { if (column === 1) go(row, 0); else if (row > 0) go(row - 1, 1); return; }
    if (direction === 'right') { if (column === 0) go(row, 1); else go(row + 1, 0); return; }
    if (!go(row + (direction === 'up' ? -1 : 1), column)) handlers.onLeave(table.id, direction);
  };
  const words = fit ? fitWords(fit.result) : null;
  return <li class="WkRow WkRow--table" ref={itemRef} tabIndex={-1} data-table={table.id} data-caret={caret ? '' : undefined} data-hidden={table.visible ? undefined : ''}>
    <div class="WkRow__line">
      <button type="button" class="WkRow__dot WkRow__dot--points" style={{ '--wk-curve': colour }} aria-label={wt('showPoints', { number })}
        aria-pressed={table.visible} data-part={PART.dot} onPointerDown={event => handlers.onDotDown(table.id, event)} onClick={() => handlers.onDot(table.id)}>
        <span class="WkRow__dotMark" />
      </button>
      <div class="WkTable" role="group" aria-label={wt('tableLabel', { number })}
        onFocusCapture={() => handlers.onFocus(table.id)} onBlurCapture={event => handlers.onBlur(table.id, !(event.relatedTarget instanceof Node && event.currentTarget.contains(event.relatedTarget)))}>
        <span class="WkTable__head" aria-hidden="true">{wt('x')}</span>
        <span class="WkTable__head" aria-hidden="true">{wt('y')}</span>
        {lines.map((pair, row) => ([0, 1] as const).map(column => <Cell key={`${row}:${column}`} class="WkTable__cell" value={pair[column]}
          label={wt('cell', { column: wt(column === 0 ? 'x' : 'y'), row: row + 1 })} systemKeyboard={systemKeyboard} onTyping={handlers.onTyping}
          invalid={pair[column].trim() !== '' && cellNumber(pair[column]) === null}
          onValue={text => handlers.onCell(table.id, row, column, text)}
          onEnter={() => { if (column === 0) go(row, 1); else if (!go(row + 1, 0)) handlers.onLeave(table.id, 'down'); }}
          onEdge={edge(row, column)} inputRef={element => { if (element) element.dataset.cell = `${row}:${column}`; }} />))}
      </div>
      <div class="WkRow__tools">
        {caret ? <button type="button" class="WkTool" data-part={PART.delete} aria-label={wt('deleteRow', { number })}
          onMouseDown={event => event.preventDefault()} onClick={() => handlers.onDelete(table.id)}><Icon icon="close" /></button> : null}
      </div>
    </div>
    <div class="WkRow__under WkTable__fit">
      <button type="button" class="WkChip WkChip--word" data-part={PART.fit} aria-haspopup="menu"
        onMouseDown={event => event.preventDefault()} onClick={event => handlers.onFit(table.id, event.currentTarget)}>
        {table.model === null ? wt('fit') : wt(MODEL_WORD[table.model])}
        <Icon icon="chevron-down" class="WkChip__more" />
      </button>
      {fit?.result.status === 'fit' ? <span class="WkTable__equation" data-part={PART.equation}>
        <Equation name={fit.name} fit={fit.result.fit} />
        {fit.result.fit.r2 !== null ? <span class="WkTable__r2" data-part={PART.r2}>{wt('r2')} {SIGNS.equals} <Digits value={fit.result.fit.r2} digits={4} /></span> : null}
      </span> : null}
      {words ? <span class="WkRow__words" data-part={PART.words}>{words}</span> : null}
    </div>
  </li>;
}
