import { describe, expect, it } from 'vitest';
import { harness } from '../testing/session-support';
import { lineReaderShortcut, lineReaderShown, lineReaderSwitchable, toggleLineReader } from './reader';

describe('the line reader switch (UI-LNR-01, DEC-53)', () => {
  it('is off when the attempt starts and turns over with each toggle', () => {
    const h = harness();
    h.start();
    expect([h.attempt().prefs.lineReader, lineReaderShown(h.engine.getState())]).toEqual([false, false]);
    toggleLineReader(h.engine);
    expect([h.attempt().prefs.lineReader, lineReaderShown(h.engine.getState())]).toEqual([true, true]);
    toggleLineReader(h.engine);
    expect(h.attempt().prefs.lineReader).toBe(false);
  });

  it('stays on through navigation, the review page and the change of section, drawing only on working screens', () => {
    const h = harness();
    h.start();
    toggleLineReader(h.engine);
    h.send({ type: 'next' });
    expect(lineReaderShown(h.engine.getState())).toBe(true);
    h.send({ type: 'openReview' });
    expect([lineReaderSwitchable(h.engine.getState()), lineReaderShown(h.engine.getState())], 'switchable, not drawn on review').toEqual([true, false]);
    h.send({ type: 'endSection', confirmed: true });
    expect([h.phase().kind, lineReaderSwitchable(h.engine.getState()), lineReaderShown(h.engine.getState())]).toEqual(['break', false, false]);
    h.send({ type: 'skipBreak' });
    expect([h.phase(), lineReaderShown(h.engine.getState())]).toEqual([{ kind: 'question', section: 'II', index: 0 }, true]);
  });

  it('is saved with the attempt, so a restored sitting finds it, and a new attempt starts off', () => {
    const h = harness();
    h.start();
    toggleLineReader(h.engine);
    const snapshot = h.engine.snapshot();
    const again = harness();
    expect(again.engine.restore(snapshot).ok).toBe(true);
    expect(lineReaderShown(again.engine.getState())).toBe(true);
    const fresh = harness();
    fresh.start();
    expect(fresh.attempt().prefs.lineReader).toBe(false);
  });

  it('cannot be switched where the header is not live or the window is read-only', () => {
    const h = harness();
    h.setup();
    expect(lineReaderSwitchable(h.engine.getState())).toBe(false);
    toggleLineReader(h.engine);
    expect(h.attempt().prefs.lineReader).toBe(false);
    h.send({ type: 'beginSection' });
    h.send({ type: 'setReadOnly', readOnly: true });
    expect(lineReaderSwitchable(h.engine.getState())).toBe(false);
    expect(lineReaderShortcut(h.engine).available()).toBe(false);
  });

  it('binds Ctrl+L, Cmd+L on Mac, and the fallback L (UI-KEY-11, DEC-64)', () => {
    const h = harness();
    h.start();
    const shortcut = lineReaderShortcut(h.engine);
    expect([shortcut.id, shortcut.requirement, shortcut.standard, shortcut.mac, shortcut.fallback]).toEqual(['lineReader', 'UI-KEY-11',
      [{ code: 'KeyL', ctrl: true, alt: false, shift: false, meta: false }], [{ code: 'KeyL', ctrl: false, alt: false, shift: false, meta: true }], 'KeyL']);
    expect(shortcut.available()).toBe(true);
    shortcut.run();
    expect(h.attempt().prefs.lineReader).toBe(true);
  });
});
