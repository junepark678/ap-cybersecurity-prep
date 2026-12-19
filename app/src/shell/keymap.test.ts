import { copyFileSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
// @ts-expect-error The generator is plain Node JavaScript shared with `pnpm keymap`.
import { buildKeymap, checkKeymap, OUTPUT, renderKeymap } from '../../scripts/keymap.mjs';
import { text } from '../text/catalogue';
import { KEY_ACTIONS, KEY_ROWS, TAKEN_CHORDS, type KeyAction, type KeyChord } from './hooks/keymap.generated';
import { bindAction, createKeyDispatcher, editorFallbackAction, matches, typingSafe, type KeyEnvironment, type KeyEventLike, type Platform, type Shortcut } from './keys';

/**
 * Table-driven tests of the generated keymap and the dispatcher over it (#87): every shell binding on both platform
 * styles, typing fields, modal scopes, AltGraph, keys an engine reports as Unidentified, repeats and the fallbacks.
 */
const app = fileURLToPath(new URL('../../', import.meta.url));
const SHELL = KEY_ACTIONS.filter(action => action.owner === 'shell');
const PLATFORMS: readonly Platform[] = ['standard', 'mac'];
const SHIFTED_DIGITS = '!@#$%^&*()';

type Pressed = KeyEventLike & { prevented: boolean };
function press(init: Partial<KeyEventLike> & { key: string; code: string }): Pressed {
  const event: Pressed = {
    ctrlKey: false, altKey: false, shiftKey: false, metaKey: false, target: null, prevented: false, ...init,
    preventDefault() { event.prevented = true; },
    stopPropagation() { /* recorded by prevented */ },
  };
  return event;
}

/** What `key` a US layout reports for a chord: the letter (capital with Shift), the digit's glyph, or the key name. */
function keyOf(chord: KeyChord): string {
  const letter = /^Key([A-Z])$/.exec(chord.code);
  if (letter) return chord.shift ? letter[1] : letter[1].toLowerCase();
  const digit = /^Digit(\d)$/.exec(chord.code);
  if (digit) return chord.shift ? SHIFTED_DIGITS[(Number(digit[1]) + 9) % 10] : digit[1];
  return chord.code;
}
const eventOf = (chord: KeyChord, more: Partial<KeyEventLike> = {}) =>
  press({ key: keyOf(chord), code: chord.code, ctrlKey: chord.ctrl, altKey: chord.alt, shiftKey: chord.shift, metaKey: chord.meta, ...more });
const same = (a: KeyChord, b: KeyChord) => a.code === b.code && a.ctrl === b.ctrl && a.alt === b.alt && a.shift === b.shift && a.meta === b.meta;

const FIELD = { field: true } as unknown as EventTarget;

/** A dispatcher over every shell action, each recording its id when it runs. */
/** `modal`: absent for none, null for a modal without a key scope, or the open modal's scope. */
function dispatcher(platform: Platform, options: { inEditable?: boolean; modal?: string | null } = {}) {
  const runs: string[] = [];
  const delivered: string[] = [];
  const shortcuts: Shortcut[] = SHELL.map(action => bindAction(action.id, {
    inEditable: options.inEditable ?? true,
    modalScope: action.id === 'shortcuts' ? 'shortcuts' : action.id === 'help' ? 'help' : undefined,
    available: () => true,
    run: () => { runs.push(action.id); },
  }));
  const modal = 'modal' in options ? options.modal ?? null : false;
  const environment: KeyEnvironment = {
    platform,
    modalOpen: () => modal !== false,
    modalScope: () => (modal === false ? null : modal),
    editable: target => target === FIELD,
    editorFallback: (_, code) => {
      const action = editorFallbackAction(code);
      if (action) delivered.push(action);
      return !!action;
    },
  };
  return { keys: createKeyDispatcher(() => shortcuts, environment), runs, delivered };
}

const cases = (platform: Platform) => SHELL.flatMap(action => action[platform].map((chord, index) => ({ action, chord, index })));

describe('the generated keymap (#87)', () => {
  it('is up to date with the specs, and the check fails on a stale copy', () => {
    expect(checkKeymap()).toEqual({ ok: true });
    const dir = mkdtempSync(join(tmpdir(), 'apcy-keymap-'));
    const stale = join(dir, 'keymap.generated.ts');
    writeFileSync(stale, readFileSync(OUTPUT, 'utf8').replace('"KeyT"', '"KeyY"'));
    expect(checkKeymap(stale).ok).toBe(false);
    const script = resolve(app, 'scripts/keymap.mjs');
    expect(spawnSync(process.execPath, [script, '--check'], { encoding: 'utf8' }).status).toBe(0);
    const failed = spawnSync(process.execPath, [script, '--check', stale], { encoding: 'utf8' });
    expect(failed.status).toBe(1);
    expect(failed.stderr).toContain('pnpm keymap');
    copyFileSync(OUTPUT, stale);
    expect(spawnSync(process.execPath, [script, '--check', stale], { encoding: 'utf8' }).status).toBe(0);
  });

  it('renders the same file twice from the same specs', () => {
    expect(renderKeymap(buildKeymap())).toBe(renderKeymap(buildKeymap()));
  });

  it('binds every spec row except the pause it omits, each with a defined requirement and a catalogue label', () => {
    const flow = readFileSync(resolve(app, '../specs/ui/requirements-flow.yaml'), 'utf8');
    expect(KEY_ROWS.map(row => row.requirement)).toEqual(['UI-KEY-01', 'UI-KEY-02', 'UI-KEY-03', 'UI-KEY-04', 'UI-KEY-05', 'UI-KEY-06',
      'UI-KEY-07', 'UI-KEY-08', 'UI-KEY-09', 'UI-KEY-10', 'UI-KEY-11', 'UI-KEY-12', 'UI-KEY-13', 'UI-KEY-14', 'UI-KEY-15', 'UI-KEY-16',
      'UI-KEY-17', 'UI-KEY-18', 'UI-KEY-21']);
    for (const row of KEY_ROWS) {
      expect(flow, row.requirement).toContain(`- id: ${row.requirement}\n`);
      expect(typeof text[row.label], row.requirement).toBe('string');
      for (const id of row.actions) expect(KEY_ACTIONS.find(action => action.id === id)?.requirement, id).toBe(row.requirement);
    }
  });

  it('gives every shell and editor action a distinct DEC-64 fallback, and zoom none (DEC-02)', () => {
    for (const action of KEY_ACTIONS) expect(action.fallback === null, action.id).toBe(action.owner === 'host');
    const keys = KEY_ACTIONS.map(action => action.fallback).filter(Boolean);
    expect(new Set(keys).size).toBe(keys.length);
    for (const action of KEY_ACTIONS) expect(action.fallback ?? '', action.id).toMatch(/^(Key[A-Z]|Digit\d|BracketLeft|BracketRight|Slash|)$/);
  });

  it('runs choices A to D only (DEC-33) and gives Alt+P to Mark for Review on Windows alone (UI-KEY-06)', () => {
    expect(SHELL.filter(action => /^(select|eliminate)/.test(action.id)).map(action => action.id))
      .toEqual(['eliminateA', 'eliminateB', 'eliminateC', 'eliminateD', 'selectA', 'selectB', 'selectC', 'selectD']);
    expect(KEY_ACTIONS.some(action => action[`standard`].some(chord => chord.code === 'Digit5'))).toBe(false);
    const mark = KEY_ACTIONS.find(action => action.id === 'mark')!;
    expect(mark.standard).toHaveLength(2);
    expect(mark.mac).toHaveLength(1);
  });

  it('names a fallback for each chord the OS may keep, and every kept chord is one of ours (ADR 0002 section 5)', () => {
    expect(TAKEN_CHORDS.map(item => `${item.system} ${item.chord}`)).toEqual(['linux Ctrl+Alt+T', 'linux Ctrl+Alt+X', 'windows Ctrl+Alt', 'mac F6']);
    for (const item of TAKEN_CHORDS) {
      expect(typeof text[item.note]).toBe('string');
      for (const id of item.actions ?? []) {
        const action = KEY_ACTIONS.find(entry => entry.id === id)!;
        expect(action.fallback, id).not.toBeNull();
        const column = item.system === 'mac' ? action.mac : action.standard;
        const written = column.map(chord => [chord.ctrl && 'Ctrl', chord.alt && 'Alt', chord.shift && 'Shift', chord.meta && 'Cmd', chord.code.replace(/^Key/, '')].filter(Boolean).join('+'));
        expect(written.some(chord => chord === item.chord || chord.endsWith(item.chord)), `${item.chord} binds ${id}`).toBe(true);
      }
    }
  });
});

describe('every shell binding on both platform styles (UI-KEY-01 to UI-KEY-13)', () => {
  for (const platform of PLATFORMS) {
    describe(platform, () => {
      it.each(cases(platform).map(({ action, chord, index }) => [`${action.id} ${index}`, action, chord] as const))(
        '%s runs its action once and prevents the default', (_, action, chord) => {
          const { keys, runs } = dispatcher(platform);
          const event = eventOf(chord);
          expect(keys.keydown(event)).toBe(true);
          expect(event.prevented).toBe(true);
          expect(keys.keydown(eventOf(chord, { repeat: true })), 'a held chord is consumed').toBe(true);
          expect(runs).toEqual([action.id]);
        });

      it.each(cases(platform).map(({ action, chord, index }) => [`${action.id} ${index}`, action, chord] as const))(
        '%s also matches when the engine reports the key as Unidentified', (_, action, chord) => {
          const { keys, runs } = dispatcher(platform);
          expect(keys.keydown(eventOf(chord, { key: 'Unidentified' }))).toBe(true);
          expect(runs).toEqual([action.id]);
        });

      it.each(SHELL.map(action => [action.id, action] as const))('%s runs from its fallback, Control + comma then one key', (_, action) => {
        const { keys, runs } = dispatcher(platform);
        expect(keys.keydown(press({ key: ',', code: 'Comma', ctrlKey: true }))).toBe(true);
        expect(keys.keydown(press({ key: 'x', code: action.fallback! }))).toBe(true);
        expect(runs).toEqual([action.id]);
      });

      it('leaves the other column\'s chords alone where they differ', () => {
        const other = platform === 'mac' ? 'standard' : 'mac';
        const own = SHELL.flatMap(action => action[platform]);
        for (const { chord } of cases(other)) {
          if (own.some(mine => same(mine, chord))) continue;
          const { keys, runs } = dispatcher(platform);
          const event = eventOf(chord);
          expect(keys.keydown(event), JSON.stringify(chord)).toBe(false);
          expect([event.prevented, runs]).toEqual([false, []]);
        }
      });
    });
  }

  it('keeps unmapped combinations and the zoom and editor keys at their defaults', () => {
    for (const platform of PLATFORMS) {
      const { keys, runs } = dispatcher(platform);
      const owned = KEY_ACTIONS.filter(action => action.owner !== 'shell').flatMap(action => action[platform]);
      const unmapped = [press({ key: 'q', code: 'KeyQ', ctrlKey: true, altKey: true }), press({ key: 'Tab', code: 'Tab' }),
        press({ key: 'a', code: 'KeyA', ctrlKey: true }), press({ key: 'F5', code: 'F5' }), ...owned.map(chord => eventOf(chord))];
      for (const event of unmapped) {
        expect(keys.keydown(event), `${platform} ${event.code}`).toBe(false);
        expect(event.prevented).toBe(false);
      }
      expect(runs).toEqual([]);
    }
  });
});

describe('typing fields (DEC-64: native editing wins)', () => {
  /** Chords that could type or edit text: letters with one modifier, Ctrl+Shift with a digit, Cmd+Shift+V. */
  const letterChords = (platform: Platform) => cases(platform).filter(({ chord }) => !typingSafe(chord));
  const safeChords = (platform: Platform) => cases(platform).filter(({ chord }) => typingSafe(chord));

  it('classes the table as expected: function keys and two-modifier chords cannot type', () => {
    expect(letterChords('standard').map(({ action }) => action.id))
      .toEqual(['mark', 'annotate', 'selectA', 'selectB', 'selectC', 'selectD', 'lineReader']);
    expect(letterChords('mac').map(({ action }) => action.id)).toEqual(['mark', 'annotate', 'lineReader']);
  });

  for (const platform of PLATFORMS) {
    it.each(letterChords(platform).map(({ action, chord, index }) => [`${platform} ${action.id} ${index}`, chord] as const))(
      '%s does nothing in a field and leaves the key to it', (_, chord) => {
        const { keys, runs } = dispatcher(platform);
        const event = eventOf(chord, { target: FIELD });
        expect(keys.keydown(event)).toBe(false);
        expect([event.prevented, runs]).toEqual([false, []]);
      });

    it.each(SHELL.map(action => [`${platform} ${action.id}`, action] as const))(
      '%s: its fallback key typed without the prefix is ordinary typing', (_, action) => {
        const { keys, runs } = dispatcher(platform);
        const event = press({ key: action.fallback!.replace(/^(Key|Digit)/, '').toLowerCase(), code: action.fallback!, target: FIELD });
        expect(keys.keydown(event)).toBe(false);
        expect([event.prevented, runs]).toEqual([false, []]);
      });

    it.each(safeChords(platform).map(({ action, chord, index }) => [`${platform} ${action.id} ${index}`, action, chord] as const))(
      '%s acts from a field only when the action opts in', (_, action, chord) => {
        const opted = dispatcher(platform);
        expect(opted.keys.keydown(eventOf(chord, { target: FIELD }))).toBe(true);
        expect(opted.runs).toEqual([action.id]);
        const plain = dispatcher(platform, { inEditable: false });
        expect(plain.keys.keydown(eventOf(chord, { target: FIELD }))).toBe(false);
        expect(plain.runs).toEqual([]);
      });
  }

  it('sends an editor fallback to the editor, and an app fallback from the editor to the app', () => {
    const { keys, runs, delivered } = dispatcher('standard');
    for (const action of KEY_ACTIONS.filter(entry => entry.owner === 'editor')) {
      keys.keydown(press({ key: ',', code: 'Comma', ctrlKey: true, target: FIELD }));
      expect(keys.keydown(press({ key: 'x', code: action.fallback!, target: FIELD }))).toBe(true);
    }
    expect(delivered).toEqual(KEY_ACTIONS.filter(entry => entry.owner === 'editor').map(entry => entry.id));
    keys.keydown(press({ key: ',', code: 'Comma', ctrlKey: true, target: FIELD }));
    keys.keydown(press({ key: 't', code: 'KeyT', target: FIELD }));
    expect(runs).toEqual(['timer']);
  });
});

describe('modal dialogs, AltGraph and composition', () => {
  it('runs nothing behind a modal dialog except the shortcut that dialog owns (DEC-17)', () => {
    for (const platform of PLATFORMS) {
      const generic = dispatcher(platform, { modal: null });
      for (const { chord } of cases(platform)) {
        const event = eventOf(chord);
        expect(generic.keys.keydown(event)).toBe(false);
        expect(event.prevented).toBe(false);
      }
      expect(generic.keys.keydown(press({ key: ',', code: 'Comma', ctrlKey: true })), 'no prefix behind a modal').toBe(false);
      expect(generic.runs).toEqual([]);

      const list = dispatcher(platform, { modal: 'shortcuts' });
      for (const { chord } of cases(platform)) list.keys.keydown(eventOf(chord));
      list.keys.keydown(press({ key: ',', code: 'Comma', ctrlKey: true }));
      list.keys.keydown(press({ key: 'l', code: 'KeyL' }));
      list.keys.keydown(press({ key: ',', code: 'Comma', ctrlKey: true }));
      list.keys.keydown(press({ key: '/', code: 'Slash' }));
      expect(list.runs).toEqual(['shortcuts', 'shortcuts']);
      expect(list.delivered).toEqual([]);
    }
  });

  const timer = (more: Partial<KeyEventLike> & { altGraph?: boolean }) => {
    const { altGraph, ...rest } = more;
    return press({ key: 't', code: 'KeyT', ctrlKey: true, altKey: true, getModifierState: name => name === 'AltGraph' && !!altGraph, ...rest });
  };
  it.each([
    ['Ctrl+Alt+T', timer({}), true],
    ['Ctrl+Alt+T reported as AltGraph (Windows)', timer({ altGraph: true }), false],
    ['dead key reported as Ctrl+Alt+T', timer({ key: 'Dead' }), false],
    ['Ctrl+Alt+T on another layout, by physical key', timer({ key: 'и' }), true],
    ['AltGraph typing another character', timer({ altGraph: true, key: 'ŧ' }), false],
    ['AltGraph alone (Linux)', timer({ ctrlKey: false, altKey: false, altGraph: true, key: 'ŧ' }), false],
    ['Ctrl+T', timer({ altKey: false }), false],
    ['Alt+T', timer({ ctrlKey: false }), false],
    ['Ctrl+Alt+Shift+T', timer({ shiftKey: true, key: 'T' }), false],
    ['Ctrl+Cmd+Alt+T', timer({ metaKey: true }), false],
    ['Ctrl+Alt+Y', timer({ code: 'KeyY', key: 'y' }), false],
    ['composition', timer({ isComposing: true }), false],
    ['an IME key code', timer({ keyCode: 229 }), false],
  ])('the timer chord: %s → %s (UI-KEY-05)', (_, event, expected) => {
    const { keys, runs } = dispatcher('standard');
    expect(keys.keydown(event)).toBe(expected);
    expect(runs).toEqual(expected ? ['timer'] : []);
  });

  it('matches the directions chord with exact modifiers on each platform (UI-KEY-04)', () => {
    const d = (more: Partial<KeyEventLike>) => press({ key: 'D', code: 'KeyD', shiftKey: true, ...more });
    const directions = (platform: Platform, event: KeyEventLike) => {
      const { keys, runs } = dispatcher(platform);
      keys.keydown(event);
      return runs.includes('directions');
    };
    expect(directions('standard', d({ ctrlKey: true, altKey: true }))).toBe(true);
    expect(directions('mac', d({ ctrlKey: true, metaKey: true }))).toBe(true);
    expect(directions('mac', d({ ctrlKey: true, altKey: true }))).toBe(false);
    expect(directions('standard', d({ ctrlKey: true, altKey: true, shiftKey: false, key: 'd' }))).toBe(false);
    expect(directions('standard', d({ ctrlKey: true, altKey: true, metaKey: true }))).toBe(false);
    expect(directions('standard', d({ ctrlKey: true, altKey: true, code: 'KeyF', key: 'F' }))).toBe(false);
  });

  it('matches digits by physical key, whatever Shift or Option types (UI-KEY-09, UI-KEY-10)', () => {
    const select = KEY_ACTIONS.find(action => action.id === 'selectA')!;
    expect(matches(press({ key: '!', code: 'Digit1', ctrlKey: true, shiftKey: true }), select.standard[0])).toBe(true);
    expect(matches(press({ key: '1', code: 'Numpad1', ctrlKey: true, shiftKey: true }), select.standard[0])).toBe(false);
    const strike: KeyAction = KEY_ACTIONS.find(action => action.id === 'eliminateA')!;
    expect(matches(press({ key: '¡', code: 'Digit1', metaKey: true, altKey: true }), strike.mac[0])).toBe(true);
  });
});
