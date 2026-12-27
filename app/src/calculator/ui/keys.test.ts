import { describe, expect, it } from 'vitest';
import { nextStop, ownKeyPressed, pageHears, typedSign } from './keys';

const key = (name: string, more: Partial<{ ctrlKey: boolean; altKey: boolean; metaKey: boolean; shiftKey: boolean }> = {}) =>
  ({ key: name, ctrlKey: false, altKey: false, metaKey: false, shiftKey: false, ...more });

describe('the keys of the calculator\'s panel (#719)', () => {
  it('lets the page hear a key with Ctrl, Alt or Cmd and a function key, and nothing that can be typed', () => {
    for (const name of ['a', 'n', 'k', '2', 'Enter', ' ', 'Tab', 'Escape', 'ArrowDown', 'Backspace']) expect(pageHears(key(name)), name).toBe(false);
    expect(pageHears(key('N', { shiftKey: true }))).toBe(false);
    expect(pageHears(key('x', { ctrlKey: true, altKey: true }))).toBe(true);
    expect(pageHears(key('p', { altKey: true }))).toBe(true);
    expect(pageHears(key('z', { metaKey: true }))).toBe(true);
    expect(pageHears(key('F6'))).toBe(true);
    expect(pageHears(key('F6', { shiftKey: true }))).toBe(true);
    expect(pageHears(key('F1'))).toBe(true);
  });

  it('goes round in the panel with Tab: from the last stop to the first, and back', () => {
    expect(nextStop(3, 4, false)).toBe(0);
    expect(nextStop(0, 4, true)).toBe(3);
    // Anywhere else the browser goes on by itself.
    expect(nextStop(1, 4, false)).toBe(null);
    expect(nextStop(2, 4, true)).toBe(null);
    // The focus is on nothing that is a stop: to the first, or the last going back.
    expect(nextStop(-1, 4, false)).toBe(0);
    expect(nextStop(-1, 4, true)).toBe(3);
    expect(nextStop(-1, 0, false)).toBe(null);
  });

  it('takes the panel\'s own key from where nothing is typed', () => {
    expect(ownKeyPressed(key('k'), 'k', false)).toBe(true);
    expect(ownKeyPressed(key('K', { shiftKey: true }), 'k', false)).toBe(true);
    expect(ownKeyPressed(key('k'), 'k', true)).toBe(false);
    expect(ownKeyPressed(key('k'), undefined, false)).toBe(false);
    expect(ownKeyPressed(key('j'), 'k', false)).toBe(false);
  });

  it('knows a sign that is typed from a key that acts', () => {
    for (const name of ['2', 'x', '+', '(', '/']) expect(typedSign(key(name)), name).toBe(true);
    for (const name of ['Enter', ' ', 'Tab', 'Escape', 'ArrowLeft', 'F6', 'Shift']) expect(typedSign(key(name)), name).toBe(false);
    expect(typedSign(key('a', { ctrlKey: true }))).toBe(false);
  });
});
