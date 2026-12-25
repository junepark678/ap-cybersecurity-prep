import { existsSync, readFileSync, realpathSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { createEngine } from '../../engine';
import { FakeClock, practice } from '../../testing/session-fixtures';
import { full, harness } from '../../testing/session-support';
import { text } from '../../text/catalogue';
import { SHORTCUTS, platformOf } from './keymap';
import { FONT_NOTICES, PACKAGE_NOTICES } from './licences';
import { beneathBreak, offersMore, screenOf } from './phase';

const app = resolve(import.meta.dirname, '../../..');
const readJson = (path: string) => JSON.parse(readFileSync(path, 'utf8'));
const untimed = { ...practice, timing: 'untimed' as const };

describe('the licence notices Help shows (ADR 0002 section 13)', () => {
  // The same walk as scripts/build.mjs: every runtime dependency and theirs, then every vendored typeface.
  function runtimePackages(): Map<string, string> {
    const found = new Map<string, string>();
    const visit = (name: string, from: string) => {
      const roots = [resolve(app, 'node_modules'), ...(createRequire(from).resolve.paths(name) ?? [])];
      const path = roots.map(root => resolve(root, name, 'package.json')).find(file => existsSync(file));
      if (!path) throw new Error('Missing runtime dependency ' + name);
      const file = realpathSync(path);
      const metadata = readJson(file);
      if (found.has(metadata.name)) return;
      found.set(metadata.name, metadata.license);
      for (const dependency of Object.keys(metadata.dependencies ?? {})) visit(dependency, file);
    };
    for (const dependency of Object.keys(readJson(resolve(app, 'package.json')).dependencies)) visit(dependency, resolve(app, 'package.json'));
    return found;
  }

  it('names every package the build writes into THIRD-PARTY-LICENSES.txt, and no other', () => {
    expect(Object.keys(PACKAGE_NOTICES).sort()).toEqual([...runtimePackages().keys()].sort());
  });

  it('names every vendored typeface, and each line gives the licence the package or manifest records', () => {
    const roles = Object.values(readJson(resolve(app, 'src/assets/fonts/fonts.json')).roles) as { family: string; licence: string }[];
    expect(Object.keys(FONT_NOTICES).sort()).toEqual(roles.map(role => role.family).sort());
    for (const role of roles) expect(role.licence).toBe('OFL-1.1');
    for (const key of Object.values(FONT_NOTICES)) expect(text[key]).toMatch(/SIL Open Font License 1\.1$/);
    const spelled: Record<string, RegExp> = {
      MIT: /MIT License$/, 'BSD-3-Clause': /BSD 3-Clause License$/,
      // Taken under its MIT option, as scripts/build-app.mjs does.
      'Apache-2.0 OR MIT': /MIT License$/
    };
    const licences = runtimePackages();
    for (const [name, key] of Object.entries(PACKAGE_NOTICES)) {
      expect(text[key], name).toMatch(spelled[licences.get(name)!]);
      expect(text[key].startsWith(name === 'ajv' ? 'Ajv' : name === 'preact' ? 'Preact' : name), name).toBe(true);
    }
  });
});

describe('the shortcut list (UI-MORE-07, DEC-64)', () => {
  const flow = readFileSync(resolve(app, '../specs/ui/requirements-flow.yaml'), 'utf8');

  it('labels every row from the catalogue and cites a defined keyboard requirement', () => {
    for (const row of SHORTCUTS) {
      expect(typeof text[row.label], row.requirement).toBe('string');
      expect(flow, row.requirement).toContain(`- id: ${row.requirement}\n`);
    }
    expect(new Set(SHORTCUTS.map(row => row.requirement)).size).toBe(SHORTCUTS.length);
  });

  it('omits pause and fifth-choice bindings (DEC-64, DEC-33) and leaves zoom without a fallback (DEC-02)', () => {
    expect(SHORTCUTS.map(row => row.requirement)).not.toContain('UI-KEY-20');
    for (const row of SHORTCUTS) expect(`${row.windows} ${row.mac} ${row.fallback}`).not.toMatch(/5/);
    expect(SHORTCUTS.find(row => row.requirement === 'UI-KEY-12')!.fallback).toBeNull();
    expect(SHORTCUTS.find(row => row.requirement === 'UI-KEY-07')).toMatchObject({ windows: 'Ctrl+H', mac: 'Ctrl+H' });
  });

  it('shows the Mac column on a Mac and the Windows column elsewhere, Linux included', () => {
    expect(platformOf('MacIntel')).toBe('mac');
    expect(platformOf('iPad')).toBe('mac');
    expect(platformOf('Win32')).toBe('windows');
    expect(platformOf('Linux x86_64')).toBe('windows');
    expect(platformOf('')).toBe('windows');
  });
});

describe('the screen beneath an unscheduled break (DEC-27)', () => {
  it('is the question it was taken from, at the same index, or the review page', () => {
    const h = harness();
    h.start();
    h.send({ type: 'goToQuestion', index: 6 });
    expect(offersMore(h.phase())).toBe(true);
    h.send({ type: 'startUnscheduledBreak', confirmed: true });
    expect(h.phase()).toEqual({ kind: 'unscheduledBreak', section: 'I', returnTo: 'question' });
    expect(offersMore(h.phase())).toBe(false);
    expect(beneathBreak(h.engine.getState()).phase).toEqual({ kind: 'question', section: 'I', index: 6 });
    h.send({ type: 'endUnscheduledBreak' });
    h.send({ type: 'openReview' });
    h.send({ type: 'startUnscheduledBreak', confirmed: true });
    expect(beneathBreak(h.engine.getState()).phase).toEqual({ kind: 'review', section: 'I' });
    expect(screenOf(h.phase())).toBe('unscheduledBreak:I');
    h.send({ type: 'endUnscheduledBreak' });
    expect(h.phase()).toEqual({ kind: 'review', section: 'I' });
  });

  it('leaves every other state as it is', () => {
    const h = harness();
    expect(beneathBreak(h.engine.getState())).toBe(h.engine.getState());
    h.start();
    expect(beneathBreak(h.engine.getState())).toBe(h.engine.getState());
  });
});

describe('the engine flows the More menu drives', () => {
  it('runs the section clock through an unscheduled break: three minutes away, three minutes less', () => {
    const h = harness();
    h.start();
    const before = h.attempt().sections.I.remainingSeconds!;
    h.send({ type: 'startUnscheduledBreak', confirmed: true });
    h.advance(3 * 60_000);
    expect(h.attempt().sections.I.remainingSeconds).toBe(before - 180);
    h.send({ type: 'endUnscheduledBreak' });
    expect(h.attempt().sections.I.remainingSeconds).toBe(before - 180);
  });

  it('moves on to the scheduled break when the time runs out during an unscheduled break, and refuses to resume', () => {
    const h = harness();
    h.start();
    h.send({ type: 'startUnscheduledBreak', confirmed: true });
    h.advance(h.attempt().sections.I.remainingSeconds! * 1000);
    expect(h.phase()).toEqual({ kind: 'break', ended: false });
    expect(h.engine.dispatch({ type: 'endUnscheduledBreak' })).toEqual({ ok: false, reason: 'wrongPhase' });
  });

  it('needs the acknowledgment for both confirmations', () => {
    const h = harness();
    h.start();
    expect(h.engine.dispatch({ type: 'startUnscheduledBreak', confirmed: false })).toEqual({ ok: false, reason: 'needsConfirmation' });
    expect(h.engine.dispatch({ type: 'exitToHome', confirmed: false })).toEqual({ ok: false, reason: 'needsConfirmation' });
  });

  it('saves on exit the last working position, and resuming three minutes later restores it with three minutes less', () => {
    const clock = new FakeClock();
    const h = harness(full.pack, clock);
    h.start();
    h.send({ type: 'goToQuestion', index: 4 });
    h.send({ type: 'selectOption', question: 5, option: 'C' });
    h.send({ type: 'openReview' });
    const before = h.attempt().sections.I.remainingSeconds!;
    h.send({ type: 'exitToHome', confirmed: true });
    expect(h.phase()).toEqual({ kind: 'home' });
    const saved = h.engine.snapshot();
    expect(saved.phase).toEqual({ kind: 'question', section: 'I', index: 4 });
    clock.advance(3 * 60_000);
    const again = createEngine({ clock, newId: () => 'other', getQuestions: id => (id === full.pack.exam ? full.pack : undefined) });
    expect(again.restore(saved)).toEqual({ ok: true });
    const state = again.getState();
    expect(state.phase).toEqual({ kind: 'question', section: 'I', index: 4 });
    expect(state.attempt!.questions[5].selected).toBe('C');
    expect(state.attempt!.sections.I.remainingSeconds).toBe(before - 180);
  });

  it('keeps untimed sections untimed through a break and an exit', () => {
    const h = harness();
    h.start('I', untimed);
    h.send({ type: 'startUnscheduledBreak', confirmed: true });
    h.advance(10 * 60 * 60_000);
    expect(h.phase().kind).toBe('unscheduledBreak');
    expect(h.attempt().sections.I.remainingSeconds).toBeNull();
    h.send({ type: 'endUnscheduledBreak' });
    h.send({ type: 'exitToHome', confirmed: true });
    expect(h.phase()).toEqual({ kind: 'home' });
  });
});
