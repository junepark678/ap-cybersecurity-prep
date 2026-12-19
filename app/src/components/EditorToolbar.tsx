import type { Ref } from 'preact';
import { useRef } from 'preact/hooks';
import { Icon, type IconName } from './Icon';
import { isKey } from './focus';
import { classes } from './state';
import './EditorToolbar.css';

/** The twelve toolbar functions in the order of UI-FRQ-05. */
export const EDITOR_FUNCTIONS = ['bold', 'italic', 'underline', 'symbols', 'cut', 'copy', 'paste', 'undo', 'redo', 'superscript', 'subscript', 'indent'] as const;
export type EditorFunction = (typeof EDITOR_FUNCTIONS)[number];

export const EDITOR_ICONS: Record<EditorFunction, IconName> = {
  bold: 'bold', italic: 'italic', underline: 'underline', symbols: 'special-characters', cut: 'cut', copy: 'copy', paste: 'paste',
  undo: 'undo', redo: 'redo', superscript: 'superscript', subscript: 'subscript', indent: 'indent'
};

export type ToolState = { pressed?: boolean; disabled?: boolean; open?: boolean };

/**
 * One row of icon buttons above the response box (UI-FRQ-04, UI-FRQ-05). It is one Tab stop: Left, Right, Home and End
 * move between functions (DEC-56/DEC-59 note) and the row scrolls sideways to the focused function on a narrow pane.
 * Escape hands focus back to the box. Pressing a button with the pointer leaves focus and selection in the box.
 */
export function EditorToolbar({ label, controls, names, tips, shortcuts, states, onAction, onEscape, active, onActive, toolbarRef, symbolsRef }: {
  label: string;
  controls: string;
  names: Record<EditorFunction, string>;
  tips: Record<EditorFunction, string>;
  shortcuts: Partial<Record<EditorFunction, string>>;
  states: Partial<Record<EditorFunction, ToolState>>;
  onAction: (fn: EditorFunction, via: 'pointer' | 'keyboard') => void;
  onEscape: () => void;
  active: EditorFunction;
  onActive: (fn: EditorFunction) => void;
  toolbarRef?: Ref<HTMLDivElement>;
  symbolsRef?: Ref<HTMLButtonElement>;
}) {
  const buttons = useRef<Partial<Record<EditorFunction, HTMLButtonElement | null>>>({});
  const move = (event: KeyboardEvent, index: number) => {
    event.preventDefault();
    const next = EDITOR_FUNCTIONS[(index + EDITOR_FUNCTIONS.length) % EDITOR_FUNCTIONS.length];
    onActive(next);
    buttons.current[next]?.focus();
  };
  const onKeyDown = (event: KeyboardEvent) => {
    const at = EDITOR_FUNCTIONS.indexOf(active);
    if (event.key === 'ArrowRight' || event.code === 'ArrowRight') move(event, at + 1);
    else if (event.key === 'ArrowLeft' || event.code === 'ArrowLeft') move(event, at - 1);
    // This toolbar has one row. WebKit otherwise moves focus back into the selected text on Up or Down,
    // so Enter inserts a paragraph instead of applying the focused tool (DEC-53, DEC-56).
    else if ((isKey(event, 'ArrowUp') || isKey(event, 'ArrowDown')) && !event.altKey && !event.ctrlKey &&
      !event.metaKey && !event.shiftKey && !event.isComposing) event.preventDefault();
    else if (isKey(event, 'Home')) move(event, 0);
    else if (isKey(event, 'End')) move(event, -1);
    else if (isKey(event, 'Escape')) { event.preventDefault(); onEscape(); }
  };
  return <div class="EditorToolbar" role="toolbar" aria-label={label} aria-controls={controls} ref={toolbarRef} onKeyDown={onKeyDown}>
    {EDITOR_FUNCTIONS.map(fn => {
      const state = states[fn] ?? {};
      return <button key={fn} type="button" data-function={fn}
        ref={element => { buttons.current[fn] = element; if (fn === 'symbols' && symbolsRef) assign(symbolsRef, element); }}
        class={classes('EditorToolbar__button', state.pressed && 'EditorToolbar__button--on', state.open && 'EditorToolbar__button--open')}
        tabIndex={fn === active ? 0 : -1} aria-label={names[fn]} title={tips[fn]}
        aria-keyshortcuts={shortcuts[fn]}
        aria-pressed={state.pressed === undefined ? undefined : state.pressed}
        aria-haspopup={fn === 'symbols' ? 'dialog' : undefined} aria-expanded={fn === 'symbols' ? Boolean(state.open) : undefined}
        aria-disabled={state.disabled ? 'true' : undefined}
        onMouseDown={event => event.preventDefault()}
        onFocus={() => onActive(fn)}
        onClick={event => { if (!state.disabled) onAction(fn, event.detail === 0 ? 'keyboard' : 'pointer'); }}>
        <Icon icon={EDITOR_ICONS[fn]} class="EditorToolbar__icon" />
      </button>;
    })}
  </div>;
}

function assign<T>(ref: Ref<T>, value: T | null) {
  if (typeof ref === 'function') ref(value);
  else if (ref) (ref as { current: T | null }).current = value;
}
