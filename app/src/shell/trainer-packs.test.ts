// Dropped packs from the folder to the learner's records (#539): the shipped check, the real log, the sync pass, the
// set controller and the report, over a folder and a private store in memory.
import Ajv2020 from 'ajv/dist/2020.js';
import { readFileSync } from 'node:fs';
import { describe, expect, it, vi } from 'vitest';
import { readDroppedPack } from '../content/dropped-pack';
import type { TrainerIndex, TrainerItem, TrainerPack } from '../content/generated/trainer';
import { createSync } from '../sync/engine';
import { createShelf, UNFINISHED } from '../sync/packs';
import { createReport, type ReportDocument } from '../sync/report';
import { droppedItem, droppedPack } from '../testing/dropped-pack';
import { fakePrivateStore, fakeSyncFolder, nativeFailure } from '../trainer/fakes';
import { openEventLog } from '../trainer/log';
import { foldLearner } from '../trainer/model';
import { createBank } from '../trainer/packs';
import { createSetController, type Step } from '../trainer/set';

const schema = (name: string): object => JSON.parse(readFileSync(new URL(`../../../schemas/${name}.schema.json`, import.meta.url), 'utf8'));
const ajv = new Ajv2020({ strict: false });
for (const name of ['trainer-skills', 'trainer-item', 'blocks', 'versioned-plan', 'common']) ajv.addSchema(schema(name));
const validReport = ajv.compile(schema('trainer-report'));

const skill = (id: string) => ({ id, program: 'cy' as const, group: `cy-u${id[3]}`, group_title: 'Unit', title: id, order: 1, source: '1.1' });
const builtIn = droppedItem('built', 1, 'cy-1-1', { id: 'cy-1-1-s01' });
const BASE = {
  format: 1, content_version: 'test', skills: [skill('cy-1-1'), skill('cy-1-2'), skill('cy-2-1')],
  packs: [{ id: 'cy-1-1', program: 'cy', file: 'packs/cy-1-1.js', hash: '', skills: ['cy-1-1'] }],
  pools: { 'cy-1-1': [{ id: 'cy-1-1-s01', rev: 1, d: 'm', s: 60 }] }, sheets: [], voids: [],
} as unknown as TrainerIndex;
const BUILT: TrainerPack = { format: 1, id: 'cy-1-1', items: [builtIn], sheets: [] };

const typed = droppedItem('mine', 3, 'cy-1-2', {
  answer: { kind: 'short', accept: ['firewall'], normalize: 'case', format: 'One word', keyboard: 'text',
    near: [{ value: 'router', feedback: 'A router only forwards.', trap: 'router-for-firewall' }] },
});
const PACK = droppedPack('mine', [droppedItem('mine', 1, 'cy-1-1'), droppedItem('mine', 2, 'cy-1-2'), typed]);

let serial = 0;
const hex = (bytes: number): string => (++serial).toString(16).padStart(2 * bytes, '0');

/** What outlives a run of the app: its private store, the sync folder and the time. */
function device() {
  let now = 1_800_000_000_000;
  let dev = '';
  const clock = () => now;
  const shared = new Map<string, string>();
  return {
    clock, shared, store: fakePrivateStore(clock), folder: fakeSyncFolder(() => dev, shared, clock),
    own: (id: string) => { dev = id; }, wait: (ms: number) => { now += ms; },
  };
}

/** The app as the host wires it, with a clock of its own. */
async function app(kept = device()) {
  const { clock, store, folder, shared } = kept;
  const log = await openEventLog(store, clock, hex, async () => ({ name: 'Test', platform: 'android', app: '1', tz: 'UTC' }));
  kept.own(log.dev);
  const loads: string[] = [];
  const bank = createBank(BASE, async group => {
    loads.push(group);
    if (group !== 'cy-1-1') throw new Error('no such pack');
    return BUILT;
  });
  const skills = new Set(BASE.skills.map(({ id }) => id));
  const shelf = createShelf({ check: (name, text) => readDroppedPack(name, text, skills), clock });
  shelf.subscribe(() => bank.drop(shelf.list.flatMap(found => found.pack ?? [])));
  const report = createReport({ log, index: bank.index, pack: bank.pack });
  const sync = createSync({ log, store, folder, clock, packs: shelf, report });
  const sets = (packsArrive?: () => Promise<boolean>) =>
    createSetController({ log, store, get index() { return bank.index(); }, packsArrive, fold: foldLearner, clock, random: hex });
  return {
    log, store, folder, shared, shelf, bank, sync, sets, loads,
    pass: () => { kept.wait(1000); return sync.run(); },
    /** A pass that brings the report up to date: ten minutes after the last one that did. */
    told: () => { kept.wait(10 * 60_000); return sync.run(); },
    wait: kept.wait,
    restart: () => app(kept),
    drop(name: string, value: unknown) { shared.set(`packs/${name}.json`, typeof value === 'string' ? value : JSON.stringify(value)); },
    remove(name: string) { shared.delete(`packs/${name}.json`); },
    listed: () => shelf.list.map(({ name, pack, refused, arriving }) => [name, pack ? pack.items.length : arriving ? 'arriving' : refused]),
    report: () => JSON.parse(shared.get(`reports/${log.dev}.json`)!) as ReportDocument,
  };
}
type App = Awaited<ReturnType<typeof app>>;

const asks = (...ids: [string, string][]): Step[] => ids.map(([ask, of]) => ({ ask, skill: of }));
const QUICK = { mode: 'quick' as const, minutes: 5, program: null, skills: [] };
const MINE: [string, string][] = [['x-mine-002', 'cy-1-2'], ['x-mine-003', 'cy-1-2']];
/** A set that goes on with what the picker finds once its steps are done. */
const FOCUS = { mode: 'focus' as const, minutes: 15, program: null, skills: ['cy-1-2', 'cy-1-1'] };

/** A set over two questions of the pack: the first answered wrong by its trap, the typed one by words of the learner's own. */
async function answerWrong(on: App) {
  const sets = on.sets();
  expect(await sets.start(QUICK, asks(...MINE))).toBe(true);
  await sets.check({ kind: 'choice', given: 'b', ok: false });
  await sets.next();
  await sets.check({ kind: 'short', given: 'router', ok: false });
  await sets.next();
}

describe('a pack dropped into the folder', () => {
  it('adds its questions after a pass, marked as extra, also for skills without built-in ones', async () => {
    const on = await app();
    await on.pass();
    expect([on.listed(), on.bank.index()]).toEqual([[], BASE]);
    on.drop('mine', PACK);
    on.drop('other', droppedPack('other', [droppedItem('other', 1, 'cy-2-1')]));
    await on.pass();
    expect(on.listed()).toEqual([['mine', 3], ['other', 1]]);
    const index = on.bank.index();
    expect(index.pools['cy-1-1'].map(({ id }) => id)).toEqual(['cy-1-1-s01', 'x-mine-001']);
    expect(index.pools['cy-1-2'].map(({ id }) => id)).toEqual(['x-mine-002', 'x-mine-003']);
    expect(index.packs.map(({ id, skills }) => [id, skills])).toEqual([['cy-1-1', ['cy-1-1']], ['cy-1-2', ['cy-1-2']], ['cy-2-1', ['cy-2-1']]]);
    expect((await on.bank.pack('cy-1-1')).items.map(({ id }) => id)).toEqual(['cy-1-1-s01', 'x-mine-001']);
    expect((await on.bank.pack('cy-1-2')).items.map(({ id }) => id)).toEqual(['x-mine-002', 'x-mine-003']);
    expect((await on.bank.pack('cy-2-1')).items.map(({ id }) => id)).toEqual(['x-other-001']);
    // The built-in bank is as it was.
    expect(BASE.pools['cy-1-1']).toHaveLength(1);
    expect(BASE.packs[0].skills).toEqual(['cy-1-1']);
  });

  // `tests/trainer/test_pack.py` holds this file to what the command writes, from a report to the pack.
  it('loads what `apcy trainer pack` writes', async () => {
    const on = await app();
    on.drop('sample', readFileSync(new URL('../../../tests/trainer/pack-sample/sample.json', import.meta.url), 'utf8'));
    await on.pass();
    expect(on.listed()).toEqual([['sample', 2]]);
    expect(on.bank.index().pools['cy-1-1'].map(({ id }) => id)).toEqual(['cy-1-1-s01', 'x-sample-001', 'x-sample-002']);
  });

  it('takes the shortest pack of the guide, as the guide has it', async () => {
    const guide = readFileSync(new URL('../../../docs/trainer-packs.md', import.meta.url), 'utf8');
    const on = await app();
    on.drop('tonight', /```json\n([\s\S]*?)```/.exec(guide)![1]);
    await on.pass();
    expect(on.listed()).toEqual([['tonight', 1]]);
  });

  it('is listed as arriving while it does not parse and is young, keeps its earlier version meanwhile, and is refused when old', async () => {
    const on = await app();
    const whole = JSON.stringify(PACK);
    on.drop('mine', whole.slice(0, 200));
    await on.pass();
    expect(on.listed()).toEqual([['mine', 'arriving']]);
    expect(on.bank.index()).toEqual(BASE);
    on.wait(UNFINISHED);
    await on.pass();
    expect(on.listed()).toEqual([['mine', 'unfinished']]);
    on.drop('mine', whole);
    await on.pass();
    expect(on.listed()).toEqual([['mine', 3]]);
    on.drop('mine', JSON.stringify(droppedPack()).slice(0, 100));
    await on.pass();
    expect(on.listed()).toEqual([['mine', 3]]);
    on.wait(UNFINISHED);
    await on.pass();
    expect(on.listed()).toEqual([['mine', 'unfinished']]);
    // By the file's own time, so a run of the app that has only just begun lists it too.
    const again = await on.restart();
    await again.pass();
    expect(again.listed()).toEqual([['mine', 'unfinished']]);
    on.drop('mine', droppedPack());
    await on.pass();
    expect(on.listed()).toEqual([['mine', 1]]);
  });

  it('is refused alone, with the reason, and the others and the sync go on', async () => {
    const on = await app();
    on.drop('bad', '{"format": 2}');
    on.drop('big', `{"format":1,"id":"big","items":[],"sheets":[],"pad":"${'x'.repeat(1_000_001)}"}`);
    on.drop('mine', PACK);
    await on.pass();
    expect(on.listed()).toEqual([['bad', { reason: 'It is not a question pack that this version of the app reads.' }], ['big', 'size'], ['mine', 3]]);
    expect(on.sync.state.error).toBeNull();
    on.drop('mine', { ...PACK, items: [droppedItem('mine', 1, 'cy-9-9')] });
    await on.pass();
    expect(on.bank.index()).toEqual(BASE);
  });

  it('loads twenty, by name, and says why the others are left', async () => {
    const on = await app();
    on.drop('a0', 'not a pack');
    for (let n = 1; n <= 22; n++) on.drop(`p${String(n).padStart(2, '0')}`, droppedPack(`p${String(n).padStart(2, '0')}`));
    await on.pass();
    expect(on.listed().filter(([, found]) => found === 1)).toHaveLength(20);
    expect(on.listed().filter(([, found]) => found === 'count').map(([name]) => name)).toEqual(['p21', 'p22']);
    on.remove('p01');
    await on.pass();
    expect(on.listed().filter(([, found]) => found === 'count').map(([name]) => name)).toEqual(['p22']);
  });

  it('stays while the folder cannot be reached, goes with the folder, and is looked for again when a read fails', async () => {
    const on = await app();
    on.drop('mine', PACK);
    on.folder.fail('read', 'io');
    await on.pass();
    expect(on.listed()).toEqual([['mine', 'unreadable']]);
    on.folder.fail('read', null);
    await on.pass();
    expect(on.listed()).toEqual([['mine', 3]]);
    on.folder.setState('missing');
    await on.pass();
    expect(on.listed()).toEqual([['mine', 3]]);
    on.folder.setState('off');
    await on.pass();
    expect([on.listed(), on.bank.index()]).toEqual([[], BASE]);
  });
});

describe('removing or replacing a pack', () => {
  it('leaves the question on screen to be answered, at its level, and goes on with what there is', async () => {
    const on = await app();
    on.drop('mine', PACK);
    await on.pass();
    const sets = on.sets();
    await sets.start(FOCUS, asks(...MINE));
    on.remove('mine');
    await on.pass();
    await sets.check({ kind: 'choice', given: 'a', ok: true });
    expect(sets.view()).toMatchObject({ phase: 'checked', saved: 'saved', ok: true });
    // The step for the question that is gone is passed over, and the picker finds the built-in one.
    await sets.next();
    expect(sets.view()).toMatchObject({ phase: 'question', pick: { item: 'cy-1-1-s01' } });
    expect(foldLearner(on.log.lines(), on.bank.index()).skills.get('cy-1-2')).toMatchObject({ n: 1 });
  });

  it('keeps what was answered counting for its skill, and named in the report', async () => {
    const on = await app();
    on.drop('mine', PACK);
    await on.pass();
    await answerWrong(on);
    await on.told();
    const before = foldLearner(on.log.lines(), on.bank.index()).skills.get('cy-1-2');
    expect(before).toMatchObject({ n: 2, misses: 2 });
    expect(on.report().missed.map(({ item, trap }) => [item, trap])).toEqual([['x-mine-003', 'router-for-firewall'], ['x-mine-002', 'second-for-first']]);

    on.remove('mine');
    await on.pass();
    expect(foldLearner(on.log.lines(), on.bank.index()).skills.get('cy-1-2')).toEqual(before);
    // The misses are still named, each with the trap the last report gave it.
    await on.log.append({ type: 'prefs', minutes: 10 });
    await on.told();
    expect(on.report().missed.map(({ item, trap }) => [item, trap])).toEqual([['x-mine-003', 'router-for-firewall'], ['x-mine-002', 'second-for-first']]);
  });

  it('loads a pack only for a miss the last report did not list, also after a restart', async () => {
    const first = await app();
    await first.sets().start(FOCUS, asks(['cy-1-1-s01', 'cy-1-1']));
    const sets = first.sets();
    await sets.resume();
    await sets.check({ kind: 'choice', given: 'b', ok: false });
    await first.pass();
    expect([first.loads, first.report().missed.map(({ trap }) => trap)]).toEqual([['cy-1-1'], ['second-for-first']]);
    const on = await first.restart();
    await on.log.append({ type: 'prefs', minutes: 10 });
    await on.pass();
    expect([on.loads, on.report().goals.minutes]).toEqual([[], 10]);
    expect(on.report().missed.map(({ trap }) => trap)).toEqual(['second-for-first']);
  });

  it('names no trap for an answer to an earlier revision', async () => {
    const on = await app();
    on.drop('mine', PACK);
    await on.pass();
    await answerWrong(on);
    on.drop('mine', { ...PACK, items: PACK.items.map((item: TrainerItem) => ({ ...item, rev: 2 })) });
    await on.told();
    expect(on.report().missed.map(({ trap }) => trap)).toEqual([null, null]);
  });
});

describe('continuing a set whose question is from a pack, in a new run of the app', () => {
  const ON_PACK_SKILL = { mode: 'quick' as const, minutes: 15, program: null, skills: ['cy-1-2'] };
  /** A set on a skill only the pack covers, left with 'fire' typed into its second question. */
  async function leftTyping() {
    const on = await app();
    on.drop('mine', PACK);
    await on.pass();
    const sets = on.sets();
    expect(await sets.start(ON_PACK_SKILL)).toBe(true);
    const first = sets.view();
    if (first.phase !== 'question') throw new Error(first.phase);
    await sets.dontKnow(first.pick.item === 'x-mine-002' ? 'choice' : 'short');
    await sets.next();
    await sets.type('fire');
    const view = sets.view();
    if (view.phase !== 'question') throw new Error(view.phase);
    return { on: await on.restart(), pick: view.pick };
  }
  const ends = (on: App) => on.log.lines().filter(line => line.type === 'set_end');

  it('waits for the pack, and no longer than it takes to arrive', async () => {
    const { on, pick } = await leftTyping();
    // The first look into the folder is what ends the wait, whatever the rest of the pass goes on to do.
    on.folder.replace = () => new Promise<never>(() => {});
    const sets = on.sets(() => on.shelf.looked);
    const resumed = sets.resume();
    void on.pass();
    expect(await resumed).toBe(true);
    expect(sets.view()).toMatchObject({ phase: 'question', pick, text: 'fire' });
    expect(sets.lacksPack()).toBe(false);
  });

  it('leaves the set and what was typed as they are while the pack does not come, for the next Continue', async () => {
    const { on, pick } = await leftTyping();
    const sets = on.sets(async () => false);
    expect(await sets.resume()).toBe(false);
    expect([sets.lacksPack(), sets.view().phase, ends(on)]).toEqual([true, 'idle', []]);
    expect(await sets.resumable()).not.toBeNull();
    expect(await sets.resume()).toBe(false);
    await on.pass();
    expect(sets.lacksPack()).toBe(false);
    expect(await sets.resume()).toBe(true);
    expect(sets.view()).toMatchObject({ phase: 'question', pick, text: 'fire' });
  });

  it('is given up for a new set, also when the pack has been taken away for good', async () => {
    const { on } = await leftTyping();
    on.remove('mine');
    await on.pass();
    const sets = on.sets(() => on.shelf.looked);
    expect(await sets.resume()).toBe(false);
    expect([sets.lacksPack(), ends(on)]).toEqual([true, []]);
    expect(await sets.start(QUICK)).toBe(true);
    expect(sets.lacksPack()).toBe(false);
    expect(ends(on)).toHaveLength(1);
  });

  /** A set whose only answer is to a question of the pack, closed on the feedback; the pack then taken away. */
  async function leftOnFeedback(skills: string[]) {
    const on = await app();
    on.drop('mine', PACK);
    await on.pass();
    const sets = on.sets();
    await sets.start({ ...FOCUS, skills }, asks(['x-mine-002', 'cy-1-2']));
    await sets.check({ kind: 'choice', given: 'a', ok: true });
    on.remove('mine');
    return on.restart();
  }

  it('goes on past a question that was answered, once the folder has been looked into and its pack is gone', async () => {
    const on = await leftOnFeedback(FOCUS.skills);
    await on.pass();
    const sets = on.sets(() => on.shelf.looked);
    expect(await sets.resume()).toBe(true);
    expect(sets.view()).toMatchObject({ phase: 'question', pick: { item: 'cy-1-1-s01' } });
    expect(sets.lacksPack()).toBe(false);
  });

  it('holds an answered one too while the folder has not been looked into, so a set only packs cover does not end', async () => {
    const on = await leftOnFeedback(['cy-1-2']);
    const sets = on.sets(async () => false);
    expect(await sets.resume()).toBe(false);
    expect([sets.lacksPack(), ends(on)]).toEqual([true, []]);
  });

  it('stops waiting for the pack when the set is closed for being left too long', async () => {
    const { on } = await leftTyping();
    const sets = on.sets(async () => false);
    expect(await sets.resume()).toBe(false);
    on.wait(13 * 60 * 60_000);
    expect(await sets.resumable()).toBeNull();
    expect([sets.lacksPack(), ends(on).length]).toEqual([false, 1]);
  });

  it('does not wait at all for a built-in question', async () => {
    const on = await app();
    await on.sets().start(FOCUS, asks(['cy-1-1-s01', 'cy-1-1']));
    const sets = (await on.restart()).sets(() => new Promise<boolean>(() => {}));
    expect(await sets.resume()).toBe(true);
    expect(sets.view()).toMatchObject({ phase: 'question', pick: { item: 'cy-1-1-s01' } });
  });
});

describe('the report', () => {
  it('is what the schema says, holds nothing that was typed, and is this device\'s own file', async () => {
    const on = await app();
    on.shared.set('reports/00000000000000ff.json', 'another device\'s');
    on.drop('mine', PACK);
    await on.pass();
    await on.log.append({ type: 'prefs', minutes: 10, programs: { cy: { exam: '2027-05-10' } }, stars: { 'cy-1-2': true } });
    const sets = on.sets();
    await sets.start(QUICK, asks(['x-mine-003', 'cy-1-2']));
    await sets.check({ kind: 'short', given: 'my secret words', ok: false });
    await on.told();
    const report = on.report();
    expect(validReport(report), JSON.stringify(validReport.errors)).toBe(true);
    expect(report.goals).toMatchObject({ minutes: 10, stars: ['cy-1-2'], programs: { cy: { on: true, exam: '2027-05-10' } } });
    expect(report.skills).toEqual([expect.objectContaining({ skill: 'cy-1-2', n: 1, misses: 1, band: 'new' })]);
    expect(report.missed).toEqual([expect.objectContaining({ item: 'x-mine-003', trap: null })]);
    expect(on.shared.get(`reports/${on.log.dev}.json`)).not.toContain('secret');
    expect(on.shared.get('reports/00000000000000ff.json')).toBe('another device\'s');
    expect(validReport({ ...report, missed: [{ ...report.missed[0], given: 'x' }] })).toBe(false);
  });

  it('is written only when what it says changes, also after a restart and a daily reading of everything', async () => {
    const on = await app();
    let writes = 0;
    const replace = on.folder.replace;
    on.folder.replace = (path, text, size) => {
      if (path.startsWith('reports/')) writes++;
      return replace(path, text, size);
    };
    on.drop('mine', PACK);
    await on.pass();
    await on.pass();
    expect(writes).toBe(1);
    on.wait(25 * 60 * 60_000);
    await on.pass();
    await createSync({ log: on.log, store: on.store, folder: on.folder, clock: () => 1_900_000_000_000, report: createReport({ log: on.log, index: on.bank.index, pack: on.bank.pack }) }).run();
    expect(writes).toBe(1);
    await answerWrong(on);
    await on.told();
    await on.pass();
    expect(writes).toBe(2);
    on.shared.delete(`reports/${on.log.dev}.json`);
    await on.told();
    expect(writes).toBe(3);
  });

  it('waits for ten minutes of use, for the app to be left, or to be asked for everything', async () => {
    const on = await app();
    const text = () => on.shared.get(`reports/${on.log.dev}.json`);
    const written = async (how: () => Promise<void>) => {
      const before = text();
      await how();
      return text() !== before;
    };
    on.drop('mine', PACK);
    await on.pass();
    expect(text()).toBeDefined();
    await answerWrong(on);
    expect(await written(on.pass)).toBe(false);
    // Only the report waits: the answers are in the folder.
    const [[own, month]] = [...on.store.files].filter(([path]) => path.startsWith('trainer/own/'));
    expect(month).toContain('"type":"answer"');
    expect(on.shared.get(`v1/${on.log.dev}/${own.split('/').pop()}`)).toBe(month);
    on.wait(9 * 60_000);
    expect(await written(on.pass)).toBe(false);
    on.wait(60_000);
    expect(await written(on.pass)).toBe(true);

    // Left with a change the report does not hold, although the folder has every answer.
    on.sync.visible(true);
    await on.sync.run();
    await on.log.append({ type: 'prefs', minutes: 10 });
    expect(await written(on.pass)).toBe(false);
    expect(await written(async () => { on.sync.visible(false); await on.sync.run(); })).toBe(true);
    expect(on.report().goals.minutes).toBe(10);
    // Left again with nothing new: no pass at all.
    on.sync.visible(true);
    await on.sync.run();
    let lists = 0;
    const list = on.folder.list;
    on.folder.list = () => { lists++; return list(); };
    on.sync.visible(false);
    await new Promise(resolve => setTimeout(resolve, 0));
    expect(lists).toBe(0);
    on.sync.stop();

    await on.log.append({ type: 'prefs', minutes: 15 });
    expect(await written(on.pass)).toBe(false);
    expect(await written(() => on.sync.writeEverything())).toBe(true);

    // The clock is set back to before the last report: the ten minutes start again.
    await on.log.append({ type: 'prefs', minutes: 25 });
    on.wait(10 * 60_000);
    expect(await written(on.pass)).toBe(true);
    await on.log.append({ type: 'prefs', minutes: 15 });
    on.wait(-5 * 60_000);
    expect(await written(on.pass)).toBe(true);

    // The app ends with the report behind, without being left: the next start writes it.
    await on.log.append({ type: 'prefs', minutes: 20 });
    expect(await written(on.pass)).toBe(false);
    const next = await on.restart();
    await next.pass();
    expect(next.report().goals.minutes).toBe(20);
  });

  it('takes the learner a screen has folded, and does not read the log from its beginning for it', async () => {
    const first = await app();
    first.drop('mine', PACK);
    await first.pass();
    await answerWrong(first);
    // After a start the whole log is folded once. From there on a fold reads only what has come since.
    const on = await first.restart();
    await on.pass();
    const old = on.log.lines().filter(({ type }) => type === 'set_start' || type === 'answer').map(({ raw }) => raw);
    expect(old).toHaveLength(3);
    await on.log.append({ type: 'prefs', minutes: 10 });
    // As Start does when the log changes.
    foldLearner(on.log.lines(), on.bank.index());
    const parse = vi.spyOn(JSON, 'parse');
    await on.told();
    const read = parse.mock.calls.map(([text]) => text);
    parse.mockRestore();
    expect(on.report().goals.minutes).toBe(10);
    // The two answers are read for the list of the missed ones, the start of the set for nothing.
    expect(read.filter(text => old.includes(text))).toEqual(old.filter(text => text.includes('"answer"')).reverse());
  });

  it('that cannot be written is an error of the pass, which the next one makes good', async () => {
    const on = await app();
    const replace = on.folder.replace;
    on.folder.replace = async () => { throw nativeFailure('no-space'); };
    await on.pass();
    expect(on.sync.state.error).toBe('no-space');
    on.folder.replace = replace;
    await on.pass();
    expect(on.sync.state.error).toBeNull();
    expect(on.report().format).toBe(1);

    // Later too, with no ten minutes gone by since the last report.
    await on.log.append({ type: 'prefs', minutes: 10 });
    on.folder.replace = async path => { throw nativeFailure(path.startsWith('reports/') ? 'no-space' : 'io'); };
    await on.sync.writeEverything();
    expect(on.sync.state.error).toBe('no-space');
    on.folder.replace = replace;
    await on.pass();
    expect(on.sync.state.error).toBeNull();
    expect(on.report().goals.minutes).toBe(10);
  });
});
