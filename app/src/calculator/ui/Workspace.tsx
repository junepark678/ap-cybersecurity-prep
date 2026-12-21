import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Disclosure, IconButton, Segmented, TextButton } from '../../components';
import { calculatorText, ct } from '../../text/calculator';
import { readFitTable } from '../fit/state';
import { LIMITS } from '../limits';
import { isDefined, isFailure, isValue, type Angle, type Failure } from '../types';
import { applyKey, field, historyInputAction, historyShortcut, type Field } from './editing';
import { useEvaluation, type Outputs } from './evaluation';
import { ExpressionRow, type RowHandlers, type RowPart } from './ExpressionRow';
import { describeOutput } from './format';
import { FitTable } from './FitTable';
import { History } from './History';
import { Keypad } from './Keypad';
import type { KeyAction } from './keys';
import { canAddExpression, type CalculatorExpression, type CalculatorMode } from './state';
import { graphedAs, graphedRows, WorkspaceGraph } from './graph';
import type { CalculatorStore } from './store';
import './Workspace.css';

export interface CalculatorWorkspaceProps {
  readonly store: CalculatorStore;
  /** Prefix of every DOM id inside the workspace; unique on the page. */
  readonly id?: string;
  /**
   * What graphing mode draws above the expressions. By default it is the graph bound to this store (`WorkspaceGraph`:
   * the rows, the angle unit and the saved view); a host may put something else in its place, as a gallery lab does.
   */
  readonly graphPanel?: ComponentChildren;
  /** Put focus in the expression the keypad types into when the workspace mounts. */
  readonly autoFocus?: boolean;
  /**
   * Draw the mode switch of a module that allows two modes in the toolbar (the default, for a workspace on its own).
   * A host that draws the switch itself turns it off, so there is always exactly one: the frame's panel draws it in
   * its title bar (#377). The workspace says a change of mode wherever it came from.
   */
  readonly modeSwitch?: boolean;
}

/**
 * Re-renders on every change of the store. The subscription lives in a layout effect, as the evaluation does: Preact
 * ends it while it unmounts the workspace, where a passive one would last until after the next paint, so a workspace
 * that is gone is never notified.
 */
function useStore(store: CalculatorStore): void {
  const [, setVersion] = useState(0);
  useLayoutEffect(() => store.subscribe(() => setVersion(version => version + 1)), [store]);
}

/**
 * One polite status region that stays mounted (so every message is announced), and the function that says a message.
 * Saying the same words twice alternates a trailing no-break space, so the second is announced too. Messages said
 * before the region is next drawn (two commits that settle in the same turn, say) are said together, in order, so
 * none replaces another before it is heard (#350, from #437).
 */
function useAnnouncer(): [string, (message: string) => void] {
  const [message, setMessage] = useState('');
  const joining = useRef(false);
  useLayoutEffect(() => { joining.current = false; });
  return [message, next => {
    const join = joining.current;
    joining.current = true;
    setMessage(previous => join ? `${previous.trimEnd()} ${next}` : previous === next ? `${next} ` : next);
  }];
}

type FocusRequest = { readonly id: string; readonly part: RowPart; readonly start?: number; readonly end?: number };

const COMPACT = 'compact';
/** A DOM id inside this workspace: the workspace's prefix and a part. */
const within = (prefix: string, part: string) => `${prefix}-${part}`;
const plain = (event: KeyboardEvent) => !event.altKey && !event.ctrlKey && !event.metaKey && !event.shiftKey;

/** Where a keypad caret key left the caret, in words: at the start, at the end, or after a numbered character. */
function caretWords(number: number, { text, start }: Field): string {
  if (start === 0) return ct('announceCaretStart', { number });
  if (start === text.length) return ct('announceCaretEnd', { number });
  return ct('announceCaret', { number, position: start, length: text.length });
}

const NO_LABELS: ReadonlyMap<string, string> = new Map();

/**
 * The calculator workspace (#347): editable expression rows over one evaluation session, an angle unit, the modes the
 * module allows, undo and redo, clear, the scientific keypad and the history of committed results.
 *
 * Physical keyboard: type in an expression; Enter goes to the next expression (adding one after a filled last row) and
 * announces the result; Up and Down move between expressions; Alt+Up and Alt+Down move the expression itself;
 * Backspace in an empty expression deletes it; Ctrl+Z (Cmd+Z), Ctrl+Shift+Z and Ctrl+Y undo and redo for the whole
 * workspace, including keypad input. Every change is said once in the status region.
 */
export function CalculatorWorkspace({ store, id: idPrefix = 'calculator', graphPanel, autoFocus = false, modeSwitch = true }: CalculatorWorkspaceProps) {
  useStore(store);
  const { state } = store;
  const { expressions } = state;
  const evaluation = useEvaluation(expressions, state.angle);
  // Graphing mode: the rows the graph draws, by the names it gives them, so a row in x reads as graphed (#349).
  const graphing = state.mode === 'graphing';
  const graphLabels = useMemo(() => (graphing ? graphedRows(expressions, state.angle) : NO_LABELS), [graphing, expressions, state.angle]);
  const inputs = useRef(new Map<string, HTMLInputElement>());
  const selections = useRef(new Map<string, { start: number; end: number }>());
  const root = useRef<HTMLElement>(null);
  const [targetId, setTargetId] = useState<string | null>(null);
  const [message, announce] = useAnnouncer();
  const [keypadOpen, setKeypadOpen] = useState(true);
  const [historyOpen, setHistoryOpen] = useState(false);
  const focusRequest = useRef<FocusRequest | null>(null);
  /** An expression whose field's own selection must follow the keypad once this render is in place. */
  const selectionSync = useRef<string | null>(null);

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

  // New text in a field resets its selection; put back where the keypad left the caret.
  useLayoutEffect(() => {
    const rowId = selectionSync.current;
    if (!rowId) return;
    selectionSync.current = null;
    syncSelection(rowId);
  });

  useEffect(() => {
    if (autoFocus) requestFocusNow(target.id);
    // Once, on mount.
  }, []);

  // A change of mode is said once, whichever switch made it: the toolbar's own, or the panel's in its title bar.
  const saidMode = useRef(state.mode);
  useLayoutEffect(() => {
    if (saidMode.current === state.mode) return;
    saidMode.current = state.mode;
    announce(ct('announceMode', { mode: state.mode === 'graphing' ? calculatorText.modeGraphing : calculatorText.modeScientific }));
  }, [state.mode]);

  // Inputs shown that could not be computed are said once, when they fail (if a shown row has text to say it for);
  // their rows say it until the inputs change. When commits of exactly those inputs were waiting, each says it itself,
  // by its row, in its turn (`miss`): at once, or after older commits settle. So it is not said here as well (#350).
  // The evaluation knows that when the inputs fail, in the same draw, whatever order the draws, paints and slices come in.
  useLayoutEffect(() => {
    if (evaluation.failed && !evaluation.failedCommitted && store.state.expressions.some(item => item.visible && item.text.trim()))
      announce(calculatorText.resultFailed);
  }, [evaluation.failed]);

  function requestFocusNow(rowId: string) {
    const input = inputs.current.get(rowId);
    if (!input) return;
    input.focus();
    const end = input.value.length;
    input.setSelectionRange(end, end);
  }

  /**
   * Says a committed row's result and records it in the history: the row's text and visibility as they were at Enter,
   * with the answer to the inputs as they were then (`evaluation.commit`), never the result of text typed since.
   * A row that still reads as it did is named by where it is now, since it may have moved before the answer came. A
   * row deleted or edited since is named by its committed text, so the result is never said beside newer text; a
   * definition's result names what it defines (`r = 2`, `Defines f(x)`), so it is said alone.
   */
  function settle(row: CalculatorExpression, outputs: Outputs) {
    const output = outputs.get(row.id);
    if (!output || !row.visible) return;
    const now = store.state;
    const graphed = now.mode === 'graphing' ? graphedAs(output, graphedRows(now.expressions, now.angle).get(row.id)) : null;
    const description = graphed !== null ? ct('resultGraphed', { name: graphed }) : describeOutput(output, row.text);
    if (!description) return;
    const rows = store.state.expressions;
    const index = rows.findIndex(item => item.id === row.id);
    const definition = isDefined(output.result) || (output.kind === 'variable' && isValue(output.result));
    announce(index >= 0 && rows[index]!.text === row.text ? ct('announceValue', { number: index + 1, result: description })
      : definition ? description : ct('announceValueOf', { text: row.text, result: description }));
    if (isValue(output.result) || isDefined(output.result)) store.record(row.text, description);
  }

  /**
   * Says a commit that has no result to say (#350, from #437): its computation failed (again, on a row that already
   * shows the failure, too), named as `settle` names a row; or more commits waited than are kept, and it was skipped.
   */
  function miss(row: CalculatorExpression, reason: 'failed' | 'dropped') {
    if (reason === 'dropped') { announce(ct('announceSkipped', { text: row.text })); return; }
    const rows = store.state.expressions;
    const index = rows.findIndex(item => item.id === row.id);
    announce(index >= 0 && rows[index]!.text === row.text ? ct('announceValue', { number: index + 1, result: calculatorText.resultFailed })
      : ct('announceValueOf', { text: row.text, result: calculatorText.resultFailed }));
  }

  /** Gives an unfocused field the selection the keypad left in it, so focus coming back to the field finds it there. */
  function syncSelection(rowId: string) {
    const input = inputs.current.get(rowId);
    const saved = selections.current.get(rowId);
    if (!input || !saved || document.activeElement === input) return;
    if (input.selectionStart !== saved.start || input.selectionEnd !== saved.end) input.setSelectionRange(saved.start, saved.end);
  }

  function remember(rowId: string, input: HTMLInputElement) {
    selections.current.set(rowId, { start: input.selectionStart ?? input.value.length, end: input.selectionEnd ?? input.value.length });
  }

  function enter(rowId: string, keepFocus: boolean) {
    store.checkpoint();
    const rows = store.state.expressions;
    const index = rows.findIndex(item => item.id === rowId);
    const row = rows[index];
    if (!row) return;
    let next: string | null = rows[index + 1]?.id ?? null;
    if (!next && row.text.trim()) {
      next = store.add(rowId);
      if (!next) announce(ct('announceLimit', { limit: LIMITS.maxRows }));
    }
    // The commit is of every row as it stands now, the one Enter added included. Its answer is the one said and
    // recorded, even when the row is edited again before it is computed. Several Enters can wait at once. A blank or
    // hidden row has nothing to say or record, so Enter there only moves on.
    if (row.visible && row.text.trim()) {
      evaluation.commit(store.state.expressions, store.state.angle, row.id, outputs => settle(row, outputs), reason => miss(row, reason));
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
    const changed = next.text !== target.text;
    selections.current.set(rowId, { start: next.start, end: next.end });
    store.edit(rowId, next.text);
    if (focused || pointer) {
      requestFocus({ id: rowId, part: 'input', start: next.start, end: next.end });
      if (!changed && input) {
        // The text did not change (a caret move), so nothing re-renders: place the caret now.
        input.focus();
        input.setSelectionRange(next.start, next.end);
        focusRequest.current = null;
      }
      return;
    }
    // From the keyboard, focus stays on the key. The field's own selection follows the keys (at once for a caret
    // move; after the render for new text, which resets it), and each press is said, a caret move included.
    if (changed) selectionSync.current = rowId; else syncSelection(rowId);
    const number = numberOf(rowId);
    if (!changed) announce(action.kind === 'backspace' ? calculatorText.announceNothingToDelete : caretWords(number, next));
    else announce(next.text ? ct('announceTyped', { number, text: next.text }) : ct('announceEmpty', { number }));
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
      const action = historyInputAction(event);
      if (action) {
        event.preventDefault();
        if (action === 'undo') undo(true); else redo(true);
      }
    },
    onKeyDown(rowId, event) {
      const input = event.currentTarget as HTMLInputElement;
      const index = expressions.findIndex(item => item.id === rowId);
      const action = historyShortcut(event);
      if (action) {
        event.preventDefault();
        if (action === 'undo') undo(true); else redo(true);
        return;
      }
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
      // A row shown again whose inputs could not be computed says so again, as its result line does (#350, from #437).
      if (visible && evaluation.failed && store.state.expressions.find(item => item.id === rowId)?.text.trim())
        announce(calculatorText.resultFailed);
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
  }

  function reuse(text: string) {
    const added = store.add(target.id, text);
    if (!added) { announce(ct('announceLimit', { limit: LIMITS.maxRows })); return; }
    setTargetId(added);
    announce(ct('announceHistoryAdded', { number: numberOf(target.id) + 1 }));
  }

  const failures = expressions.filter(item => {
    const output = evaluation.outputs.get(item.id);
    return item.visible && output && isFailure(output.result) && graphedAs(output, graphLabels.get(item.id)) === null;
  }).length;

  return <section class="Calc" ref={root} id={idPrefix} aria-label={calculatorText.workspace} data-mode={state.mode}
    data-angle={state.angle} data-failures={failures}>
    {store.resetNotice ? <div class="Calc__notice" role="note">
      <p class="Calc__noticeText">{calculatorText.resetNotice}</p>
      <TextButton variant="link" onClick={() => store.dismissNotice()}>{calculatorText.dismiss}</TextButton>
    </div> : null}

    <div class="Calc__toolbar" role="group" aria-label={calculatorText.controls}>
      {modeSwitch && store.modes.length > 1 ? <Segmented name={within(idPrefix, 'mode')} legend={calculatorText.mode} hideLegend size={COMPACT}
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

    {state.mode === 'graphing' && <FitTable table={readFitTable(state.tables)} onChange={table => store.setFitTable(table)}
      onHistory={action => { if (action === 'undo') undo(false); else redo(false); }} />}
    {state.mode === 'graphing' ? <section class="Calc__graph" aria-label={calculatorText.graph}>{graphPanel ?? <WorkspaceGraph store={store} />}</section> : null}

    <ol class="Calc__rows" aria-label={calculatorText.expressions}>
      {expressions.map((expression, index) => <ExpressionRow key={expression.id} expression={expression} number={index + 1}
        total={expressions.length} output={evaluation.outputs.get(expression.id)} failed={evaluation.failed}
        target={expression.id === target.id} idPrefix={idPrefix} handlers={handlers}
        graphed={graphedAs(evaluation.outputs.get(expression.id), graphLabels.get(expression.id))}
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
      onToggle={() => setHistoryOpen(open => !open)} onReuse={entry => reuse(entry.text)}
      onClear={() => { store.clearHistory(); announce(calculatorText.announceHistoryCleared); }} />

    <div class="Calc__sr" role="status" aria-live="polite">{message}</div>
  </section>;
}
