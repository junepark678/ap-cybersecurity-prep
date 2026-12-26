import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { EDITOR_FUNCTIONS, EditorToolbar, type EditorFunction, type ToolState } from './EditorToolbar';
import { Icon } from './Icon';
import { SymbolPicker } from './SymbolPicker';
import { classes } from './state';
import { revealIn } from './reveal';
import { text, t } from '../text/catalogue';
import './ResponseEditor.css';

export type EditorMark = 'bold' | 'italic' | 'underline' | 'superscript' | 'subscript';
type DocumentFunction = EditorMark | 'undo' | 'redo' | 'indent';
type ClipboardFunction = 'cut' | 'copy' | 'paste';

/**
 * What the box under the toolbar must offer. `editor/createResponseEditor` provides it; this module does not import
 * the editor (ADR 0001 section 12), so the shape is stated here and checked where the two meet.
 */
export interface EditorHandle {
  readonly dom: HTMLElement;
  run(action: DocumentFunction): boolean;
  clipboard(action: ClipboardFunction): Promise<'done' | 'blocked' | 'empty'>;
  insertText(text: string): boolean;
  focus(): void;
  status(): {
    editable: boolean; focused: boolean; marks: Record<EditorMark, boolean>;
    canUndo: boolean; canRedo: boolean; canIndent: boolean; hasSelection: boolean;
  };
  subscribe(listener: () => void): () => void;
  destroy(): void;
}
export interface EditorEvents {
  onRequest(request: 'symbols' | 'toolbar'): void;
  onRefused(reason: 'limit'): void;
  onAccepted(): void;
}
/** Creates the editable box inside `host`; called once per mount. */
export type MountEditor = (host: HTMLElement, events: EditorEvents, names: { labelledBy: string; describedBy: string }) => EditorHandle;

/** The storage adapter's statuses (ADR 0001 section 11), or null before the first write. */
export type SaveState = 'pending' | 'saved' | 'failed' | 'unavailable' | 'superseded' | null;
export type Platform = 'mac' | 'other';

export const detectPlatform = (): Platform =>
  typeof navigator !== 'undefined' && /Mac|iPhone|iPad|iPod/.test(navigator.platform || navigator.userAgent) ? 'mac' : 'other';

// Built by a call marked pure, so that a bundle without the editor drops it, and the catalogue with it.
const NAMES: Record<EditorFunction, string> = /* @__PURE__ */ (() => ({
  bold: text.toolBold, italic: text.toolItalic, underline: text.toolUnderline, symbols: text.toolSymbols, cut: text.toolCut,
  copy: text.toolCopy, paste: text.toolPaste, undo: text.toolUndo, redo: text.toolRedo, superscript: text.toolSuperscript,
  subscript: text.toolSubscript, indent: text.toolIndent
}))();

/** Chords of the spec table (UI-KEY-14 to UI-KEY-18) and DEC-63, as shown and as aria-keyshortcuts values. */
function chords(platform: Platform) {
  const mod = platform === 'mac' ? text.keyCmd : text.keyCtrl;
  const aria = platform === 'mac' ? 'Meta' : 'Control';
  const shown = (...keys: string[]) => [mod, ...keys].join('+');
  const letters: [EditorFunction, string][] = [['bold', 'B'], ['italic', 'I'], ['underline', 'U'], ['cut', 'X'], ['copy', 'C'], ['paste', 'V'], ['undo', 'Z']];
  const display: Partial<Record<EditorFunction, string>> = {}, keys: Partial<Record<EditorFunction, string>> = {};
  for (const [fn, letter] of letters) { display[fn] = shown(letter); keys[fn] = `${aria}+${letter}`; }
  display.redo = platform === 'mac' ? shown(text.keyShift, 'Z') : shown('Y');
  keys.redo = platform === 'mac' ? `${aria}+Shift+Z` : `${aria}+Y`;
  display.symbols = shown(text.keyShift, text.keySlash);
  keys.symbols = `${aria}+Shift+/`;
  display.superscript = shown(text.keyShift, text.keyPlus);
  keys.superscript = `${aria}+Shift++`;
  display.subscript = shown(text.keyShift, text.keyMinus);
  keys.subscript = `${aria}+Shift+-`;
  return { display, keys };
}

/**
 * DEC-64: the shell's key dispatcher reads Control + comma and its second key (#87). When the second key names an
 * editor function, it sends this event, with the function's name as `detail`, to the editor that holds focus: the
 * nearest element carrying `EDITOR_SCOPE_ATTRIBUTE`. The editor never reads the prefix itself, so one sequence has
 * one reader wherever focus is.
 */
export const EDITOR_COMMAND_EVENT = 'apcy-editor-command';
export const EDITOR_SCOPE_ATTRIBUTE = 'data-editor-scope';
/** The functions a command event may name: every toolbar function the fallbacks reach, and moving to the toolbar. */
const COMMANDS = new Set<string>([...EDITOR_FUNCTIONS, 'toolbar']);

type Notice = { kind: 'limit' } | { kind: 'clipboard'; fn: ClipboardFunction } | null;

/**
 * A response box with its label, autosave caption, twelve-function toolbar and special-character picker (DEC-56 to
 * DEC-58, DEC-62 to DEC-64). The box itself comes from `mount`; Preact renders its host once and never diffs inside it
 * (ADR 0001 section 2). `saveStatus` is the storage adapter's real status: the caption becomes a warning while a write
 * is failing and returns once one succeeds.
 */
export function ResponseEditor({ id, label, mount, saveStatus = null, platform = detectPlatform(), limit = 20_000 }: {
  id: string; label: string; mount: MountEditor; saveStatus?: SaveState; platform?: Platform;
  /** The part's character limit, for the refusal notice (DEC-56). */
  limit?: number;
}) {
  const host = useRef<HTMLDivElement>(null);
  const root = useRef<HTMLDivElement>(null);
  const toolbar = useRef<HTMLDivElement>(null);
  const symbolsButton = useRef<HTMLButtonElement>(null);
  const handle = useRef<EditorHandle | null>(null);
  const [status, setStatus] = useState<ReturnType<EditorHandle['status']> | null>(null);
  const [picker, setPicker] = useState<HTMLButtonElement | null>(null);
  const [notice, setNotice] = useState<Notice>(null);
  const [active, setActive] = useState<EditorFunction>('bold');
  const ids = { label: `${id}-label`, caption: `${id}-caption`, notice: `${id}-notice`, box: `${id}-box` };
  const keys = chords(platform);

  const focusToolbar = () => {
    const button = toolbar.current?.querySelector<HTMLButtonElement>('[tabindex="0"]');
    button?.focus();
  };
  const openPicker = () => {
    const button = symbolsButton.current;
    if (!button || !handle.current?.status().editable) return;
    button.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    setPicker(button);
  };
  const closePicker = () => {
    setPicker(null);
    const editor = handle.current;
    if (!editor) return;
    editor.focus();
    // Opening at the toolbar can take a long response's selection off screen. ProseMirror restores
    // the selection without scrolling, so reveal it (or its moving end) without editing the range.
    const pane = editor.dom.closest<HTMLElement>('.SplitPanes__scroll');
    const selection = window.getSelection();
    if (!pane || !selection?.rangeCount || !selection.focusNode || !editor.dom.contains(selection.focusNode)) return;
    const range = selection.getRangeAt(0).cloneRange();
    const frame = pane.closest<HTMLElement>('.ExamFrame');
    if (range.getBoundingClientRect().height > Math.min(pane.clientHeight, frame?.clientHeight ?? Infinity)) {
      range.setStart(selection.focusNode, selection.focusOffset);
      range.collapse(true);
    }
    const rect = range.getBoundingClientRect();
    if (!rect.height) return;
    revealIn(pane, rect, { x: false, y: true });
    if (frame) revealIn(frame, range.getBoundingClientRect());
  };
  const onRequest = useRef<EditorEvents['onRequest']>(() => undefined);
  onRequest.current = request => (request === 'symbols' ? openPicker() : focusToolbar());

  useLayoutEffect(() => {
    if (!host.current) return;
    const created = mount(host.current, {
      onRequest: request => onRequest.current(request),
      onRefused: () => setNotice({ kind: 'limit' }),
      // Native input also fires for changes ProseMirror rejects. Only an accepted edit clears the warning.
      onAccepted: () => setNotice(null)
    }, { labelledBy: ids.label, describedBy: `${ids.caption} ${ids.notice}` });
    created.dom.id = ids.box;
    handle.current = created;
    setStatus(created.status());
    const off = created.subscribe(() => setStatus(created.status()));
    return () => { off(); created.destroy(); handle.current = null; };
  }, [mount]);

  // A read-only box cannot take a glyph: close the picker if time runs out while it is open.
  useEffect(() => { if (picker && status && !status.editable) setPicker(null); }, [status?.editable]);

  useEffect(() => {
    if (!picker) return;
    const away = (event: PointerEvent) => {
      const target = event.target as Node;
      if (!root.current?.querySelector('.SymbolPicker')?.contains(target) && !symbolsButton.current?.contains(target)) setPicker(null);
    };
    document.addEventListener('pointerdown', away, true);
    return () => document.removeEventListener('pointerdown', away, true);
  }, [picker]);

  async function perform(fn: EditorFunction | 'toolbar') {
    const editor = handle.current;
    if (!editor) return;
    if (fn === 'toolbar') { focusToolbar(); return; }
    if (fn === 'symbols') { if (picker) closePicker(); else openPicker(); return; }
    setNotice(previous => previous?.kind === 'clipboard' ? null : previous);
    if (fn === 'cut' || fn === 'copy' || fn === 'paste') {
      const outcome = await editor.clipboard(fn);
      if (editor === handle.current && outcome === 'blocked') setNotice({ kind: 'clipboard', fn });
      return;
    }
    editor.run(fn);
  }

  const latestPerform = useRef(perform);
  latestPerform.current = perform;
  useEffect(() => {
    const element = root.current;
    if (!element) return undefined;
    const onCommand = (event: Event) => {
      const fn = (event as CustomEvent<unknown>).detail;
      if (typeof fn === 'string' && COMMANDS.has(fn)) void latestPerform.current(fn as EditorFunction | 'toolbar');
    };
    element.addEventListener(EDITOR_COMMAND_EVENT, onCommand);
    return () => element.removeEventListener(EDITOR_COMMAND_EVENT, onCommand);
  }, []);

  const editable = status?.editable ?? false;
  const states: Partial<Record<EditorFunction, ToolState>> = {};
  for (const fn of EDITOR_FUNCTIONS) states[fn] = { disabled: !editable && fn !== 'copy' };
  if (status) {
    for (const mark of ['bold', 'italic', 'underline', 'superscript', 'subscript'] as const) states[mark] = { pressed: status.marks[mark], disabled: !editable };
    states.undo = { disabled: !editable || !status.canUndo };
    states.redo = { disabled: !editable || !status.canRedo };
    states.indent = { disabled: !editable || !status.canIndent };
    states.cut = { disabled: !editable || !status.hasSelection };
    states.copy = { disabled: !status.hasSelection };
    states.symbols = { disabled: !editable, open: Boolean(picker) };
  }
  const tips = Object.fromEntries(EDITOR_FUNCTIONS.map(fn => [fn, keys.display[fn] ? t('toolTip', { name: NAMES[fn], chord: keys.display[fn]! }) : NAMES[fn]])) as Record<EditorFunction, string>;

  const caption = saveStatus === 'failed' ? text.saveFailed : saveStatus === 'unavailable' ? text.saveUnavailable :
    saveStatus === 'superseded' ? text.saveSuperseded : status && !status.editable ? text.editorReadOnly : text.saveCaption;
  const captionState = saveStatus === 'failed' || saveStatus === 'unavailable' || saveStatus === 'superseded' ? saveStatus :
    status && !status.editable ? 'locked' : 'ok';
  const noticeText = notice?.kind === 'limit' ? t('editorLimit', { limit: limit.toLocaleString('en-US') }) :
    notice?.kind === 'clipboard' ? t('clipboardBlocked', { name: NAMES[notice.fn], chord: keys.display[notice.fn]! }) : '';

  return <div ref={root} class={classes('ResponseEditor', !editable && status && 'ResponseEditor--locked')} id={id}
    {...{ [EDITOR_SCOPE_ATTRIBUTE]: '' }}>
    <div class="ResponseEditor__head">
      <span class="ResponseEditor__label" id={ids.label}>{label}</span>
      <p class="ResponseEditor__caption" id={ids.caption} data-state={captionState} aria-live="polite">
        {captionState !== 'ok' && captionState !== 'locked' ? <Icon icon="warning" class="ResponseEditor__captionIcon" /> : null}
        <span>{caption}</span>
      </p>
    </div>
    <EditorToolbar label={t('editorToolbar', { name: label })} controls={ids.box} names={NAMES} tips={tips} shortcuts={keys.keys}
      states={states} active={active} onActive={setActive} toolbarRef={toolbar} symbolsRef={symbolsButton}
      onAction={(fn, via) => {
        // Mouse down preserves the selection, but focus may still belong to another part.
        if (via === 'pointer') handle.current?.focus();
        void perform(fn);
      }} onEscape={() => handle.current?.focus()} />
    {picker ? <div class="ResponseEditor__picker">
      <SymbolPicker anchor={picker} onDismiss={closePicker}
        onChoose={char => { handle.current?.insertText(char); closePicker(); }} />
    </div> : null}
    <div ref={host} class="ResponseEditor__box" />
    <p class="ResponseEditor__notice" id={ids.notice} role="status">{noticeText}</p>
  </div>;
}

export { EDITOR_FUNCTIONS, type EditorFunction };
