import { useMemo, useEffect, useState } from 'preact/hooks';
import type { EditorHandle, MountEditor, SaveState } from '../../components/ResponseEditor';
import { createResponseEditor, emptyResponse, type ResponseEditorHandle } from '../../editor';
import type { Engine, EngineState } from '../../engine';
import type { SaveStatus } from '../../storage';

/**
 * The engine binding of a response box (DEC-58, ADR 0001 sections 5 and 6):
 *
 * - every edit, including formatting, undo, redo and paste, is dispatched at once as `setResponse`, so nothing typed
 *   before a deadline waits in the editor;
 * - the box is editable only while Section II is running in its working view and the attempt is not read-only; at
 *   time-up (or when another window takes over) it turns read-only, and an edit the engine refused is rolled back to
 *   the last stored response;
 * - leaving the box flushes the storage adapter;
 * - a restore or `continueHere` that changes the stored response replaces the box content.
 *
 * `commitResponseInput()` must run before the shell's ticker dispatches `tick` and before any lock or screen change,
 * so an unfinished composition is read into the document while the engine still accepts it.
 */
export interface ResponseBinding {
  engine: Engine;
  part: string;
  /** The storage adapter's flush (`attachStorage(...).flush`). */
  flush?: () => void;
}

const open = new Set<ResponseEditorHandle>();

/** Read pending input of every mounted response box into the engine now. */
export function commitResponseInput(): void {
  for (const editor of open) editor.commit();
}

export function canEditResponse(state: Readonly<EngineState>, part: string): boolean {
  const { phase, attempt, readOnly } = state;
  return !readOnly && !!attempt && phase.kind === 'question' && phase.section === 'II' &&
    attempt.sections.II.status === 'running' && Object.prototype.hasOwnProperty.call(attempt.responses, part);
}

const same = (a: unknown, b: unknown) => JSON.stringify(a) === JSON.stringify(b);

/** A `MountEditor` for `components/ResponseEditor`, bound to one part of the engine's attempt. */
export function bindResponseEditor({ engine, part, flush }: ResponseBinding): MountEditor {
  return (host, events, names) => {
    const stored = () => engine.getState().attempt?.responses[part] ?? emptyResponse();
    let writing = false;
    const editor: ResponseEditorHandle = createResponseEditor(host, {
      doc: stored(),
      editable: canEditResponse(engine.getState(), part),
      labelledBy: names.labelledBy,
      describedBy: names.describedBy,
      onRequest: events.onRequest,
      onRefused: events.onRefused,
      onBlur: () => flush?.(),
      onChange(doc) {
        writing = true;
        const result = engine.dispatch({ type: 'setResponse', part, doc });
        writing = false;
        // Refused (time expired, read-only, not in the working view): the box shows what is stored.
        if (result.ok) events.onAccepted();
        else editor.setDoc(stored());
      }
    });
    open.add(editor);
    const sync = () => {
      editor.setEditable(canEditResponse(engine.getState(), part));
      if (!writing && !same(stored(), editor.getDoc())) editor.setDoc(stored());
    };
    const off = engine.subscribe(sync);
    const handle: EditorHandle = {
      dom: editor.dom,
      run: action => editor.run(action),
      clipboard: action => editor.clipboard(action),
      insertText: value => editor.insertText(value),
      focus: () => editor.focus(),
      status: () => editor.status(),
      subscribe: listener => editor.subscribe(listener),
      destroy() {
        off();
        editor.commit();
        open.delete(editor);
        editor.destroy();
      }
    };
    return handle;
  };
}

/** `bindResponseEditor` for a component: stable while the engine and part stay the same. */
export function useResponseEditor(binding: ResponseBinding): MountEditor {
  const { engine, part, flush } = binding;
  return useMemo(() => bindResponseEditor({ engine, part, flush }), [engine, part, flush]);
}

/**
 * The storage adapter's last reported status, for the autosave caption. Pass `report` as the third argument of
 * `attachStorage`; the caption reads `useSaveStatus(store)`.
 */
export interface SaveStatusStore {
  report(status: SaveStatus): void;
  get(): SaveState;
  subscribe(listener: () => void): () => void;
}

export function createSaveStatusStore(): SaveStatusStore {
  let current: SaveState = null;
  const listeners = new Set<() => void>();
  return {
    report(status) {
      if (status === current) return;
      current = status;
      for (const listener of [...listeners]) listener();
    },
    get: () => current,
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; }
  };
}

export function useSaveStatus(store: SaveStatusStore): SaveState {
  const [status, setStatus] = useState(store.get());
  useEffect(() => {
    setStatus(store.get());
    return store.subscribe(() => setStatus(store.get()));
  }, [store]);
  return status;
}
