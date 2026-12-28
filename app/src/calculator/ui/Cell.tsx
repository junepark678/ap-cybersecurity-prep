import type { Ref } from 'preact';
import { useRef } from 'preact/hooks';
import { SIGNS } from '../../text/calculator-workspace';

/** What the keypad types into: the field of a row, or a cell. */
export interface Typing { press(key: string): void }

const ALLOWED = /^[0-9.eE+-]$/;

/** One key of the keypad in a plain cell: digits, a point, a sign; the keys that move and delete; nothing else. */
export function pressInput(input: HTMLInputElement, key: string, onEnter?: () => void): void {
  const start = input.selectionStart ?? input.value.length;
  const end = input.selectionEnd ?? start;
  if (key === 'Enter') { onEnter?.(); return; }
  if (key === 'ArrowLeft' || key === 'ArrowRight') {
    const at = start === end ? Math.max(0, Math.min(input.value.length, start + (key === 'ArrowLeft' ? -1 : 1))) : key === 'ArrowLeft' ? start : end;
    input.setSelectionRange(at, at);
    return;
  }
  const typed = key === '−' ? '-' : key;
  if (key === 'Backspace') {
    if (start === 0 && end === 0) return;
    input.setRangeText('', start === end ? start - 1 : start, end, 'end');
  } else if (ALLOWED.test(typed)) {
    if (input.maxLength > 0 && input.value.length - (end - start) >= input.maxLength) return;
    input.setRangeText(typed, start, end, 'end');
  } else return;
  input.dispatchEvent(new Event('input', { bubbles: true }));
}

export interface CellProps {
  readonly value: string;
  readonly onValue: (value: string) => void;
  readonly label: string;
  /** False keeps the system keyboard away: the keypad types here. */
  readonly systemKeyboard: boolean;
  /** Called as the cell takes the focus, with what the keypad then types into. */
  readonly onTyping: (typing: Typing) => void;
  readonly onEnter?: () => void;
  /** An arrow at the edge of the cell: where the caret wants to go next. */
  readonly onEdge?: (direction: 'up' | 'down' | 'left' | 'right') => void;
  readonly onBlur?: () => void;
  /** Escape in a cell of a row: the edit is dropped. Gets the value that stood there when the cell took the focus. */
  readonly onEscape?: (value: string) => void;
  readonly onFocus?: () => void;
  readonly class?: string;
  readonly maxLength?: number;
  readonly inputRef?: Ref<HTMLInputElement>;
  readonly invalid?: boolean;
}

/** A cell shows the minus of a row; what is kept, and what is given on, has the one of a keyboard. */
const shown = (text: string): string => text.replace(/-/g, SIGNS.minus);
const kept = (text: string): string => text.replace(/−/g, '-');

const KEYBOARD = { shown: 'decimal', hidden: 'none' } as const;
const PLAIN = { autoComplete: 'off', autoCapitalize: 'off', autoCorrect: 'off', spellcheck: false, enterKeyHint: 'next' } as const;

/** A number typed into a table, a slider's end or an edge of the view. */
export function Cell({ value, onValue, label, systemKeyboard, onTyping, onEnter, onEdge, onBlur, onEscape, onFocus, class: extra, maxLength = 64, inputRef, invalid }: CellProps) {
  const started = useRef(value);
  return <input ref={inputRef} class={`WkCell${extra ? ` ${extra}` : ''}`} value={shown(value)} aria-label={label} aria-invalid={invalid ? 'true' : undefined}
    maxLength={maxLength} {...PLAIN} inputMode={systemKeyboard ? KEYBOARD.shown : KEYBOARD.hidden}
    onInput={event => {
      const input = event.currentTarget;
      const text = shown(input.value);
      if (text !== input.value) {
        // One sign for one sign: the caret stays where it is.
        const [start, end] = [input.selectionStart, input.selectionEnd];
        input.value = text;
        input.setSelectionRange(start, end);
      }
      onValue(kept(text));
    }}
    onFocus={event => {
      const input = event.currentTarget;
      started.current = kept(input.value);
      onTyping({ press: key => pressInput(input, key, onEnter) });
      onFocus?.();
    }}
    onBlur={onBlur}
    onKeyDown={event => {
      const input = event.currentTarget;
      if (event.altKey || event.ctrlKey || event.metaKey) return;
      const row = input.closest<HTMLElement>('.WkRow');
      // In a menu Escape is the menu's own, and closes it.
      if (event.key === 'Escape' && row) {
        event.preventDefault();
        event.stopPropagation();
        if (onEscape) onEscape(started.current); else onValue(started.current);
        (row.querySelector<HTMLElement>('.MathField input') ?? row).focus();
        return;
      }
      if (event.key === 'Enter') { event.preventDefault(); onEnter?.(); return; }
      if (!onEdge) return;
      const [start, end] = [input.selectionStart ?? 0, input.selectionEnd ?? 0];
      if (event.key === 'ArrowUp' || event.key === 'ArrowDown') { event.preventDefault(); onEdge(event.key === 'ArrowUp' ? 'up' : 'down'); }
      else if (event.key === 'ArrowLeft' && start === 0 && end === 0) { event.preventDefault(); onEdge('left'); }
      else if (event.key === 'ArrowRight' && start === input.value.length && end === start) { event.preventDefault(); onEdge('right'); }
    }} />;
}
