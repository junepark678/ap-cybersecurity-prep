import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Disclosure, IconButton, Segmented, TextButton } from '../../components';
import { calculatorText, ct } from '../../text/calculator';
import { LIMITS } from '../limits';
import { isDefined, isFailure, isValue, type Angle, type Failure } from '../types';
import { applyKey, field } from './editing';
import { useEvaluation } from './evaluation';
import { ExpressionRow, type RowHandlers, type RowPart } from './ExpressionRow';
import { describeOutput } from './format';
import { History } from './History';
import { Keypad } from './Keypad';
import type { KeyAction } from './keys';
import { canAddExpression, type CalculatorMode } from './state';
import type { CalculatorStore } from './store';
import './Workspace.css';

export interface CalculatorWorkspaceProps {
  readonly store: CalculatorStore;
  /** Prefix of every DOM id inside the workspace; unique on the page. */
  readonly id?: string;
  /**
   * The graph slot: where the graph panel of #348 mounts. It is drawn in graphing mode only, above the expressions.
   * Without it, graphing mode shows the expressions alone.
   */
  readonly graphPanel?: ComponentChildren;
  /** Put focus in the expression the keypad types into when the workspace mounts. */
  readonly autoFocus?: boolean;
}

/** Re-renders on every change of the store. */
function useStore(store: CalculatorStore): void {
  const [, setVersion] = useState(0);
  useEffect(() => store.subscribe(() => setVersion(version => version + 1)), [store]);
}

/**
 * One polite status region that stays mounted (so every message is announced), and the function that says a message.
 * Saying the same words twice alternates a trailing no-break space, so the second is announced too.
 */
function useAnnouncer(): [string, (message: string) => void] {
  const [message, setMessage] = useState('');
  return [message, next => setMessage(previous => previous === next ? `${next} ` : next)];
}

type FocusRequest = { readonly id: string; readonly part: RowPart; readonly start?: number; readonly end?: number };

const isUndo = (event: KeyboardEvent) => (event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey && event.key.toLowerCase() === 'z';
const isRedo = (event: KeyboardEvent) => (event.ctrlKey || event.metaKey) && !event.altKey &&
  ((event.shiftKey && event.key.toLowerCase() === 'z') || (!event.shiftKey && event.key.toLowerCase() === 'y'));
const COMPACT = 'compact';
/** A DOM id inside this workspace: the workspace's prefix and a part. */
const within = (prefix: string, part: string) => `${prefix}-${part}`;
const plain = (event: KeyboardEvent) => !event.altKey && !event.ctrlKey && !event.metaKey && !event.shiftKey;

/**
 * The calculator workspace (#347): editable expression rows over one evaluation session, an angle unit, the modes the
 * module allows, undo and redo, clear, the scientific keypad and the history of committed results.
 *
 * Physical keyboard: type in an expression; Enter goes to the next expression (adding one after a filled last row) and
 * announces the result; Up and Down move between expressions; Alt+Up and Alt+Down move the expression itself;
 * Backspace in an empty expression deletes it; Ctrl+Z (Cmd+Z), Ctrl+Shift+Z and Ctrl+Y undo and redo for the whole
 * workspace, including keypad input. Every change is said once in the status region.
 */
export function CalculatorWorkspace({ store, id: idPrefix = 'calculator', graphPanel, autoFocus = false }: CalculatorWorkspaceProps) {
  useStore(store);
  const { state } = store;
  const { expressions } = state;
  const evaluation = useEvaluation(expressions, state.angle);
  const inputs = useRef(new Map<string, HTMLInputElement>());
  const selections = useRef(new Map<string, { start: number; end: number }>());
  const root = useRef<HTMLElement>(null);
  const [targetId, setTargetId] = useState<string | null>(null);
  const [message, announce] = useAnnouncer();
  const [keypadOpen, setKeypadOpen] = useState(true);
  const [historyOpen, setHistoryOpen] = useState(false);
  const focusRequest = useRef<FocusRequest | null>(null);
  const committed = useRef<string[]>([]);

  const target = expressions.find(item => item.id === targetId) ?? expressions[0]!;
  const numberOf = (rowId: string) => expressions.findIndex(item => item.id === rowId) + 1;
  const canAdd = canAddExpression(state);

  const requestFocus = (request: FocusRequest) => { focusRequest.current = request; };
  useLayoutEffect(() => {
    const request = focusRequest.current;
    if (!request) return;
    focusRequest.current = null;
    const row = root.current?.querySelector(`[data-row="${CSS.escape(request.id)}"]`);
    const element = request.part === 'input' ? inputs.current.get(request.id)
      : row?.querySelector<HTMLElement>(`[data-part="${request.part}"], [data-part-wrap="${request.part}"] button`);
    if (!element) return;
    element.focus();
    if (element instanceof HTMLInputElement) {
      const end = request.end ?? request.start ?? element.value.length;
      const start = request.start ?? end;
      element.setSelectionRange(start, end);
      selections.current.set(request.id, { start, end });
    }
  });

  useEffect(() => {
    if (autoFocus) requestFocusNow(target.id);
    // Once, on mount.
  }, []);
  function requestFocusNow(rowId: string) {
    const input = inputs.current.get(rowId);
    if (!input) return;
    input.focus();
    const end = input.value.length;
    input.setSelectionRange(end, end);
  }

  // Enter announces the row's result and records it in the history once the evaluation answers the current inputs.
  // Several Enters can come before that (fast typing); each is recorded, and the last one is announced.
  useEffect(() => {
    if (!committed.current.length || !evaluation.current) return;
    const rows = committed.current;
    committed.current = [];
    let said = '';
    for (const rowId of rows) {
      const row = expressions.find(item => item.id === rowId);
      const output = evaluation.outputs.get(rowId);
      if (!row || !output || !row.visible) continue;
      const description = describeOutput(output, row.text);
      if (!description) continue;
      said = ct('announceValue', { number: numberOf(rowId), result: description });
      if (isValue(output.result) || isDefined(output.result)) store.record(row.text, description);
    }
    if (said) announce(said);
  });

  function remember(rowId: string, input: HTMLInputElement) {
    selections.current.set(rowId, { start: input.selectionStart ?? input.value.length, end: input.selectionEnd ?? input.value.length });
  }

  function enter(rowId: string, keepFocus: boolean) {
    store.checkpoint();
    committed.current = [...committed.current, rowId];
    const index = expressions.findIndex(item => item.id === rowId);
    const row = expressions[index];
    if (!row) return;
    let next: string | null = expressions[index + 1]?.id ?? null;
    if (!next && row.text.trim()) {
      next = store.add(rowId);
      if (!next) announce(ct('announceLimit', { limit: LIMITS.maxRows }));
    }
    if (!next) return;
    setTargetId(next);
    if (!keepFocus) requestFocus({ id: next, part: 'input' });
  }

  function undo(focusRow: boolean) {
    const restore = store.undo();
    if (!restore) { announce(calculatorText.announceNothingToUndo); return; }
    afterTravel(restore.id, restore.caret, focusRow);
    announce(calculatorText.announceUndo);
  }
  function redo(focusRow: boolean) {
    const restore = store.redo();
    if (!restore) { announce(calculatorText.announceNothingToRedo); return; }
    afterTravel(restore.id, restore.caret, focusRow);
    announce(calculatorText.announceRedo);
  }
  function afterTravel(rowId: string | null, caret: number | null, focusRow: boolean) {
    const rows = store.state.expressions;
    const restored = rowId && rows.some(item => item.id === rowId) ? rowId
      : rows.some(item => item.id === targetId) ? targetId! : rows[0]!.id;
    setTargetId(restored);
    if (focusRow) requestFocus({ id: restored, part: 'input', ...(caret === null || restored !== rowId ? {} : { start: caret }) });
  }

  function press(action: KeyAction, pointer: boolean) {
    const rowId = target.id;
    if (action.kind === 'enter') {
      const input = inputs.current.get(rowId);
      enter(rowId, !pointer && document.activeElement !== input);
      return;
    }
    const input = inputs.current.get(rowId);
    const focused = !!input && document.activeElement === input;
    const saved = focused ? { start: input.selectionStart, end: input.selectionEnd } : selections.current.get(rowId);
    const next = applyKey(field(target.text, saved?.start, saved?.end), action);
    selections.current.set(rowId, { start: next.start, end: next.end });
    store.edit(rowId, next.text);
    if (focused || pointer) {
      requestFocus({ id: rowId, part: 'input', start: next.start, end: next.end });
      if (next.text === target.text && input) {
        // The text did not change (a caret move), so nothing re-renders: place the caret now.
        input.focus();
        input.setSelectionRange(next.start, next.end);
        focusRequest.current = null;
      }
    } else if (next.text !== target.text) {
      announce(next.text ? ct('announceTyped', { number: numberOf(rowId), text: next.text }) : ct('announceEmpty', { number: numberOf(rowId) }));
    }
  }

  function remove(rowId: string, part: RowPart = 'input') {
    const number = numberOf(rowId);
    const next = store.remove(rowId);
    if (!next) return;
    setTargetId(next);
    requestFocus({ id: next, part });
    announce(ct('announceDeleted', { number }));
  }

  const handlers: RowHandlers = {
    onInput(rowId, input) {
      store.edit(rowId, input.value);
      remember(rowId, input);
    },
    onFocus(rowId, input) {
      if (rowId !== target.id) store.checkpoint();
      setTargetId(rowId);
      remember(rowId, input);
    },
    onSelection: remember,
    onBeforeInput(_rowId, event) {
      // The browser's own undo (its Edit menu) would only know part of the history: route it to the workspace's.
      if (event.inputType === 'historyUndo' || event.inputType === 'historyRedo') {
        event.preventDefault();
        if (event.inputType === 'historyUndo') undo(true); else redo(true);
      }
    },
    onKeyDown(rowId, event) {
      const input = event.currentTarget as HTMLInputElement;
      const index = expressions.findIndex(item => item.id === rowId);
      if (isUndo(event)) { event.preventDefault(); undo(true); return; }
      if (isRedo(event)) { event.preventDefault(); redo(true); return; }
      if (event.isComposing) return;
      if (event.key === 'Enter' && plain(event)) {
        event.preventDefault();
        enter(rowId, false);
        return;
      }
      if ((event.key === 'ArrowUp' || event.key === 'ArrowDown') && event.altKey && !event.ctrlKey && !event.metaKey && !event.shiftKey) {
        event.preventDefault();
        const position = store.move(rowId, event.key === 'ArrowUp' ? -1 : 1);
        if (position !== null) {
          requestFocus({ id: rowId, part: 'input', start: input.selectionStart ?? undefined, end: input.selectionEnd ?? undefined });
          announce(ct('announceMoved', { number: position }));
        }
        return;
      }
      if ((event.key === 'ArrowUp' || event.key === 'ArrowDown') && plain(event)) {
        const other = expressions[index + (event.key === 'ArrowUp' ? -1 : 1)];
        if (!other) return;
        event.preventDefault();
        store.checkpoint();
        setTargetId(other.id);
        requestFocus({ id: other.id, part: 'input' });
        // Focus moves without a render when nothing else changed.
        inputs.current.get(other.id)?.focus();
        return;
      }
      if (event.key === 'Backspace' && plain(event) && input.value === '' && expressions.length > 1) {
        event.preventDefault();
        const previous = expressions[index - 1] ?? expressions[index + 1]!;
        const number = numberOf(rowId);
        store.remove(rowId);
        setTargetId(previous.id);
        requestFocus({ id: previous.id, part: 'input' });
        announce(ct('announceDeleted', { number }));
      }
    },
    onToggle(rowId) {
      const visible = store.toggleVisible(rowId);
      if (visible === null) return;
      announce(ct(visible ? 'announceShown' : 'announceHidden', { number: numberOf(rowId) }));
    },
    onMove(rowId, by) {
      const position = store.move(rowId, by);
      if (position === null) return;
      requestFocus({ id: rowId, part: by === -1 ? 'up' : 'down' });
      announce(ct('announceMoved', { number: position }));
    },
    onDelete(rowId) { remove(rowId, 'delete'); },
    onSelectProblem(rowId, failure: Failure) {
      const input = inputs.current.get(rowId);
      if (!input) return;
      const length = input.value.length;
      const start = Math.min(failure.span.start, length);
      const end = Math.min(Math.max(failure.span.end, start), length);
      input.focus();
      input.setSelectionRange(start, end);
      selections.current.set(rowId, { start, end });
      setTargetId(rowId);
    }
  };

  function add() {
    const last = expressions[expressions.length - 1]!.id;
    const added = store.add(last);
    if (!added) { announce(ct('announceLimit', { limit: LIMITS.maxRows })); return; }
    setTargetId(added);
    requestFocus({ id: added, part: 'input' });
    announce(ct('announceAdded', { number: expressions.length + 1 }));
  }

  function clearAll() {
    const fresh = store.clearAll();
    setTargetId(fresh);
    requestFocus({ id: fresh, part: 'input' });
    announce(calculatorText.announceCleared);
  }

  function setAngle(angle: Angle) {
    store.setAngle(angle);
    announce(ct('announceAngle', { unit: angle === 'degrees' ? calculatorText.degrees : calculatorText.radians }));
  }

  function setMode(mode: CalculatorMode) {
    store.setMode(mode);
    announce(ct('announceMode', { mode: mode === 'graphing' ? calculatorText.modeGraphing : calculatorText.modeScientific }));
  }

  function reuse(text: string) {
    const added = store.add(target.id, text);
    if (!added) { announce(ct('announceLimit', { limit: LIMITS.maxRows })); return; }
    setTargetId(added);
    announce(ct('announceHistoryAdded', { number: numberOf(target.id) + 1 }));
  }

  const failures = expressions.filter(item => {
    const output = evaluation.outputs.get(item.id);
    return item.visible && output && isFailure(output.result);
  }).length;

  return <section class="Calc" ref={root} id={idPrefix} aria-label={calculatorText.workspace} data-mode={state.mode}
    data-angle={state.angle} data-failures={failures}>
    {store.resetNotice ? <div class="Calc__notice" role="note">
      <p class="Calc__noticeText">{calculatorText.resetNotice}</p>
      <TextButton variant="link" onClick={() => store.dismissNotice()}>{calculatorText.dismiss}</TextButton>
    </div> : null}

    <div class="Calc__toolbar" role="group" aria-label={calculatorText.controls}>
      {store.modes.length > 1 ? <Segmented name={within(idPrefix, 'mode')} legend={calculatorText.mode} hideLegend size={COMPACT}
        options={[{ value: 'scientific', label: calculatorText.modeScientific }, { value: 'graphing', label: calculatorText.modeGraphing }]}
        value={state.mode} onChange={setMode} /> : null}
      <Segmented name={within(idPrefix, 'angle')} legend={calculatorText.angle} hideLegend size={COMPACT}
        options={[{ value: 'radians', label: calculatorText.radians }, { value: 'degrees', label: calculatorText.degrees }]}
        value={state.angle} onChange={setAngle} />
      <div class="Calc__edits">
        <IconButton icon="undo" label={calculatorText.undo} disabled={!store.canUndo} onClick={() => undo(false)} />
        <IconButton icon="redo" label={calculatorText.redo} disabled={!store.canRedo} onClick={() => redo(false)} />
        <TextButton variant="danger" onClick={clearAll}>{calculatorText.clearAll}</TextButton>
      </div>
    </div>

    {state.mode === 'graphing' && graphPanel ? <section class="Calc__graph" aria-label={calculatorText.graph}>{graphPanel}</section> : null}

    <ol class="Calc__rows" aria-label={calculatorText.expressions}>
      {expressions.map((expression, index) => <ExpressionRow key={expression.id} expression={expression} number={index + 1}
        total={expressions.length} output={evaluation.outputs.get(expression.id)} current={evaluation.current}
        target={expression.id === target.id} idPrefix={idPrefix} handlers={handlers}
        inputRef={(rowId, element) => { if (element) inputs.current.set(rowId, element); else inputs.current.delete(rowId); }} />)}
    </ol>

    <div class="Calc__add">
      <TextButton icon="plus" disabled={!canAdd} onClick={add}>{calculatorText.addExpression}</TextButton>
      <p class="Calc__hint">{canAdd ? calculatorText.keysHint : ct('rowLimit', { limit: LIMITS.maxRows })}</p>
    </div>

    <div class="Calc__keypadArea">
      <Disclosure open={keypadOpen} onToggle={() => setKeypadOpen(open => !open)} controls={within(idPrefix, 'keypad')}>{calculatorText.keypad}</Disclosure>
      <div id={within(idPrefix, 'keypad')} hidden={!keypadOpen}>
        {keypadOpen ? <Keypad target={numberOf(target.id)} idPrefix={idPrefix} onPress={press} /> : null}
      </div>
    </div>

    <History entries={store.history} open={historyOpen} idPrefix={idPrefix} canReuse={canAdd}
      onToggle={() => setHistoryOpen(open => !open)} onReuse={entry => reuse(entry.text)} onClear={() => store.clearHistory()} />

    <div class="Calc__sr" role="status" aria-live="polite">{message}</div>
  </section>;
}
