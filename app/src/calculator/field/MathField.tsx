import { useImperativeHandle, useRef } from 'preact/hooks';
import type { MathFieldProps } from './types';

/** The line is source text: nothing completes, corrects or checks it. */
const SOURCE = { autoComplete: 'off', autoCapitalize: 'off', autoCorrect: 'off', spellcheck: false, enterKeyHint: 'next' } as const;
const KEYBOARD = { shown: 'text', hidden: 'none' } as const;

/** A plain line for now, behind the props that stay. */
export function MathField({ text, onText, onEnter, onMove, onEmptyBackspace, label, systemKeyboard = true, onFocus, onBlur, id, describedBy, ref }: MathFieldProps) {
  const input = useRef<HTMLInputElement>(null);
  useImperativeHandle(ref ?? null, () => ({
    focus(place) {
      const element = input.current!;
      element.focus();
      if (place === 'all') element.select();
      else if (place !== undefined) {
        const at = place === 'start' ? 0 : typeof place === 'number' ? place : element.value.length;
        element.setSelectionRange(at, at);
      }
    },
    press(key) {
      const element = input.current!;
      const start = element.selectionStart ?? element.value.length;
      const end = element.selectionEnd ?? start;
      if (key === 'Backspace') element.setRangeText('', start === end ? Math.max(0, start - 1) : start, end, 'end');
      else if (key === 'Enter') return onEnter?.();
      else if (!/^[A-Z][a-z]/.test(key)) element.setRangeText(key, start, end, 'end');
      onText(element.value);
    }
  }));
  return <input ref={input} id={id} class="MathField" aria-label={label} aria-describedby={describedBy} value={text}
    {...SOURCE} inputMode={systemKeyboard ? KEYBOARD.shown : KEYBOARD.hidden}
    onInput={event => onText(event.currentTarget.value)} onFocus={onFocus} onBlur={onBlur}
    onKeyDown={event => {
      if (event.key === 'Enter') onEnter?.();
      else if (event.key === 'ArrowUp') onMove?.('up', event.currentTarget.getBoundingClientRect().left);
      else if (event.key === 'ArrowDown') onMove?.('down', event.currentTarget.getBoundingClientRect().left);
      else if (event.key === 'Backspace' && !text) onEmptyBackspace?.();
    }} />;
}
