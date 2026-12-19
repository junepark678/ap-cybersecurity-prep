import { describe, expect, it } from 'vitest';
import { createKeyDispatcher, matches, platformOf, type KeyEnvironment, type KeyEventLike, type Platform, type Shortcut } from './keys';

type Press = Partial<Omit<KeyEventLike, 'preventDefault' | 'stopPropagation'>> & { key: string; code: string };
type Pressed = KeyEventLike & { prevented: boolean; stopped: boolean };

function press(init: Press): Pressed {
  const event: Pressed = {
    ctrlKey: false, altKey: false, shiftKey: false, metaKey: false, target: null, prevented: false, stopped: false, ...init,
    preventDefault() { event.prevented = true; },
    stopPropagation() { event.stopped = true; },
  };
  return event;
}
const ctrl = (key: string, code: string, more: Partial<Press> = {}) => press({ key, code, ctrlKey: true, ...more });
const FIELD = { field: true } as unknown as EventTarget;

function setup({ platform = 'standard' as Platform, modal = false, available = true, inEditable = false } = {}) {
  const runs: string[] = [];
  const state = { modal, available };
  const shortcut: Shortcut = {
    id: 'UI-KEY-11', fallback: 'KeyL', inEditable,
    standard: { key: 'l', code: 'KeyL', ctrl: true }, mac: { key: 'l', code: 'KeyL', meta: true },
    available: () => state.available, run: () => { runs.push('line reader'); },
  };
  const environment: KeyEnvironment = { platform, modalOpen: () => state.modal, editable: target => target === FIELD };
  const keys = createKeyDispatcher(() => [shortcut], environment);
  return { keys, runs, state };
}

describe('the shell key dispatcher (ADR 0002 section 5, DEC-64)', () => {
  it('maps Mac to the Mac column and every other platform, Linux included, to the Windows column', () => {
    expect(platformOf({ platform: 'MacIntel' })).toBe('mac');
    expect(platformOf({ userAgentData: { platform: 'macOS' }, platform: 'MacIntel' })).toBe('mac');
    expect(platformOf({ platform: 'Linux x86_64' })).toBe('standard');
    expect(platformOf({ platform: 'Win32' })).toBe('standard');
    expect(platformOf({ userAgentData: { platform: 'Chrome OS' } })).toBe('standard');
    expect(platformOf({})).toBe('standard');
  });

  it('runs Ctrl+L with exact modifiers and prevents only what it handles (UI-KEY-11)', () => {
    const { keys, runs } = setup();
    const handled = ctrl('l', 'KeyL');
    expect(keys.keydown(handled)).toBe(true);
    expect([handled.prevented, handled.stopped, runs]).toEqual([true, true, ['line reader']]);
    for (const other of [ctrl('L', 'KeyL', { shiftKey: true }), ctrl('l', 'KeyL', { altKey: true }), press({ key: 'l', code: 'KeyL' }),
      press({ key: 'l', code: 'KeyL', metaKey: true }), ctrl('k', 'KeyK')]) {
      expect(keys.keydown(other), `${other.key} ${other.code}`).toBe(false);
      expect(other.prevented).toBe(false);
    }
    expect(runs).toHaveLength(1);
  });

  it('runs Cmd+L, not Ctrl+L, on Mac', () => {
    const { keys, runs } = setup({ platform: 'mac' });
    expect(keys.keydown(ctrl('l', 'KeyL'))).toBe(false);
    expect(keys.keydown(press({ key: 'l', code: 'KeyL', metaKey: true }))).toBe(true);
    expect(runs).toEqual(['line reader']);
  });

  it('matches a letter by its character, and by physical key only where the layout gives no ASCII character', () => {
    const chord = { key: 'l', code: 'KeyL', ctrl: true };
    expect(matches(ctrl('l', 'KeyP'), chord), 'a layout that puts L elsewhere').toBe(true);
    expect(matches(ctrl('n', 'KeyL'), chord), 'a layout that puts another letter on the L key').toBe(false);
    expect(matches(ctrl('д', 'KeyL'), chord), 'a layout without Latin letters').toBe(true);
    expect(matches(ctrl('Unidentified', 'KeyL'), chord)).toBe(true);
  });

  it('never handles the zoom keys, so the host zooms (DEC-02, UI-KEY-12)', () => {
    const { keys } = setup();
    for (const [key, code] of [['=', 'Equal'], ['+', 'Equal'], ['-', 'Minus'], ['0', 'Digit0'], ['+', 'NumpadAdd'], ['-', 'NumpadSubtract'], ['0', 'Numpad0']]) {
      for (const event of [ctrl(key, code), ctrl(key, code, { shiftKey: true }), press({ key, code, metaKey: true })]) {
        expect(keys.keydown(event)).toBe(false);
        expect(event.prevented).toBe(false);
      }
    }
  });

  it('does nothing during composition, with AltGraph, behind a modal or when the shortcut is unavailable', () => {
    const { keys, runs, state } = setup();
    expect(keys.keydown(ctrl('l', 'KeyL', { isComposing: true }))).toBe(false);
    expect(keys.keydown(ctrl('l', 'KeyL', { keyCode: 229 }))).toBe(false);
    expect(keys.keydown(ctrl('l', 'KeyL', { getModifierState: key => key === 'AltGraph' }))).toBe(false);
    state.modal = true;
    expect(keys.keydown(ctrl('l', 'KeyL'))).toBe(false);
    expect(keys.keydown(ctrl(',', 'Comma')), 'the prefix is not armed behind a modal').toBe(false);
    state.modal = false;
    state.available = false;
    const passed = ctrl('l', 'KeyL');
    expect(keys.keydown(passed)).toBe(false);
    expect(passed.prevented).toBe(false);
    expect(runs).toEqual([]);
  });

  it('leaves typing fields to native editing unless a shortcut opts in with a chord that cannot type', () => {
    const plain = setup();
    expect(plain.keys.keydown(ctrl('l', 'KeyL', { target: FIELD }))).toBe(false);
    expect(plain.runs).toEqual([]);
    // Ctrl+L is a letter chord with one modifier: even a shortcut that opts in leaves it to the field.
    const opted = setup({ inEditable: true });
    const letter = ctrl('l', 'KeyL', { target: FIELD });
    expect(opted.keys.keydown(letter)).toBe(false);
    expect(letter.prevented).toBe(false);
    // Its fallback is a deliberate sequence, and the second key is consumed, so it may act from the field.
    opted.keys.keydown(ctrl(',', 'Comma', { target: FIELD }));
    expect(opted.keys.keydown(press({ key: 'l', code: 'KeyL', target: FIELD }))).toBe(true);
    expect(opted.runs).toEqual(['line reader']);
  });

  it('runs once per press, ignoring key repeat', () => {
    const { keys, runs } = setup();
    expect(keys.keydown(ctrl('l', 'KeyL'))).toBe(true);
    const held = ctrl('l', 'KeyL', { repeat: true });
    expect(keys.keydown(held)).toBe(true);
    expect(held.prevented).toBe(true);
    expect(runs).toHaveLength(1);
  });

  it('runs the fallback Control + comma, then L, by physical keys on every platform (DEC-64)', () => {
    for (const platform of ['standard', 'mac'] as const) {
      const { keys, runs } = setup({ platform });
      const prefix = ctrl(',', 'Comma');
      expect(keys.keydown(prefix)).toBe(true);
      expect([prefix.prevented, keys.armed]).toEqual([true, true]);
      const held = ctrl(',', 'Comma', { repeat: true });
      expect(keys.keydown(held)).toBe(true);
      expect([held.prevented, keys.armed, runs]).toEqual([true, true, []]);
      expect(keys.keydown(press({ key: 'Control', code: 'ControlLeft', ctrlKey: true })), 'modifier keys keep it armed').toBe(false);
      const second = press({ key: 'ä', code: 'KeyL' });
      expect(keys.keydown(second)).toBe(true);
      expect([second.prevented, keys.armed, runs]).toEqual([true, false, ['line reader']]);
    }
  });

  it('consumes an unknown or modified second key and cancels on Escape or cancel()', () => {
    const { keys, runs } = setup();
    for (const second of [press({ key: 'q', code: 'KeyQ' }), press({ key: 'L', code: 'KeyL', shiftKey: true }), press({ key: 'Escape', code: 'Escape' })]) {
      keys.keydown(ctrl(',', 'Comma'));
      expect(keys.keydown(second)).toBe(true);
      expect([second.prevented, keys.armed]).toEqual([true, false]);
    }
    keys.keydown(ctrl(',', 'Comma'));
    keys.cancel();
    const after = press({ key: 'l', code: 'KeyL' });
    expect(keys.keydown(after)).toBe(false);
    expect(after.prevented).toBe(false);
    expect(runs).toEqual([]);
  });

  it('consumes the second key without running a shortcut that is unavailable or typed into a field', () => {
    const { keys, runs, state } = setup();
    keys.keydown(ctrl(',', 'Comma'));
    expect(keys.keydown(press({ key: 'l', code: 'KeyL', target: FIELD }))).toBe(true);
    expect(keys.keyup(press({ key: 'l', code: 'KeyL' }))).toBe(true);
    state.available = false;
    keys.keydown(ctrl(',', 'Comma'));
    expect(keys.keydown(press({ key: 'l', code: 'KeyL' }))).toBe(true);
    expect(runs).toEqual([]);
  });

  it('consumes the physical second key through its release, repeats included, and nothing after it', () => {
    for (const [key, code] of [['Escape', 'Escape'], ['Enter', 'Enter'], [' ', 'Space'], ['ArrowDown', 'ArrowDown'], ['d', 'KeyD'], ['l', 'KeyL']]) {
      const { keys, runs } = setup();
      keys.keydown(ctrl(',', 'Comma'));
      keys.keyup(ctrl(',', 'Comma'));
      const first = press({ key, code });
      expect(keys.keydown(first), `${code} first`).toBe(true);
      expect(keys.isHeld(code)).toBe(true);
      for (const repeat of [press({ key, code, repeat: true }), press({ key, code, repeat: true, ctrlKey: true, altKey: true, shiftKey: true })]) {
        expect(keys.keydown(repeat), `${code} repeat`).toBe(true);
        expect([repeat.prevented, repeat.stopped]).toEqual([true, true]);
      }
      const other = press({ key: 'Tab', code: 'Tab' });
      expect(keys.keydown(other), 'another key while it is held goes on').toBe(false);
      expect(other.prevented).toBe(false);
      const up = press({ key, code });
      expect(keys.keyup(up), `${code} release`).toBe(true);
      expect([up.prevented, up.stopped, keys.isHeld(code)]).toEqual([true, true, false]);
      const again = press({ key, code });
      expect(keys.keydown(again), `${code} pressed again after release`).toBe(false);
      expect(again.prevented).toBe(false);
      expect(keys.keyup(press({ key, code }))).toBe(false);
      expect(runs).toEqual(code === 'KeyL' ? ['line reader'] : []);
    }
  });

  it('losing focus cancels the prefix but a held key stays guarded until release or a fresh press', () => {
    const { keys } = setup();
    expect(keys.keyup(press({ key: 'Enter', code: 'Enter' }))).toBe(false);
    keys.keydown(ctrl(',', 'Comma'));
    keys.keydown(press({ key: 'Enter', code: 'Enter' }));
    keys.keydown(ctrl(',', 'Comma'));
    keys.cancel();
    expect([keys.isHeld('Enter'), keys.armed]).toEqual([true, false]);
    expect(keys.keydown(press({ key: 'Enter', code: 'Enter', repeat: true }))).toBe(true);
    const fresh = press({ key: 'Enter', code: 'Enter' });
    expect(keys.keydown(fresh)).toBe(false);
    expect(fresh.prevented).toBe(false);
    expect(keys.keydown(press({ key: 'Enter', code: 'Enter', repeat: true }))).toBe(false);
  });

  it('recognizes a fresh fallback after a lost release and lets the next answer through', () => {
    const { keys, runs } = setup();
    for (let i = 0; i < 2; i++) {
      keys.keydown(ctrl(',', 'Comma'));
      keys.keydown(press({ key: 'l', code: 'KeyL' }));
    }
    expect(runs).toEqual(['line reader', 'line reader']);
    expect(keys.keydown(press({ key: 'Enter', code: 'Enter' }))).toBe(false);
  });

  it('an editor key repeating in a different field cannot take the next prefix', () => {
    const { keys, runs } = setup();
    keys.hold('KeyB');
    keys.keydown(ctrl(',', 'Comma'));
    expect(keys.keydown(press({ key: 'b', code: 'KeyB', target: FIELD, repeat: true }))).toBe(true);
    expect(keys.armed).toBe(true);
    expect(keys.keyup(press({ key: 'b', code: 'KeyB' }))).toBe(true);
    keys.keydown(press({ key: 'l', code: 'KeyL' }));
    expect(runs).toEqual(['line reader']);
    expect(keys.keydown(press({ key: 'b', code: 'KeyB', target: FIELD }))).toBe(false);
  });

  it('keeps overlapping second keys separate even when Control is released before comma', () => {
    const { keys, runs } = setup();
    keys.keydown(ctrl(',', 'Comma'));
    keys.keydown(press({ key: 'Enter', code: 'Enter' }));
    keys.keydown(ctrl(',', 'Comma'));
    keys.keyup(press({ key: 'Control', code: 'ControlLeft' }));
    keys.keydown(press({ key: ',', code: 'Comma', repeat: true }));
    keys.keyup(press({ key: ',', code: 'Comma' }));
    keys.keydown(press({ key: 'l', code: 'KeyL' }));
    expect(runs).toEqual(['line reader']);
    expect(keys.keydown(press({ key: 'Enter', code: 'Enter', repeat: true }))).toBe(true);
    expect(keys.keyup(press({ key: 'Enter', code: 'Enter' }))).toBe(true);
    expect(keys.keyup(press({ key: 'l', code: 'KeyL' }))).toBe(true);
  });

  it('cancel() drops the prefix but keeps consuming a second key still held', () => {
    const { keys } = setup();
    keys.keydown(ctrl(',', 'Comma'));
    keys.keydown(press({ key: 'Escape', code: 'Escape' }));
    keys.cancel();
    expect(keys.keydown(press({ key: 'Escape', code: 'Escape', repeat: true }))).toBe(true);
    expect(keys.keyup(press({ key: 'Escape', code: 'Escape' }))).toBe(true);
  });
});
