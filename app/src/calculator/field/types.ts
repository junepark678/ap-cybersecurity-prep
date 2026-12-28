import type { Ref } from 'preact';
import type { Names } from '../names';
import type { Span } from '../types';

/**
 * What the field (#715) takes and gives. The workspace (#717) builds against this file.
 *
 * The field shows one line of the engine's text as mathematics and gives a line of the same language back after every
 * change. Its size is the `font-size` around it (14 to 28 px), its colour the `color`; the caret and the selection take
 * `--colour-accent`.
 */

/** Where the caret goes: an end, everything selected, an offset into `text`, or the gap nearest to a place on the page. */
export type FieldPlace = 'start' | 'end' | 'all' | number | { readonly x: number; readonly y?: number };

/** The keys of a keypad that move or change instead of typing, by the names the DOM gives them. */
export type FieldCommand =
  | 'ArrowLeft' | 'ArrowRight' | 'ArrowUp' | 'ArrowDown' | 'Home' | 'End' | 'Backspace' | 'Delete' | 'Enter'
  | 'Undo' | 'Redo' | 'SelectAll';

export interface MathFieldProps {
  /** The engine's line of text, as stored. */
  readonly text: string;
  /**
   * The names that the rows define: `namesOf` of their texts, or the row model's `names`. Letters that are no name are drawn
   * as a product, `rate` as one name where a row defines it. Without it, only what the row itself defines is known.
   */
  readonly names?: Names;
  /** The line after a change by hand. Not called for what was only opened, so a stored line stays as it was. */
  readonly onText: (text: string) => void;
  readonly onEnter?: () => void;
  /**
   * Up or down where the row has nothing above or below the caret. `x` is where the caret stood on the page, for
   * `focus({ x })` in the next row.
   */
  readonly onMove?: (direction: 'up' | 'down', x: number) => void;
  /**
   * The lines after the first of a text that was pasted here, as the engine's text: each is a row of its own, after this one
   * (#720). Without it they are put in here as well.
   */
  readonly onLines?: (lines: readonly string[]) => void;
  /** Backspace in a field with nothing in it. */
  readonly onEmptyBackspace?: () => void;
  /** The name a screen reader gives the field. Its value is the formula in words. */
  readonly label: string;
  /** The place in `text` that is marked quietly, or null. */
  readonly problem?: Span | null;
  /** False keeps the system keyboard away (`inputmode="none"`), on a phone with a keypad of its own. True by default. */
  readonly systemKeyboard?: boolean;
  readonly onFocus?: () => void;
  readonly onBlur?: () => void;
  /** The id of the text box itself. */
  readonly id?: string;
  /** The id of the words about the problem or the result, read after the value. */
  readonly describedBy?: string;
  /** Preact 11 gives a function component its `ref` as a prop. */
  readonly ref?: Ref<MathFieldHandle>;
}

export interface MathFieldHandle {
  /** Takes the focus and puts the caret there; with no place, where it was last. */
  focus(place?: FieldPlace): void;
  /**
   * One key of a keypad. A command does what the key of that name does; anything else is typed as one key: a digit, an
   * operator, `(`, a letter, a name of the engine (`sin`, `sqrt`, `pi`, `integral`), or a piece such as `^2` or `10^`.
   * Letters and names pressed one after the other multiply: `x` then `pi` is x times π, and never the name `xpi`.
   */
  press(key: FieldCommand | (string & {})): void;
  /** Text put in at the caret, as one that is pasted: a formula of the question. */
  insert(text: string): void;
}
