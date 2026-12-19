import { baseKeymap, chainCommands, splitBlockAs, toggleMark } from 'prosemirror-commands';
import { closeHistory, history, redo, redoDepth, undo, undoDepth } from 'prosemirror-history';
import { keydownHandler, keymap } from 'prosemirror-keymap';
import { Slice, type MarkType, type Node as PMNode } from 'prosemirror-model';
import { EditorState, Plugin, TextSelection, type Command, type Transaction } from 'prosemirror-state';
import { EditorView } from 'prosemirror-view';
import type { Mark, ResponseDoc } from '../contracts/session';
import { clipboardParser, clipboardSerializer, ignoreSliceMetadata, parsePlainText, splitLines } from './clipboard';
import { cleanText, docLength, fromResponseDoc, toResponseDoc } from './convert';
import { MAX_INDENT, MAX_LENGTH, schema } from './schema';

/** Toolbar functions that act on the document (UI-FRQ-04): the five marks, history and indent. */
export type FormatAction = Mark | 'undo' | 'redo' | 'indent';
export type ClipboardAction = 'cut' | 'copy' | 'paste';
/** What the editor asks its host for: open the special-character picker (UI-KEY-17) or focus the toolbar (UI-KEY-18). */
export type EditorRequest = 'symbols' | 'toolbar';
/**
 * The outcome of a toolbar clipboard function. `blocked`: the webview refused clipboard access, so nothing changed
 * and the student should use the keyboard chord (DEC-63). `empty`: nothing was selected or the clipboard held nothing.
 */
export type ClipboardOutcome = 'done' | 'blocked' | 'empty';

/** A position in one unchanged response, retained across an editor remount. */
export interface ResponseSelection { anchor: number; head: number }

export interface EditorStatus {
  editable: boolean;
  focused: boolean;
  /** Marks that apply at the caret or anywhere in the selection (the toolbar shows them as pressed). */
  marks: Record<Mark, boolean>;
  canUndo: boolean;
  canRedo: boolean;
  canIndent: boolean;
  hasSelection: boolean;
}

export interface ResponseEditorOptions {
  doc?: ResponseDoc | null;
  selection?: ResponseSelection;
  editable?: boolean;
  /** Attributes for the editable element: its accessible name and the ids it points to. */
  label?: string;
  labelledBy?: string;
  describedBy?: string;
  /** Every change to the document, including formatting, undo, redo and paste (DEC-58). */
  onChange?(doc: ResponseDoc): void;
  onRequest?(request: EditorRequest): void;
  /** Input refused because the part would exceed its character limit (DEC-56). */
  onRefused?(reason: 'limit'): void;
  onBlur?(): void;
}

export interface ResponseEditorHandle {
  readonly dom: HTMLElement;
  getDoc(): ResponseDoc;
  getSelection(): ResponseSelection;
  /** Replace the content (a restore or another window's record); clears the undo history. */
  setDoc(doc: ResponseDoc | null | undefined): void;
  setEditable(editable: boolean): void;
  run(action: FormatAction): boolean;
  clipboard(action: ClipboardAction): Promise<ClipboardOutcome>;
  cancelClipboard(): void;
  /** Insert text at the saved selection (the special-character picker). */
  insertText(text: string): boolean;
  focus(): void;
  /** Read any input the browser has not yet reported (an open composition) into the document now. */
  commit(): void;
  status(): EditorStatus;
  subscribe(listener: () => void): () => void;
  destroy(): void;
}

const MARK_ACTIONS: readonly Mark[] = ['bold', 'italic', 'underline', 'superscript', 'subscript'];
const emptyDoc = fromResponseDoc(null);

function markActive(state: EditorState, type: MarkType): boolean {
  const { from, to, empty, $from } = state.selection;
  if (empty) return !!type.isInSet(state.storedMarks ?? $from.marks());
  return state.doc.rangeHasMark(from, to, type);
}

/** Indent every paragraph the selection touches by one level, up to MAX_INDENT. */
const indent: Command = (state, dispatch) => {
  const { from, to } = state.selection;
  const targets: { pos: number; node: PMNode }[] = [];
  state.doc.nodesBetween(from, to, (node, pos) => {
    if (node.type === schema.nodes.paragraph) { targets.push({ pos, node }); return false; }
    return true;
  });
  if (!targets.some(({ node }) => node.attrs.indent < MAX_INDENT)) return false;
  if (dispatch) {
    const tr = state.tr;
    for (const { pos, node } of targets) if (node.attrs.indent < MAX_INDENT) tr.setNodeAttribute(pos, 'indent', node.attrs.indent + 1);
    dispatch(tr.scrollIntoView());
  }
  return true;
};

/** Backspace at the very start of an indented paragraph removes one level (the toolbar has no outdent). */
const outdentAtStart: Command = (state, dispatch) => {
  const { $cursor } = state.selection as TextSelection;
  if (!$cursor || $cursor.parentOffset > 0 || !$cursor.parent.attrs.indent) return false;
  if (dispatch) dispatch(state.tr.setNodeAttribute($cursor.before(), 'indent', $cursor.parent.attrs.indent - 1));
  return true;
};

/** Enter keeps the paragraph's indent level for the new paragraph. */
const splitKeepingIndent: Command = splitBlockAs(node => ({ type: schema.nodes.paragraph, attrs: { indent: node.attrs.indent } }));

const formatCommands: Record<FormatAction, Command> = {
  bold: toggleMark(schema.marks.bold),
  italic: toggleMark(schema.marks.italic),
  underline: toggleMark(schema.marks.underline),
  superscript: toggleMark(schema.marks.superscript),
  subscript: toggleMark(schema.marks.subscript),
  undo, redo, indent
};

/**
 * The editor shortcuts of the spec table (UI-KEY-14 to UI-KEY-18). `Mod` is Ctrl on Windows, Linux and ChromeOS and
 * Cmd on macOS. Plus and Minus are the Shift forms of the Equals and Minus keys; both spellings are bound because
 * engines report the key either way. Cut, copy and paste stay native (DEC-63) so each runs exactly once.
 */
export const SHORTCUTS = {
  bold: ['Mod-b'], italic: ['Mod-i'], underline: ['Mod-u'],
  superscript: ['Mod-Shift-+', 'Mod-Shift-='], subscript: ['Mod-Shift-_', 'Mod-Shift--'],
  undo: ['Mod-z'], redo: ['Mod-y', 'Mod-Shift-z'],
  symbols: ['Mod-Shift-?', 'Mod-Shift-/'], toolbar: ['Alt-F10']
} as const;

/** Tell the shell which physical key to guard until release, even if the command moved focus. */
export const EDITOR_SHORTCUT_EVENT = 'apcy-editor-shortcut';

// Let the base keymap and native editing handle Select All and the clipboard once (DEC-63).
const nativeShortcut = keydownHandler({ 'Mod-a': () => true, 'Mod-c': () => true, 'Mod-v': () => true, 'Mod-x': () => true });

export function createResponseEditor(host: HTMLElement, options: ResponseEditorOptions = {}): ResponseEditorHandle {
  let editable = options.editable ?? true;
  let clipboardVersion = 0;
  const cancelClipboard = () => { clipboardVersion++; };
  const listeners = new Set<() => void>();
  const notify = () => { for (const listener of [...listeners]) listener(); };
  const request = (what: EditorRequest): Command => () => { options.onRequest?.(what); return true; };

  const bindings: Record<string, Command> = {};
  for (const action of [...MARK_ACTIONS, 'undo', 'redo'] as const)
    for (const key of SHORTCUTS[action]) bindings[key] = (state, dispatch) => editable && formatCommands[action](state, dispatch);
  for (const key of SHORTCUTS.symbols) bindings[key] = (state, dispatch, view) => editable && request('symbols')(state, dispatch, view);
  for (const key of SHORTCUTS.toolbar) bindings[key] = request('toolbar');
  const shortcut = keydownHandler(bindings);
  const editing = keymap({
    Enter: chainCommands(splitKeepingIndent, baseKeymap.Enter),
    Backspace: chainCommands(outdentAtStart, baseKeymap.Backspace)
  });

  let refusedThisTick = false;
  const limit = new Plugin({
    filterTransaction(tr, state) {
      if (!tr.docChanged) return true;
      const after = docLength(tr.doc);
      if (after <= MAX_LENGTH || after <= docLength(state.doc)) return true;
      if (!refusedThisTick) {
        refusedThisTick = true;
        queueMicrotask(() => { refusedThisTick = false; options.onRefused?.('limit'); });
      }
      return false;
    }
  });

  const attributes: Record<string, string> = {
    class: 'ResponseText ResponseEditor__text', tabindex: '0',
    role: 'textbox', 'aria-multiline': 'true',
    // DEC-57 and UI-FRQ-11: no spell-check, autocorrection, automatic capitalization or substitutions.
    spellcheck: 'false', autocorrect: 'off', autocapitalize: 'off', autocomplete: 'off', translate: 'no',
    'data-gramm': 'false', 'data-enable-grammarly': 'false', writingsuggestions: 'false',
    // The shell suppresses the webview context menu everywhere else; inside the box the native editing menu stays.
    'data-native-context-menu': 'true'
  };
  if (options.label) attributes['aria-label'] = options.label;
  if (options.labelledBy) attributes['aria-labelledby'] = options.labelledBy;
  if (options.describedBy) attributes['aria-describedby'] = options.describedBy;

  const makeState = (doc: PMNode, selection?: ResponseSelection) => EditorState.create({
    doc, schema,
    selection: selection && TextSelection.between(doc.resolve(selection.anchor), doc.resolve(selection.head)),
    plugins: [history({ depth: 200 }), editing, keymap(baseKeymap), limit]
  });

  const view: EditorView = new EditorView(host, {
    state: makeState(fromResponseDoc(options.doc), options.selection),
    attributes: () => ({ ...attributes, 'aria-readonly': editable ? 'false' : 'true' }),
    editable: () => editable,
    handleKeyDown(view, event) {
      if (event.isComposing || event.keyCode === 229 || event.key === 'Dead' || event.getModifierState('AltGraph')) return false;
      const handled = shortcut(view, event);
      // Tauri's window zoom listener ignores defaultPrevented. Keep handled script chords in the editor (UI-KEY-15).
      if (handled && ['+', '=', '-', '_'].includes(event.key)) event.stopPropagation();
      if (event.code && (handled || nativeShortcut(view, event))) {
        view.dom.dispatchEvent(new CustomEvent(EDITOR_SHORTCUT_EVENT, { bubbles: true, detail: event.code }));
      }
      return handled;
    },
    clipboardParser, clipboardSerializer,
    transformPastedHTML: ignoreSliceMetadata,
    clipboardTextParser: (text, $context) => parsePlainText(text, $context),
    transformPasted(slice, view) {
      const lines = splitLines(slice);
      // After Select All and Cut, an open slice would merge into the empty paragraph and lose its indent.
      // Replace that placeholder as a block. In an existing answer the first line still joins the text at the caret.
      if (lines.content.firstChild?.attrs.indent && view.state.doc.eq(emptyDoc)) return new Slice(lines.content, 0, 0);
      return lines;
    },
    handlePaste(view, event, slice) {
      // A discarded image or empty paragraph would otherwise replace the selection with nothing.
      const text = slice.content.textBetween(0, slice.content.size);
      if (text.trim()) return false;
      const data = event.clipboardData;
      if (!data?.getData('text/html')) return !text && slice.content.childCount < 2;
      const plain = data.getData('text/plain');
      if (plain) view.pasteText(plain);
      return true;
    },
    dispatchTransaction(tr: Transaction) {
      const before = view.state;
      // A quick Cut followed by Paste must still undo one command at a time.
      const action = tr.getMeta('uiEvent');
      if (action === 'cut' || action === 'paste') closeHistory(tr);
      view.updateState(view.state.apply(tr));
      if (view.state.doc !== before.doc) options.onChange?.(toResponseDoc(view.state.doc));
      notify();
    },
    handleDOMEvents: {
      keydown(view, event) {
        // ProseMirror disables its keymaps in a read-only view. Keep Select All scoped to this answer
        // so native Copy never includes the rest of the exam page.
        if (editable || event.isComposing || event.shiftKey) return false;
        if ((event.ctrlKey || event.metaKey) && !event.altKey && event.key.toLowerCase() === 'a') {
          event.preventDefault();
          view.dom.ownerDocument.getSelection()?.selectAllChildren(view.dom);
          const { doc, tr } = view.state;
          view.dispatch(tr.setSelection(TextSelection.create(doc, 1, doc.content.size - 1)));
          return true;
        }
        if (event.altKey && event.key === 'F10' && !event.ctrlKey && !event.metaKey) {
          event.preventDefault();
          options.onRequest?.('toolbar');
          return true;
        }
        return false;
      },
      focus: () => { notify(); return false; },
      blur: () => { cancelClipboard(); notify(); options.onBlur?.(); return false; }
    }
  });

  function focus() {
    if (!editable) view.dom.focus();
    view.focus();
  }

  function commit() {
    // prosemirror-view 1.44 only drains ordinary pending MutationRecords with always=true.
    // The no-argument call just brings forward a scheduled, delayed flush.
    (view as unknown as { domObserver: { forceFlush(always: boolean): void } }).domObserver.forceFlush(true);
  }

  // Permission can outlive focus or a part change, even if the same selection is active again by the time it arrives.
  function clipboardRequest() {
    const state = view.state, version = ++clipboardVersion;
    return () => {
      if (view.isDestroyed || !editable || version !== clipboardVersion) return false;
      commit();
      return view.state === state && version === clipboardVersion;
    };
  }

  function selectedText(): string {
    const { from, to } = view.state.selection;
    return view.state.doc.textBetween(from, to, '\n');
  }

  async function writeClipboard(cut: boolean): Promise<ClipboardOutcome> {
    if (view.state.selection.empty) return 'empty';
    // The native command runs ProseMirror's own copy handler, which writes the reduced HTML and plain text.
    focus();
    let done = false;
    try { done = view.dom.ownerDocument.execCommand(cut ? 'cut' : 'copy'); } catch { done = false; }
    if (done) return 'done';
    const clipboard = view.dom.ownerDocument.defaultView?.navigator.clipboard;
    if (!clipboard?.writeText) return 'blocked';
    const stillCurrent = clipboardRequest();
    try { await clipboard.writeText(selectedText()); } catch { return 'blocked'; }
    if (cut && stillCurrent()) view.dispatch(view.state.tr.deleteSelection().scrollIntoView().setMeta('uiEvent', 'cut'));
    return 'done';
  }

  async function readClipboard(): Promise<ClipboardOutcome> {
    if (!editable) return 'empty';
    const clipboard = view.dom.ownerDocument.defaultView?.navigator.clipboard;
    if (!clipboard) return 'blocked';
    focus();
    const stillCurrent = clipboardRequest();
    let html = '', text = '';
    try {
      if (clipboard.read) {
        for (const item of await clipboard.read()) {
          if (!html && item.types.includes('text/html')) html = await (await item.getType('text/html')).text();
          if (!text && item.types.includes('text/plain')) text = await (await item.getType('text/plain')).text();
        }
      } else {
        text = await clipboard.readText();
      }
    } catch {
      // Permission refused, no user activation, or a webview without the API.
      if (!stillCurrent()) return 'empty';
      if (!clipboard.readText) return 'blocked';
      try { text = await clipboard.readText(); } catch { return 'blocked'; }
    }
    if ((!html && !text) || !stillCurrent()) return 'empty';
    // ProseMirror's own paste path: the same parser, schema reduction and character limit as Ctrl+V.
    if (html) {
      const clipboardData = new DataTransfer();
      clipboardData.setData('text/html', html);
      clipboardData.setData('text/plain', text);
      view.pasteHTML(html, new ClipboardEvent('paste', { clipboardData }));
    } else view.pasteText(text);
    return 'done';
  }

  const handle: ResponseEditorHandle = {
    dom: view.dom,
    getDoc: () => toResponseDoc(view.state.doc),
    getSelection() {
      const { anchor, head } = view.state.selection;
      return { anchor, head };
    },
    setDoc(doc) {
      const next = fromResponseDoc(doc);
      if (next.eq(view.state.doc)) return;
      view.updateState(makeState(next));
      notify();
    },
    setEditable(value) {
      if (value === editable) return;
      editable = value;
      if (!value) { handle.commit(); closeHistoryNow(); }
      view.setProps({});
      notify();
    },
    run(action) {
      if (!editable) return false;
      return formatCommands[action](view.state, view.dispatch, view);
    },
    clipboard(action) {
      if (action === 'paste') return readClipboard();
      if (action === 'cut' && !editable) return Promise.resolve('empty');
      return writeClipboard(action === 'cut');
    },
    insertText(text) {
      const clean = cleanText(text);
      if (!editable || !clean) return false;
      const { from, to } = view.state.selection;
      const tr = view.state.tr.insertText(clean, from, to);
      tr.setSelection(TextSelection.create(tr.doc, from + clean.length)).scrollIntoView();
      view.dispatch(tr);
      return view.state.doc === tr.doc;
    },
    focus, commit, cancelClipboard,
    status() {
      const { state } = view;
      const marks = Object.fromEntries(MARK_ACTIONS.map(name => [name, markActive(state, schema.marks[name])])) as Record<Mark, boolean>;
      return {
        editable, focused: view.hasFocus(), marks,
        canUndo: editable && undoDepth(state) > 0, canRedo: editable && redoDepth(state) > 0,
        canIndent: editable && indent(state), hasSelection: !state.selection.empty
      };
    },
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
    destroy() { listeners.clear(); view.destroy(); }
  };

  function closeHistoryNow() { view.dispatch(closeHistory(view.state.tr)); }

  return handle;
}
