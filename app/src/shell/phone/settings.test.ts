// What the phone's Settings is told, and what its taps do (#710). `fixtures/settings.json` holds one part for every
// state of its pages: `SettingsTest.kt` reads each as the phone does, and a debug build shows them.
// `UPDATE_FIXTURES=1` writes the file anew.
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { messages, type SyncSetup, type SyncView } from '../../screens/trainer';
import { DEVICE, NOW, PHONE } from '../../testing/trainer-learners';
import { lineWriter, syntheticLog } from '../../testing/trainer-log';
import { foldLearner } from '../../trainer/model';
import type { Line, NewEvent, TrainerIndex } from '../../trainer/types';
import { PAGES, readIntent, SYNC_ACTS, SYNC_STATES as STATE_NAMES, type Intent, type SettingsPart } from './contract';
import type { Learner } from './parts';
import { createSettings, flaggedOf, packRows, resetOf, SETTINGS_PAGES, settingsBase, starsOf, syncPart } from './settings';
import { PACKS, SYNC_READY, SYNC_STATES } from '../../testing/phone-settings';

const fixture = (name: string) => resolve(import.meta.dirname, 'fixtures', name);
const read = (name: string): unknown => JSON.parse(readFileSync(fixture(name), 'utf8'));

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;

const zone = process.env.TZ;
beforeAll(() => { process.env.TZ = 'UTC'; });
afterAll(() => { if (zone === undefined) delete process.env.TZ; else process.env.TZ = zone; });

const HOUR = 3_600_000;
/** Nobody's progress: answers from a seed, with three flags and a placement left open on the phone. */
function learner(): Learner {
  const write = lineWriter(1_000_000), asked = Object.values(index.pools).flat();
  const [first] = index.skills;
  const lines: Line[] = [
    ...syntheticLog(index, { answers: 400, days: 60, seed: 710 }),
    write('00000000000000f3', { type: 'flag', t: NOW - 30 * HOUR, item: asked[0].id, rev: 1, reason: 'wrong', on: true }),
    write('00000000000000f3', { type: 'flag', t: NOW - 29 * HOUR, item: asked[1].id, rev: 1, reason: 'unclear', on: true }),
    write('00000000000000f3', { type: 'flag', t: NOW - 28 * HOUR, item: asked[2].id, rev: 1, reason: 'hide', on: true }),
    write('00000000000000f3', { type: 'flag', t: NOW - 27 * HOUR, item: asked[3].id, rev: 1, reason: 'hide', on: true }),
    write('00000000000000f3', { type: 'flag', t: NOW - 26 * HOUR, item: asked[3].id, rev: 1, reason: 'hide', on: false }),
    write('00000000000000f3', { type: 'flag', t: NOW - 25 * HOUR, item: 'x-gone-001', rev: 1, reason: 'wrong', on: true }),
    write('00000000000000f3', { type: 'prefs', t: NOW - 24 * HOUR, programs: { [first.program]: { exam: '2027-03-13' }, bc: { on: false } } }),
  ].sort((a, b) => a.t - b.t || (a.id < b.id ? -1 : 1));
  return { index, state: foldLearner(lines, index), lines, now: NOW };
}

const base = (known: Learner, view: SyncView = SYNC_READY, visit = { wrote: null, renameFailed: false } as Parameters<typeof syncPart>[5]): SettingsPart =>
  settingsBase(known, PHONE, syncPart(view, 'android', PHONE, known.lines, known.now, visit), [], '0.1.0');

/** One part for each state, as it goes over the wire. */
function parts(): Record<string, SettingsPart> {
  const known = learner(), made: Record<string, SettingsPart> = {};
  for (const [name, { view, visit }] of Object.entries(SYNC_STATES)) made[`sync-${name}`] = base(known, view, visit);
  const bare: Learner = { ...known, lines: [], state: foldLearner([], index) };
  made.settings = { ...base(known), packs: packRows(PACKS) };
  made['settings-new'] = settingsBase(bare, PHONE, syncPart(SYNC_STATES.off.view, 'android', PHONE, [], NOW), [], '0.1.0');
  made.packs = { ...base(known), packs: packRows(PACKS) };
  made['packs-none'] = base(known);
  made['packs-off'] = base(known, SYNC_STATES.off.view);
  made.stars = { ...base(known), starred: starsOf(known) };
  made.flags = { ...base(known), flagged: flaggedOf(known) };
  made['flags-none'] = { ...base(bare), flagged: flaggedOf(bare) };
  made.reset = { ...base(known), reset: resetOf(known) };
  made['reset-none'] = { ...base(bare), reset: resetOf(bare) };
  made.licences = { ...base(known), licences: { failed: false, groups: [
    { id: 'web', packages: [{ key: 'web/0', name: 'preact', version: '11.3.0', licence: 'MIT' }] },
    { id: 'fonts', packages: [{ key: 'fonts/0', name: 'Noto Serif', version: '2.015', licence: 'OFL-1.1' }] },
    { id: 'rust', packages: [{ key: 'rust/0', name: 'tauri', version: '2.13.0', licence: 'Apache-2.0 OR MIT' }, { key: 'rust/1', name: 'serde', version: '1.0.228', licence: 'MIT OR Apache-2.0' }] },
    { id: 'java', packages: [{ key: 'java/0', name: 'androidx.compose.material3:material3', version: '1.5.0', licence: 'Apache-2.0' }] },
  ] } };
  made['licences-failed'] = { ...base(known), licences: { failed: true, groups: [] } };
  return JSON.parse(JSON.stringify(made)) as Record<string, SettingsPart>;
}

describe('what Settings is told (#710)', () => {
  it('sends the parts of the fixture, one for every state', () => {
    const sent = parts();
    if (process.env.UPDATE_FIXTURES) writeFileSync(fixture('settings.json'), `${JSON.stringify(sent, null, 1)}\n`);
    expect(sent).toEqual(read('settings.json'));
  });

  it('reaches every state the sync folder knows, and says each as the desktop finds it', () => {
    const said = new Set<string>();
    for (const [name, { view, visit }] of Object.entries(SYNC_STATES)) {
      const known = learner(), part = syncPart(view, 'android', PHONE, known.lines, NOW, visit);
      const found = messages(view, 'android', NOW);
      // The same states in the same order, with nothing added or left out.
      expect(part.lines.map(({ state }) => state), name).toEqual(found.map(({ state }) => state === 'gapOne' ? 'gap' : state === 'lacksMany' ? 'lacks' : state));
      expect(part.lines.map(({ attention }) => attention), name).toEqual(found.map(({ attention }) => attention));
      for (const { state } of part.lines) said.add(state);
      expect(part.state, name).toBe(view.review ? 'review' : view.pass?.folder === 'off' ? 'off' : found.some(({ attention }) => attention) ? 'fault' : 'on');
    }
    // `denied` is a computer's: Android withdraws.
    expect([...said].sort()).toEqual(STATE_NAMES.filter(state => state !== 'denied').sort());
    expect(syncPart(SYNC_STATES.withdrawn.view, 'linux', PHONE, [], NOW).lines[0]).toMatchObject({ state: 'denied', act: 'choose' });
  });

  it('gives a fault its button and its cause, and a state its numbers', () => {
    const line = (name: string) => syncPart(SYNC_STATES[name].view, 'android', PHONE, [], NOW).lines;
    expect(line('unsaved')[0]).toEqual({ state: 'unsaved', attention: true, act: 'retry' });
    expect(line('missing')[0]).toEqual({ state: 'missing', attention: true, act: 'choose' });
    expect(line('withdrawn')[0]).toEqual({ state: 'withdrawn', attention: true, act: 'choose' });
    expect(line('unwritten')[0]).toEqual({ state: 'unwritten', attention: true, cause: 'io' });
    expect(line('unwritten-read-only')[0]).toEqual({ state: 'unwritten', attention: true, cause: 'read-only' });
    expect(line('own-storage')[0]).toEqual({ state: 'ownStorage', attention: true, cause: 'no-space' });
    expect(line('ready')).toEqual([{ state: 'ready', attention: false, name: 'Laptop', at: NOW - 20 * HOUR }]);
    expect(line('ready-alone')).toEqual([{ state: 'ready', attention: false }]);
    expect(line('gap')).toEqual([{ state: 'gap', attention: false, name: 'Laptop', count: 14 }, { state: 'gap', attention: false, count: 3 }]);
    expect(line('lacks-many')).toEqual([{ state: 'lacks', attention: false, name: 'Laptop', count: 2 }]);
    expect(line('clock')[0]).toEqual({ state: 'clock', attention: true });
  });

  it('lists this device first, and in a folder that waits only the devices worth naming', () => {
    const known = learner();
    const { devices, answers, label, at } = syncPart(SYNC_STATES['ready-many'].view, 'android', PHONE, known.lines, NOW);
    expect(devices).toEqual([
      { name: 'Phone', own: true, lastAnswer: expect.any(Number) as number },
      { name: 'Laptop', own: false, lastAnswer: NOW - 20 * HOUR }, { name: null, own: false, lastAnswer: NOW - 50 * HOUR },
    ]);
    expect(answers).toBe(known.lines.filter(({ type }) => type === 'answer').length);
    expect([label, at]).toEqual(['Documents/apcy-sync', NOW - 120_000]);
    const { review } = syncPart(SYNC_STATES['review-holds'].view, 'android', PHONE, known.lines, NOW);
    expect(review).toMatchObject({ kind: 'holds', label: 'Documents/apcy-sync', instead: null });
    expect(review!.devices.map(({ name, answers: count }) => [name, count])).toEqual([['Laptop', 1204], [null, 1], ['Old phone', 0]]);
    expect(syncPart(SYNC_STATES['review-above'].view, 'android', PHONE, [], NOW).review).toMatchObject({ kind: 'above', instead: 'apcy-sync', devices: [] });
    expect(syncPart(SYNC_STATES['review-own'].view, 'android', PHONE, [], NOW).review).toMatchObject({ kind: 'own', instead: 'apcy-sync' });
  });

  it('names a flagged question that is made from a template by its skill, as any other', () => {
    const [skill] = index.skills.filter(({ id }) => index.pools[id]?.length), [entry] = index.pools[skill.id];
    const made: TrainerIndex = { ...index, pools: { ...index.pools, [skill.id]: [{ ...entry, id: 'cy-9-9-t1h', n: 12 }] } };
    const write = lineWriter(1_000_000);
    const lines: Line[] = ['cy-9-9-t1h-008', 'cy-8-8-t1h-008'].map((item, k) => write('00000000000000f3', { type: 'flag', t: NOW - (9 - k) * HOUR, item, rev: 1, reason: 'unclear', on: true }));
    const flagged = flaggedOf({ index: made, state: foldLearner(lines, made), lines, now: NOW });
    // One of a template that the bank does not have goes by its id, as any question that is gone.
    expect(flagged.map(({ item, skill: name }) => [item, name])).toEqual([['cy-8-8-t1h-008', 'cy-8-8-t1h-008'], ['cy-9-9-t1h-008', skill.title]]);
  });

  it('tells each page what it shows, and the others not', () => {
    const known = learner(), part = base(known);
    expect(part.programs.find(({ id }) => id === index.skills[0].program)).toMatchObject({ on: true, exam: '2027-03-13' });
    expect(part.programs.find(({ id }) => id === 'bc')).toMatchObject({ on: false });
    expect(part.placement.map(({ id }) => id)).toEqual(part.programs.filter(({ on }) => on).map(({ id }) => id));
    expect(part.today).toBe('2026-12-25');
    expect([part.stars, part.flags]).toEqual([starsOf(known).flatMap(unit => unit.skills).filter(({ on }) => on).length, 4]);
    expect(Object.keys(part)).not.toContain('starred');
    // A flag that was taken back is not listed, and a question that is gone goes by its id.
    expect(flaggedOf(known).map(({ skill, reason }) => [skill, reason])).toEqual([
      ['x-gone-001', 'wrong'], [expect.any(String), 'hide'], [expect.any(String), 'unclear'], [expect.any(String), 'wrong'],
    ]);
    const reset = resetOf(known);
    expect(reset.all.answers).toBe(reset.skills.reduce((sum, { answers }) => sum + answers, 0));
    expect(reset.all.mocks).toBeGreaterThan(0);
    expect(packRows(PACKS).map(({ name, questions, refused, arriving }) => [name, questions, refused, arriving])).toContainEqual(['boundaries', 12, null, false]);
  });
});

describe('what a tap in Settings does (#710)', () => {
  function made(view: SyncView = SYNC_READY) {
    const calls: string[] = [], saved: NewEvent[] = [], written: (() => void)[] = [];
    let wrote: (done: boolean) => void = () => {};
    const sync = {
      platform: 'android', view: () => view, subscribe: () => () => {},
      log: { dev: PHONE, rename: (name: string) => { calls.push(`rename ${name}`); return name === 'Full' ? Promise.reject(new Error('full')) : Promise.resolve(); } },
      choose: async () => { calls.push('choose'); }, accept: async () => { calls.push('accept'); }, stop: async () => { calls.push('stop'); },
      retry: async () => { calls.push('retry'); }, writeEverything: () => { calls.push('write'); return new Promise<boolean>(done => { wrote = done; }); },
    } as unknown as SyncSetup;
    let published = 0;
    const known = learner();
    const settings = createSettings({
      sync, packs: null, dev: () => PHONE, stored: () => known.lines, version: '0.1.0', publish: () => { published += 1; }, save: event => { saved.push(event); return new Promise<void>(done => { written.push(done); }); },
      licences: { list: () => Promise.resolve([{ id: 'web', packages: [{ name: 'preact', version: '11.3.0', licence: 'MIT', texts: [0] }] }]), texts: () => Promise.resolve(['The MIT License']) },
    });
    const act = (intent: Intent) => settings.act(readIntent(JSON.stringify(intent))!, known);
    /** The writes that were asked for are done, in the store or not. */
    const settled = async () => { for (const done of written.splice(0)) done(); await settle(); };
    return { settings, known, calls, saved, act, settled, wrote: (done: boolean) => wrote(done), published: () => published };
  }
  const settle = () => new Promise(done => { setTimeout(done); });

  it('hands every act of the folder to the engine as it is', async () => {
    const { act, calls, settings, known, wrote } = made();
    for (const each of SYNC_ACTS) expect(act({ type: 'sync', act: each })).toBe(true);
    expect(calls).toEqual(['choose', 'accept', 'stop', 'write', 'retry']);
    expect(settings.part(known, 'sync').sync.wrote).toBeNull();
    wrote(true);
    await settle();
    expect(settings.part(known, 'sync').sync.wrote).toBe(true);
    // The word of it is for the visit on which it was asked.
    settings.arrive('settings');
    expect(settings.part(known, 'sync').sync.wrote).toBeNull();
  });

  it('renames this device, and says when the name was not saved', async () => {
    const { act, calls, settings, known } = made();
    act({ type: 'rename', name: ' Pocket ' });
    await settle();
    expect(calls).toEqual(['rename Pocket']);
    expect(settings.part(known, 'sync').sync.failed).toBeNull();
    act({ type: 'rename', name: 'Full' });
    await settle();
    expect(settings.part(known, 'sync').sync.failed).toBe('rename');
    expect(readIntent(JSON.stringify({ type: 'rename', name: '   ' }))).toBeNull();
    expect(readIntent(JSON.stringify({ type: 'rename', name: 'x'.repeat(65) }))).toBeNull();
  });

  it('writes a star, the end of a flag and a reset as the desktop does', () => {
    const { act, saved, known } = made();
    const flagged = flaggedOf(known), [unit] = starsOf(known), dim = unit.skills.find(({ on }) => !on)!;
    act({ type: 'star', skill: dim.id, on: true });
    act({ type: 'star', skill: 'no-such-skill', on: true });
    act({ type: 'unflag', item: flagged[0].item });
    act({ type: 'unflag', item: 'never-flagged' });
    act({ type: 'reset', scope: 'all' });
    act({ type: 'reset', scope: dim.id });
    act({ type: 'reset', scope: 'no-such-skill' });
    const upto = { [DEVICE]: expect.any(Number) as number, [PHONE]: expect.any(Number) as number, '00000000000000f3': 7 };
    expect(saved).toEqual([
      { type: 'prefs', stars: { [dim.id]: true } },
      { type: 'flag', item: flagged[0].item, rev: 1, reason: flagged[0].reason, on: false },
      { type: 'reset', scope: 'all', upto },
      { type: 'reset', scope: dim.id, upto },
    ]);
  });

  it('reads the licences when their page opens, and one text for the page that shows it', async () => {
    const { act, settings, known } = made();
    expect(settings.part(known, 'licences').licences).toBeUndefined();
    settings.arrive('licences');
    await settle();
    expect(settings.part(known, 'licences').licences).toEqual({ failed: false, groups: [{ id: 'web', packages: [{ key: 'web/0', name: 'preact', version: '11.3.0', licence: 'MIT' }] }] });
    expect(settings.part(known, 'settings').licences).toBeUndefined();
    expect(settings.settled()).toBe(true);
    act({ type: 'read', what: 'web/0' });
    expect(settings.settled()).toBe(false);
    await settle();
    expect(settings.settled()).toBe(true);
    act({ type: 'read', what: 'sync' });
    expect(settings.settled()).toBe(true);
  });

  it('leaves the intents of other pages to them, and names its own pages', () => {
    const { act } = made();
    expect(act({ type: 'start' })).toBe(false);
    expect(act({ type: 'placement', program: 'bc' })).toBe(false);
    for (const page of SETTINGS_PAGES) expect(PAGES).toContain(page);
  });

  it('counts a second tap on the star while the first is being written, and holds a tap against the record once it is', async () => {
    const { act, saved, known, settled } = made();
    const [unit] = starsOf(known), dim = unit.skills.find(({ on }) => !on)!, star = (on: boolean) => { act({ type: 'star', skill: dim.id, on }); };
    // On, and off again before the first is in the record: the phone shows each tap at once.
    star(true);
    star(false);
    star(false);
    expect(saved).toEqual([{ type: 'prefs', stars: { [dim.id]: true } }, { type: 'prefs', stars: { [dim.id]: false } }]);
    // The record still says that there is no star, as it did before: what is asked for now is held against it again.
    await settled();
    star(false);
    expect(saved).toHaveLength(2);
    star(true);
    expect(saved).toHaveLength(3);
  });

  it('reads every intent of Settings as the phone writes it, and nothing else', () => {
    const written = read('intents-settings.json') as Intent[];
    expect(new Set(written.map(({ type }) => type))).toEqual(new Set(['at', 'placement', 'sync', 'rename', 'star', 'unflag', 'reset', 'read']));
    for (const intent of written) expect(readIntent(JSON.stringify(intent))).toEqual(intent);
    for (const message of [
      '{"type":"placement","program":"art"}', '{"type":"sync","act":"delete"}', '{"type":"rename","name":7}', '{"type":"star","skill":"a","on":"yes"}',
      '{"type":"unflag"}', '{"type":"reset","scope":""}', '{"type":"read","what":""}',
    ]) expect(readIntent(message), message).toBeNull();
  });
});
