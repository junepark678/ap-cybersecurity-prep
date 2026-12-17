import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { EDITOR_FUNCTIONS, EditorToolbar, type EditorFunction, type ToolState } from './EditorToolbar';
import { Icon } from './Icon';
import { SymbolPicker } from './SymbolPicker';
import { classes } from './state';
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

const NAMES: Record<EditorFunction, string> = {
  bold: text.toolBold, italic: text.toolItalic, underline: text.toolUnderline, symbols: text.toolSymbols, cut: text.toolCut,
  copy: text.toolCopy, paste: text.toolPaste, undo: text.toolUndo, redo: text.toolRedo, superscript: text.toolSuperscript,
  subscript: text.toolSubscript, indent: text.toolIndent
};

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

/** DEC-64: Control+comma, then one unmodified key, by physical code. */
const FALLBACK: Record<string, EditorFunction | 'toolbar'> = {
  KeyR: 'bold', KeyI: 'italic', KeyU: 'underline', KeyP: 'superscript', KeyS: 'subscript', KeyZ: 'undo', KeyY: 'redo',
  KeyJ: 'symbols', KeyK: 'toolbar', KeyA: 'cut', KeyC: 'copy', KeyW: 'paste'
};
const MODIFIER_CODES = /^(Shift|Control|Alt|Meta|OS|CapsLock|Fn)/;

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
  const armed = useRef(false);
  const [status, setStatus] = useState<ReturnType<EditorHandle['status']> | null>(null);
  const [picker, setPicker] = useState<{ left: number; top: number } | null>(null);
  const [notice, setNotice] = useState<Notice>(null);
  const [active, setActive] = useState<EditorFunction>('bold');
  const ids = { label: `${id}-label`, caption: `${id}-caption`, notice: `${id}-notice`, box: `${id}-box` };
  const keys = chords(platform);

  const focusToolbar = () => {
    const button = toolbar.current?.querySelector<HTMLButtonElement>('[tabindex="0"]');
    button?.focus();
  };
  const openPicker = () => {
    const button = symbolsButton.current, base = root.current;
    if (!button || !base || !handle.current?.status().editable) return;
    button.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const at = button.getBoundingClientRect(), origin = base.getBoundingClientRect();
    setPicker({ left: at.left - origin.left, top: at.bottom - origin.top });
  };
  const closePicker = (refocus: boolean) => {
    setPicker(null);
    if (refocus) handle.current?.focus();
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
    if (fn === 'symbols') { if (picker) closePicker(true); else openPicker(); return; }
    setNotice(previous => previous?.kind === 'clipboard' ? null : previous);
    if (fn === 'cut' || fn === 'copy' || fn === 'paste') {
      const outcome = await editor.clipboard(fn);
      if (editor === handle.current && outcome === 'blocked') setNotice({ kind: 'clipboard', fn });
      return;
    }
    editor.run(fn);
  }

  const onKeyDownCapture = (event: KeyboardEvent) => {
    if (event.isComposing || event.getModifierState?.('AltGraph')) return;
    if (armed.current) {
      if (MODIFIER_CODES.test(event.code)) return;
      armed.current = false;
      event.preventDefault();
      event.stopPropagation();
      const fn = FALLBACK[event.code];
      const plain = !event.ctrlKey && !event.altKey && !event.metaKey && !event.shiftKey;
      if (fn && plain) void perform(fn);
      return;
    }
    if (event.code === 'Comma' && event.ctrlKey && !event.shiftKey && !event.altKey && !event.metaKey) {
      armed.current = true;
      event.preventDefault();
      event.stopPropagation();
    }
  };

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
    onKeyDownCapture={onKeyDownCapture}
    onFocusOut={event => { if (!root.current?.contains(event.relatedTarget as Node | null)) armed.current = false; }}>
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
    {picker ? <div class="ResponseEditor__picker" style={{ left: `${picker.left}px`, top: `${picker.top}px` }}>
      <SymbolPicker onDismiss={() => closePicker(true)}
        onChoose={char => { handle.current?.insertText(char); closePicker(true); }} />
    </div> : null}
    <div ref={host} class="ResponseEditor__box" />
    <p class="ResponseEditor__notice" id={ids.notice} role="status">{noticeText}</p>
  </div>;
}

export { EDITOR_FUNCTIONS, type EditorFunction };
