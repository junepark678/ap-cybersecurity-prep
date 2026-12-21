import { useLayoutEffect, useMemo, useRef } from 'preact/hooks';
import {
  fitCell, fitDistinct, fitEqual, fitMissing, fitNumeric, fitPositive, fitPrediction, fitSingular, fitText
} from '../../text/fit';
import { fitRows, readNumber, type FittedModel, type Issue } from '../fit/fit';
import { CELL_LENGTH, DATA_ROWS, EMPTY_ROW, MODELS, type DataRow, type FitTableState, type Model } from '../fit/state';
import { historyInputAction, historyShortcut, type HistoryAction } from './editing';
import { formatValue } from './format';
import './FitTable.css';

const FIELD = { inputMode: 'decimal', autoComplete: 'off', spellCheck: false, maxLength: CELL_LENGTH } as const;
const SCOPE = { col: 'col', row: 'row' } as const;
const COLUMNS = ['x', 'y'] as const;
const FORMULAS = { linear: fitText.linearFormula, quadratic: fitText.quadraticFormula, exponential: fitText.exponentialFormula };

function message(issue: Issue): string {
  switch (issue.code) {
    case 'missing': return fitMissing(issue.row, issue.column);
    case 'numeric': return fitNumeric(issue.row, issue.column);
    case 'positive': return fitPositive(issue.rows);
    case 'insufficientData': return fitDistinct(issue.count);
    case 'illConditioned': return issue.reason === 'equalX' ? fitEqual : fitSingular;
    case 'overflow': return fitText.outsideRange;
  }
}

function FitValues({ fit }: { fit: FittedModel }) {
  const values: readonly (readonly [string, number | null])[] = fit.model === 'linear'
    ? [[fitText.m, fit.m], [fitText.b, fit.b], [fitText.r, fit.r], [fitText.r2, fit.r2]]
    : [[fitText.a, fit.a], [fitText.b, fit.b], ...(fit.model === 'quadratic'
      ? [[fitText.c, fit.c], [fitText.R2, fit.r2]] as const
      : [[fitText.logR2, fit.r2]] as const)];
  return <dl class="CalcFit__values">
    {values.map(([label, value]) => <div key={label}>
      <dt>{label}</dt>
      <dd>{value === null ? fitText.undefined : formatValue(value)}</dd>
    </div>)}
  </dl>;
}

function predictionText(fit: FittedModel, text: string): string {
  if (!text.trim()) return '';
  const x = readNumber(text);
  if (x === null) return fitText.invalidPrediction;
  const y = fit.predict(x);
  return Number.isFinite(y) ? fitPrediction(formatValue(y)) : fitText.outsideRange;
}

export function FitTable({ table, onChange, onHistory }: {
  table: FitTableState;
  onChange: (table: FitTableState) => void;
  onHistory?: (action: HistoryAction) => void;
}) {
  const { rows, model, prediction } = table;
  const result = useMemo(() => fitRows(rows, model), [rows, model]);
  const lastRow = useRef<HTMLInputElement>(null);
  const focusNewRow = useRef(false);
  const addButton = useRef<HTMLButtonElement>(null);
  const historyTarget = useRef<HTMLElement | null>(null);

  useLayoutEffect(() => {
    if (focusNewRow.current) lastRow.current?.focus();
    // Undo can unmount the focused cell. Keep a focus target where keyboard redo works.
    else if (historyTarget.current && !historyTarget.current.isConnected) addButton.current?.focus();
    focusNewRow.current = false;
    historyTarget.current = null;
  });

  const runHistory = (action: HistoryAction | null, event: Event) => {
    if (!action) return;
    event.preventDefault();
    const target = event.target;
    if (target instanceof HTMLElement && target === document.activeElement) historyTarget.current = target;
    onHistory?.(action);
  };
  const onHistoryKey = (event: KeyboardEvent) => runHistory(historyShortcut(event), event);
  const onHistoryInput = (event: InputEvent) => runHistory(historyInputAction(event), event);

  const editField = (event: Event, input: HTMLInputElement, value: string, change: (value: string) => void) => {
    // Some native edits deliver a non-cancelable beforeinput. Never record their DOM change as a new edit.
    if (historyInputAction(event as InputEvent)) input.value = value;
    else change(input.value);
  };

  const edit = (row: number, column: number, value: string) => {
    const next = rows.map((pair, index): DataRow => {
      if (index !== row) return pair;
      return column === 0 ? [value, pair[1]] : [pair[0], value];
    });
    onChange({ ...table, rows: next });
  };

  return <details class="CalcFit">
    <summary>{fitText.title}</summary>
    <div class="CalcFit__body">
      <table class="CalcFit__table" aria-label={fitText.title}>
        <thead><tr><th scope={SCOPE.col}>{fitText.row}</th><th scope={SCOPE.col}>{fitText.x}</th><th scope={SCOPE.col}>{fitText.y}</th></tr></thead>
        <tbody>{rows.map((pair, index) => <tr key={index}>
          <th scope={SCOPE.row}>{index + 1}</th>
          {COLUMNS.map((column, col) => <td key={column}>
            <input type="text" {...FIELD} aria-label={fitCell(index + 1, column)} value={pair[col]}
              ref={index === rows.length - 1 && col === 0 ? lastRow : undefined}
              onKeyDown={onHistoryKey} onBeforeInput={event => onHistoryInput(event as InputEvent)}
              onInput={event => editField(event, event.currentTarget, pair[col]!, value => edit(index, col, value))} />
          </td>)}
        </tr>)}</tbody>
      </table>
      <button type="button" ref={addButton} disabled={rows.length >= DATA_ROWS} onKeyDown={onHistoryKey} onClick={() => {
        focusNewRow.current = true;
        onChange({ ...table, rows: [...rows, EMPTY_ROW] });
      }}>{fitText.addRow}</button>
      <label class="CalcFit__control">
        <span>{fitText.model}</span>
        <select value={model} onChange={event => onChange({ ...table, model: event.currentTarget.value as Model })}>
          {MODELS.map(kind => <option key={kind} value={kind}>{fitText[kind]}</option>)}
        </select>
      </label>
      <p class="CalcFit__formula">{FORMULAS[model]}</p>
      <div role="status">
        {result.status === 'invalid' && <ul class="CalcFit__issues">{result.issues.map(issue => {
          const text = message(issue);
          return <li key={text}>{text}</li>;
        })}</ul>}
        {result.status === 'fit' && <FitValues fit={result.fit} />}
      </div>
      <label class="CalcFit__control">
        <span>{fitText.predictAt}</span>
        <input type="text" {...FIELD} value={prediction}
          onKeyDown={onHistoryKey} onBeforeInput={event => onHistoryInput(event as InputEvent)}
          onInput={event => editField(event, event.currentTarget, prediction, value => onChange({ ...table, prediction: value }))} />
      </label>
      <output>{result.status === 'fit' ? predictionText(result.fit, prediction) : ''}</output>
    </div>
  </details>;
}
