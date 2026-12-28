/** Which keys pressed in the calculator's panel the page may hear, and Tab going round in it (#719). */
export interface Pressed { readonly key: string; readonly ctrlKey: boolean; readonly altKey: boolean; readonly metaKey: boolean }

/** A key with Ctrl, Alt or Cmd, or a function key, is a shortcut of the page. Whatever can be typed is the calculator's. */
export const pageHears = (event: Pressed): boolean => event.ctrlKey || event.altKey || event.metaKey || /^F\d{1,2}$/.test(event.key);

/**
 * Where Tab goes from stop `at` of `count` (-1: on none of them) so that it stays among them, or null where the
 * browser goes on by itself.
 */
export function nextStop(at: number, count: number, back: boolean): number | null {
  if (!count) return null;
  if (at < 0) return back ? count - 1 : 0;
  if (back) return at === 0 ? count - 1 : null;
  return at === count - 1 ? 0 : null;
}

/** The page's key for the panel, pressed where nothing is typed. */
export const ownKeyPressed = (event: Pressed, own: string | undefined, typing: boolean): boolean =>
  own !== undefined && !typing && !pageHears(event) && event.key.toLowerCase() === own;

/** A key that types one sign: a digit, a letter, an operator. Space presses a button and is none. */
export const typedSign = (event: Pressed): boolean => !pageHears(event) && event.key.length === 1 && event.key !== ' ';
