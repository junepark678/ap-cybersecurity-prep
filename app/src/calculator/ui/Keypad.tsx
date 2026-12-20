import type { ComponentChildren } from 'preact';
import { useMemo, useRef, useState } from 'preact/hooks';
import { Icon } from '../../components';
import { calculatorText, ct } from '../../text/calculator';
import { FUNCTION_KEYS, keyGrid, NUMBER_KEYS, type KeyAction, type KeyDef, type KeypadLayout } from './keys';

/** Draws a key face: a `^` raises the next character. */
function Face({ face }: { face: string }) {
  const parts: ComponentChildren[] = [];
  for (let index = 0; index < face.length; index += 1) {
    if (face[index] === '^' && index + 1 < face.length) {
      parts.push(<sup key={index}>{face[index + 1]}</sup>);
      index += 1;
    } else parts.push(face[index]);
  }
  return <span class="Key__face">{parts}</span>;
}

export interface KeypadProps {
  /** The number of the expression the keys type into, for the keypad's name. */
  readonly target: number;
  readonly idPrefix: string;
  /** `pointer` is true for a press by pointer, which leaves focus where it was. */
  readonly onPress: (action: KeyAction, pointer: boolean) => void;
}

/**
 * The on-screen scientific keypad. A pointer press never takes focus from the expression being edited (the press is
 * cancelled before focus moves), so the caret stays where it was and the key types there. From the keyboard the
 * keypad is one Tab stop: arrow keys move between keys over both blocks as they are drawn (side by side, or the
 * number block under the function block when the workspace is narrow), Home and End go to the ends of a row, and
 * Enter or Space types the key into the expression the keypad's name gives, leaving focus on the key.
 */
export function Keypad({ target, idPrefix, onPress }: KeypadProps) {
  const grids = useMemo(() => ({ side: keyGrid('side'), stacked: keyGrid('stacked') }), []);
  const [active, setActive] = useState('digit-7');
  const buttons = useRef(new Map<string, HTMLButtonElement>());
  const blocks = useRef<HTMLDivElement>(null);
  const hintId = `${idPrefix}-keypad-hint`;

  /** The layout drawn now, measured at each key press (container queries choose it): stacked when the number block starts below the function block. */
  function layout(): KeypadLayout {
    const [functions, numbers] = Array.from(blocks.current?.querySelectorAll<HTMLElement>('.Keypad__block') ?? []);
    if (!functions || !numbers) return 'side';
    return numbers.getBoundingClientRect().top >= functions.getBoundingClientRect().bottom - 1 ? 'stacked' : 'side';
  }

  const position = (grid: readonly (readonly KeyDef[])[], id: string): [number, number] => {
    for (let row = 0; row < grid.length; row += 1) {
      const column = grid[row]!.findIndex(key => key?.id === id);
      if (column >= 0) return [row, column];
    }
    return [0, 0];
  };

  function move(from: string, rows: number, columns: number, edge?: 'start' | 'end') {
    const grid = grids[layout()];
    let [row, column] = position(grid, from);
    const width = grid[row]!.length;
    if (edge) column = edge === 'start' ? 0 : width - 1;
    else {
      // Step past the other cells of a spanning key.
      const step = (r: number, c: number) => grid[r]?.[c];
      do {
        row += rows;
        column += columns;
      } while (step(row, column)?.id === from);
      row = Math.min(Math.max(row, 0), grid.length - 1);
      column = Math.min(Math.max(column, 0), grid[row]!.length - 1);
    }
    const next = grid[row]?.[column] ?? grid[row]?.find(Boolean);
    if (!next) return;
    setActive(next.id);
    buttons.current.get(next.id)?.focus();
  }

  function onKeyDown(key: KeyDef, event: KeyboardEvent) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const moves: Record<string, () => void> = {
      ArrowLeft: () => move(key.id, 0, -1),
      ArrowRight: () => move(key.id, 0, 1),
      ArrowUp: () => move(key.id, -1, 0),
      ArrowDown: () => move(key.id, 1, 0),
      Home: () => move(key.id, 0, 0, 'start'),
      End: () => move(key.id, 0, 0, 'end')
    };
    const action = moves[event.key];
    if (!action) return;
    event.preventDefault();
    action();
  }

  const button = (key: KeyDef) => <button type="button" key={key.id} ref={element => {
    if (element) buttons.current.set(key.id, element);
    else buttons.current.delete(key.id);
  }}
    class={`Key Key--${key.id}${key.span ? ` Key--span${key.span}` : ''}${key.icon ? ' Key--icon' : ''}${key.ascii ? ' Key--captioned' : ''}`}
    data-key={key.id} tabIndex={key.id === active ? 0 : -1} aria-label={ct(key.name, key.nameValues)}
    onMouseDown={event => event.preventDefault()}
    onFocus={() => setActive(key.id)}
    onKeyDown={event => onKeyDown(key, event)}
    onClick={event => onPress(key.action, event.detail > 0)}>
    {key.icon ? <Icon icon={key.icon} class="Key__icon" /> : <Face face={key.face} />}
    {key.ascii ? <span class="Key__ascii" aria-hidden="true">{key.ascii}</span> : null}
  </button>;

  return <div class="Keypad" ref={blocks} role="group" aria-label={ct('keypadTarget', { number: target })} aria-describedby={hintId}>
    <p class="Calc__sr" id={hintId}>{calculatorText.keypadHint}</p>
    <div class="Keypad__block Keypad__block--functions" role="group" aria-label={calculatorText.keypadFunctions}>{FUNCTION_KEYS.map(button)}</div>
    <div class="Keypad__block Keypad__block--numbers" role="group" aria-label={calculatorText.keypadNumbers}>{NUMBER_KEYS.map(button)}</div>
  </div>;
}
