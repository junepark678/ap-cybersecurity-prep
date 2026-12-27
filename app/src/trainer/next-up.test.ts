// Next up over the in-memory log and store, and the controller of `set.ts` as it is (#674). A kill is a new one over the same.
import { describe, expect, it } from 'vitest';
import { validateTrainerEventShape } from '../content/generated/validators';
import { fakeEventLog, fakePrivateStore } from './fakes';
import { foldLearner } from './model';
import { createNextUp, type NextUp, type SetChoice } from './next-up';
import { createSetController, type SetController, type SetView } from './set';
import { syntheticIndex } from './simulate/content';
import { findItem } from './picker';
import type { Pick, TrainerEvent } from './types';

const HOUR = 3_600_000, MINUTE = 60_000;
const right = { kind: 'choice', given: 'a', ok: true } as const, wrong = { kind: 'choice', given: 'b', ok: false } as const;
const all: SetChoice = { mode: 'quick', minutes: 5, program: null, skills: [] };
const reading: SetChoice = { ...all, program: 'sat-rw' };

function device(index = syntheticIndex()) {
  let now = Date.UTC(2027, 1, 1), ids = 0, note: string | null = null, read: string | null = null;
  const clock = () => now, log = fakeEventLog(clock), store = fakePrivateStore(clock);
  const deps = { log, store, index, fold: foldLearner, clock, random: (bytes: number) => ((++ids * 0x9e3779b1) >>> 0).toString(16).padStart(bytes * 2, '0') };
  const start = (pieces = false) => createNextUp(deps, { read: () => note, write: text => { note = text; } }, pieces ? { read: () => read, write: text => { read = text; } } : undefined);
  const records = () => log.lines().map(line => JSON.parse(line.raw) as TrainerEvent);
  const of = <T extends TrainerEvent['type']>(type: T) => records().filter((r): r is Extract<TrainerEvent, { type: T }> => r.type === type);
  const open = async (choice = all, pieces = false) => { const made = start(pieces); await made.nextUp.open(choice); await made.nextUp.sets.setHidden(false); return made; };
  return { log, store, index, deps, start, open, records, of, wait: (ms: number) => { now += ms; }, note: () => note, keepRead: (text: string) => { read = text; } };
}
function at<P extends SetView['phase']>(sets: SetController, phase: P): Extract<SetView, { phase: P }> {
  expect(sets.view()).toMatchObject({ phase });
  return sets.view() as Extract<SetView, { phase: P }>;
}
/** Answers what is on screen, and goes on. Returns the question that was announced for the next one. */
async function go({ sets, coming }: NextUp, what: typeof right | typeof wrong = right) {
  await sets.check(what);
  expect(at(sets, 'checked').saved).toBe('saved');
  const next = coming();
  await sets.next();
  return next;
}

describe('opening', () => {
  it('has a question on screen, and writes nothing however often the app is opened and closed', async () => {
    const { open, records, note } = device();
    const { pick, plan } = at((await open()).nextUp.sets, 'question');
    for (let k = 0; k < 10; k++) {
      const { nextUp: { sets } } = await open();
      expect(at(sets, 'question')).toMatchObject({ pick, plan });
      await sets.setHidden(true);
    }
    expect(records().filter(({ type }) => type !== 'device')).toEqual([]);
    expect(note()).not.toBeNull();
  });

  it('begins the set with the first thing that is done, and counts the time from when the question was there', async () => {
    const { open, of, wait, records, note } = device();
    const { nextUp: { sets } } = await open();
    const { pick, plan } = at(sets, 'question');
    wait(40_000);
    await sets.type('b');
    expect(at(sets, 'question')).toMatchObject({ text: 'b', plan });
    expect(sets.view()).toMatchObject({ pick });
    expect(of('set_start')).toMatchObject([plan]);
    expect(note()).toBeNull();
    wait(5_000);
    await sets.check(wrong);
    expect(of('answer')).toMatchObject([{ set: plan.set, n: 1, ...pick, ms: 45_000 }]);
    for (const record of records()) expect(validateTrainerEventShape(record), record.type).toBe(true);
  });

  it('counts no time while the app is away', async () => {
    const { open, of, wait } = device();
    const { nextUp: { sets } } = await open();
    wait(10_000);
    await sets.setHidden(true);
    wait(3 * HOUR);
    await sets.setHidden(false);
    wait(2_000);
    await sets.dontKnow('choice');
    expect(of('answer')).toMatchObject([{ ms: 12_000, given: null }]);
  });

  it('keeps the question while records of another device arrive', async () => {
    const { open, log, wait } = device(), other = device();
    const { nextUp } = await open(), before = nextUp.sets.view();
    const there = await other.open();
    for (let n = 0; n < 6; n++) await go(there.nextUp, wrong);
    await log.importLines(other.log.stored().map(line => ({ ...line, dev: '00000000000000e2', raw: line.raw.split('00000000000000d1').join('00000000000000e2') })));
    wait(HOUR);
    expect(nextUp.sets.view()).toEqual(before);
    await nextUp.open(all);
    expect(nextUp.sets.view()).toEqual(before);
    await nextUp.sets.check(right);
    expect(at(nextUp.sets, 'checked').pick).toEqual(at({ view: () => before } as SetController, 'question').pick);
  });
});

describe('going on', () => {
  it('brings what was announced, twenty times over, through ordinary sets that end by their time', async () => {
    const { open, of, wait, records, deps, index } = device();
    const { nextUp } = await open();
    for (let n = 0; n < 20; n++) {
      wait(40_000);
      const announced = await go(nextUp, n % 3 ? right : wrong);
      expect(at(nextUp.sets, 'question').pick).toEqual(announced);
    }
    const starts = of('set_start'), ends = of('set_end');
    expect(starts.length).toBeGreaterThan(1);
    expect(ends).toHaveLength(starts.length - (at(nextUp.sets, 'question').n > 1 ? 1 : 0));
    expect(new Set(ends.map(({ reason }) => reason))).toEqual(new Set(['time']));
    expect(of('answer')).toHaveLength(20);
    for (const { ms } of ends) expect(ms).toBeGreaterThanOrEqual(5 * MINUTE);
    for (const record of records()) expect(validateTrainerEventShape(record), record.type).toBe(true);
    // To the controller by itself it is one open set, or none, like any other.
    const plain = createSetController(deps);
    if (await plain.resume()) expect(at(plain, 'question').plan.set).toBe(starts[starts.length - 1].set);
    expect(foldLearner(deps.log.lines(), index).recent).toHaveLength(20);
  });

  it('writes no set for a question that nobody answers', async () => {
    const { open, of, wait } = device();
    const { nextUp } = await open();
    wait(4 * MINUTE);
    await go(nextUp);
    wait(4 * MINUTE);
    await go(nextUp);
    expect(at(nextUp.sets, 'question').n).toBe(1);
    expect(of('set_start')).toHaveLength(1);
    expect(of('set_end')).toMatchObject([{ reason: 'time' }]);
  });

  it('does not begin a set with the skill that the last one ended on', async () => {
    const { open, wait } = device();
    const { nextUp } = await open(reading);
    let skill = '';
    for (let n = 0; n < 30; n++) {
      const { pick } = at(nextUp.sets, 'question');
      expect(pick.skill).not.toBe(skill);
      ({ skill } = pick);
      wait(80_000);
      await go(nextUp, n % 2 ? right : wrong);
    }
  });

  it('changes nothing on a second press', async () => {
    const { open, of } = device();
    const { nextUp: { sets } } = await open();
    await Promise.all([sets.check(right), sets.check(right)]);
    await Promise.all([sets.next(), sets.next()]);
    expect(at(sets, 'question').n).toBe(2);
    expect(of('answer')).toHaveLength(1);
  });

  it('has nothing on screen when nothing is left to ask', async () => {
    const { open } = device(syntheticIndex(() => null));
    const { nextUp } = await open();
    expect(nextUp.sets.view().phase).toBe('idle');
  });
});

describe('an interruption', () => {
  it('comes back to what was typed', async () => {
    const { open, wait, of } = device();
    const first = (await open()).nextUp.sets;
    await first.type('c');
    const { pick, plan } = at(first, 'question');
    wait(HOUR);
    const { nextUp } = await open();
    expect(at(nextUp.sets, 'question')).toMatchObject({ pick, plan, text: 'c' });
    await go(nextUp);
    expect(of('set_start')).toHaveLength(1);
  });

  it('comes back to the feedback, and goes on from there as it would have', async () => {
    const { open, of } = device();
    const { nextUp } = await open();
    await go(nextUp);
    await nextUp.sets.check(wrong);
    const seen = at(nextUp.sets, 'checked');
    for (let k = 0; k < 2; k++) {
      const again = (await open()).nextUp;
      expect(at(again.sets, 'checked')).toMatchObject({ plan: seen.plan, pick: seen.pick, n: 2, given: 'b', ok: false, saved: 'saved' });
      expect(again.coming()).toEqual(nextUp.coming());
    }
    const last = (await open()).nextUp, next = last.coming();
    await last.sets.next();
    expect(at(last.sets, 'question')).toMatchObject({ pick: next, n: 3 });
    expect(of('answer')).toHaveLength(2);
    expect(of('set_start')).toHaveLength(1);
  });

  it('goes on in a new set from the feedback that the time ran out on', async () => {
    const { open, of, wait } = device();
    const { nextUp } = await open();
    wait(4 * MINUTE);
    await go(nextUp);
    wait(4 * MINUTE);
    await nextUp.sets.check(right);
    const again = (await open()).nextUp, next = again.coming()!;
    await again.sets.next();
    expect(at(again.sets, 'question')).toMatchObject({ n: 1, pick: { item: next.item } });
    expect(of('set_end')).toMatchObject([{ reason: 'time' }]);
  });

  it('keeps the question and the entry overnight, though its set is over', async () => {
    const { open, wait, of } = device();
    const { nextUp: { sets } } = await open();
    await sets.type('c');
    const { pick: { item }, plan } = at(sets, 'question');
    wait(13 * HOUR);
    const cold = (await open()).nextUp.sets;
    expect(at(cold, 'question')).toMatchObject({ text: 'c', pick: { item } });
    expect(at(cold, 'question').plan.set).not.toBe(plan.set);
    expect(of('set_end')).toMatchObject([{ set: plan.set, reason: 'left' }]);
    await cold.check(right);
    expect(of('answer')).toMatchObject([{ item, n: 1 }]);
  });

  it('keeps them too in an app that stayed open', async () => {
    const { open, wait } = device();
    const { nextUp: { sets } } = await open();
    await sets.type('c');
    const { pick: { item } } = at(sets, 'question');
    await sets.setHidden(true);
    wait(13 * HOUR);
    const phases: string[] = [];
    sets.subscribe(() => phases.push(sets.view().phase));
    await sets.setHidden(false);
    expect(at(sets, 'question')).toMatchObject({ text: 'c', pick: { item } });
    expect(phases).not.toContain('ended');
  });

  it.each(['the question is flagged', 'another program is chosen'])('gives no entry to another question that takes its place after hours away: %s', async why => {
    const { open, wait, log, of } = device();
    const { nextUp } = await open(), { sets } = nextUp;
    await sets.type('c');
    const { pick: { item, rev, skill } } = at(sets, 'question');
    if (why === 'the question is flagged') await log.append({ type: 'flag', item, rev, reason: 'hide', on: true });
    else await nextUp.open({ ...all, program: skill.startsWith('sat-rw') ? 'cy' : 'sat-rw' });
    expect(at(sets, 'question')).toMatchObject({ text: 'c', pick: { item } });
    await sets.setHidden(true);
    wait(13 * HOUR);
    await sets.setHidden(false);
    expect(at(sets, 'question').pick.item).not.toBe(item);
    expect(at(sets, 'question').text).toBe('');
    expect(of('answer')).toEqual([]);
  });

  it('drops an answer that was pressed on the old question while another one took its place', async () => {
    const { open, wait, log, of } = device();
    const { nextUp } = await open(), { sets } = nextUp;
    await sets.type('a');
    const { pick: { item, rev } } = at(sets, 'question');
    await log.append({ type: 'flag', item, rev, reason: 'unclear', on: true });
    await sets.setHidden(true);
    wait(13 * HOUR);
    const back = sets.setHidden(false);
    expect(at(sets, 'question').pick.item, 'still on screen while its set ends').toBe(item);
    await Promise.all([back, sets.check(right)]);
    const next = at(sets, 'question');
    expect(next.pick.item).not.toBe(item);
    expect(next.text).toBe('');
    expect(of('answer')).toEqual([]);
    await sets.check(wrong);
    expect(of('answer')).toMatchObject([{ item: next.pick.item, given: 'b' }]);
  });

  it.each([['the same version', 0, 'c'], ['a newer version', 1, '']])('comes back after a restart with what was entered for it: %s of the question', async (_, newer, text) => {
    const { open, index, wait } = device();
    const { nextUp } = await open(), { sets } = nextUp;
    await sets.type('c');
    const { pick: { item, rev, skill } } = at(sets, 'question');
    await sets.setHidden(true);
    index.pools[skill].find(({ id }) => id === item)!.rev += newer;
    wait(HOUR);
    expect(at((await open()).nextUp.sets, 'question')).toMatchObject({ text, pick: { item, rev: rev + newer } });
  });

  it('holds an answer that cannot be saved until a retry does', async () => {
    const { open, log, of } = device();
    const { nextUp } = await open(), { sets } = nextUp;
    log.fail('no-space');
    await sets.type('a');
    expect(at(sets, 'question').text).toBe('a');
    await sets.check(right);
    expect(at(sets, 'checked')).toMatchObject({ saved: 'failed', given: 'a' });
    expect(nextUp.coming()).toBeNull();
    await sets.next();
    await sets.retry();
    expect(at(sets, 'checked').saved).toBe('failed');
    expect(await nextUp.close()).toBe('failed');
    log.fail(null);
    await sets.retry();
    expect(at(sets, 'checked')).toMatchObject({ saved: 'saved', given: 'a' });
    expect(of('answer')).toHaveLength(1);
    expect(nextUp.coming()).not.toBeNull();
  });
});

describe('the choice', () => {
  it('asks twenty questions of the chosen program alone', async () => {
    const { open, wait, of } = device();
    const { nextUp } = await open(reading);
    for (let n = 0; n < 20; n++) { wait(30_000); await go(nextUp, n % 2 ? right : wrong); }
    expect(of('answer').every(({ skill }) => skill.startsWith('sat-rw-'))).toBe(true);
    expect(of('set_start').every(({ program }) => program === 'sat-rw')).toBe(true);
  });

  it('changes an untouched question at once, and brings it back', async () => {
    const { open, of } = device();
    const { nextUp } = await open();
    await go(nextUp);
    const was = at(nextUp.sets, 'question');
    await nextUp.open(reading);
    expect(at(nextUp.sets, 'question').pick.skill).toMatch(/^sat-rw-/);
    await nextUp.open(all);
    expect(at(nextUp.sets, 'question')).toMatchObject({ plan: was.plan, pick: was.pick, n: 2 });
    await nextUp.open(reading);
    await nextUp.sets.check(right);
    expect(of('set_end')).toMatchObject([{ set: was.plan.set, reason: 'left' }]);
    expect(of('set_start')).toHaveLength(2);
  });

  it('keeps the time that a question was looked at when another choice asks the same question', async () => {
    const { open, of, wait, index } = device();
    const { nextUp } = await open(), { sets } = nextUp;
    const { pick } = at(sets, 'question'), { program } = index.skills.find(({ id }) => id === pick.skill)!;
    wait(26_384);
    // Away on another page, where its program is chosen: none of that time is the question's.
    await sets.setHidden(true);
    wait(937);
    await nextUp.open({ ...all, program });
    await sets.setHidden(false);
    expect(at(sets, 'question')).toMatchObject({ pick, plan: { program }, n: 1 });
    wait(27_140);
    await sets.type('c');
    wait(1_301);
    await sets.check(wrong);
    expect(of('answer')).toMatchObject([{ item: pick.item, ms: 26_384 + 27_140 + 1_301 }]);
    expect(of('set_start')).toMatchObject([{ program }]);
  });

  it('counts the time of another question from when it took the place of the one before', async () => {
    const { open, of, wait, index } = device();
    const { nextUp } = await open(), { sets } = nextUp;
    const { pick } = at(sets, 'question'), other = index.skills.find(({ id }) => id === pick.skill)!.program === 'sat-rw' ? 'cy' : 'sat-rw';
    wait(26_384);
    await nextUp.open({ ...all, program: other });
    expect(at(sets, 'question').pick.item).not.toBe(pick.item);
    wait(5_000);
    await sets.check(wrong);
    expect(of('answer')).toMatchObject([{ ms: 5_000 }]);
  });

  it.each([false, true])('gives a question that gave way to another choice its time again when it comes back (the app killed in between: %s)', async killed => {
    const { open, start, of, wait, index } = device();
    let { nextUp } = await open();
    const { pick, plan } = at(nextUp.sets, 'question'), other: SetChoice = { ...all, program: index.skills.find(({ id }) => id === pick.skill)!.program === 'sat-rw' ? 'cy' : 'sat-rw' };
    wait(10_000);
    await nextUp.open(other);
    const second = at(nextUp.sets, 'question');
    expect(second.pick.item).not.toBe(pick.item);
    wait(4_000);
    if (killed) {
      // It comes back to the question that was on screen, for the set that is still to begin.
      await nextUp.sets.setHidden(true);
      wait(HOUR);
      ({ nextUp } = start());
      await nextUp.open(other);
      await nextUp.sets.setHidden(false);
      expect(at(nextUp.sets, 'question')).toMatchObject({ pick: second.pick, plan: { set: plan.set } });
      wait(1_000);
    }
    await nextUp.open(all);
    expect(at(nextUp.sets, 'question')).toMatchObject({ pick, plan: { set: plan.set } });
    wait(3_000);
    await nextUp.open(other);
    wait(2_000);
    await nextUp.sets.check(wrong);
    await nextUp.sets.next();
    // The other one is answered with its own time, and with the set begun the first has no time of before.
    expect(of('answer')).toMatchObject([{ item: second.pick.item, ms: killed ? 7_000 : 6_000 }]);
    await nextUp.open(all);
    const { sets } = nextUp;
    if (sets.view().phase === 'question' && at(sets, 'question').pick.item === pick.item) {
      wait(1_500);
      await sets.check(wrong);
      expect(of('answer')[1]).toMatchObject({ item: pick.item, ms: 1_500 });
    }
  });

  it('comes back after a restart to the question that another choice had put in the place of the running set\'s', async () => {
    const { open, start, of, wait, index } = device();
    let { nextUp } = await open();
    await nextUp.sets.check(wrong);
    await nextUp.sets.next();
    const { pick: running, plan } = at(nextUp.sets, 'question');
    const other: SetChoice = { ...all, program: index.skills.find(({ id }) => id === running.skill)!.program === 'sat-rw' ? 'cy' : 'sat-rw' };
    await nextUp.open(other);
    const { pick } = at(nextUp.sets, 'question');
    expect(pick.item).not.toBe(running.item);
    wait(9_000);
    await nextUp.sets.setHidden(true);
    wait(HOUR);
    ({ nextUp } = start());
    await nextUp.open(other);
    await nextUp.sets.setHidden(false);
    // The one that was on screen, with the time it was looked at, and not another of that choice.
    expect(at(nextUp.sets, 'question')).toMatchObject({ pick, n: 1 });
    wait(2_000);
    await nextUp.sets.check(wrong);
    expect(of('answer')[1]).toMatchObject({ item: pick.item, ms: 11_000 });
    expect(of('set_end')).toMatchObject([{ set: plan.set }]);
  });

  it.each([false, true])('adds up the time of a question over the times it came back before its answer (the app killed in between: %s)', async killed => {
    const { open, start, of, wait, index } = device();
    let { nextUp } = await open();
    const { pick } = at(nextUp.sets, 'question'), other: SetChoice = { ...all, program: index.skills.find(({ id }) => id === pick.skill)!.program === 'sat-rw' ? 'cy' : 'sat-rw' };
    wait(10_000);
    await nextUp.open(other);
    wait(4_000);
    if (killed) {
      await nextUp.sets.setHidden(true);
      wait(HOUR);
      ({ nextUp } = start());
      await nextUp.open(other);
      await nextUp.sets.setHidden(false);
    }
    await nextUp.open(all);
    wait(3_000);
    await nextUp.open(other);
    wait(1_000);
    await nextUp.open(all);
    expect(at(nextUp.sets, 'question').pick).toEqual(pick);
    wait(2_000);
    await nextUp.sets.check(wrong);
    expect(of('answer')).toMatchObject([{ item: pick.item, ms: 15_000 }]);
  });

  it('changes the question of a set that has not begun, unless something was entered that cannot be saved yet', async () => {
    const { open, log, records } = device();
    const { nextUp } = await open({ ...all, program: 'cy' }), { sets } = nextUp;
    await nextUp.open(reading);
    const { pick } = at(sets, 'question');
    expect(pick.skill).toMatch(/^sat-rw-/);
    expect(records().filter(({ type }) => type !== 'device')).toEqual([]);
    log.fail('no-space');
    await sets.type('a');
    await nextUp.open({ ...all, program: 'cy' });
    expect(at(sets, 'question')).toMatchObject({ pick, text: 'a' });
    expect(await nextUp.close(), 'the switch waits for it').toBe('failed');
    expect(at(sets, 'question')).toMatchObject({ pick, text: 'a' });
  });

  it('asks from other packs in place of a question that does not load, one after the other', async () => {
    const { open, records, index } = device();
    const { nextUp } = await open(), { sets } = nextUp;
    // Here each skill counts as a pack of its own.
    expect(index.packs).toEqual([]);
    const packOf = ({ skill }: { skill: string }) => skill;
    const packs = [packOf(at(sets, 'question').pick)];
    for (let k = 0; k < 4; k++) {
      await nextUp.pass();
      packs.push(packOf(at(sets, 'question').pick));
    }
    expect(new Set(packs).size).toBe(5);
    expect(records().filter(({ type }) => type !== 'device')).toEqual([]);
  });

  it('leaves a question that something was entered for, and holds from the next one', async () => {
    const { open } = device();
    const { nextUp } = await open({ ...all, program: 'cy' });
    await nextUp.sets.type('a');
    const { pick } = at(nextUp.sets, 'question');
    await nextUp.open(reading);
    expect(at(nextUp.sets, 'question')).toMatchObject({ pick, text: 'a' });
    const next = await go(nextUp);
    expect(next!.skill).toMatch(/^sat-rw-/);
    expect(at(nextUp.sets, 'question').pick).toEqual(next);
  });

  it('may be a few skills', async () => {
    const { open, of } = device(), skills = ['sat-rw-c-01', 'sat-rw-c-02'];
    const { nextUp } = await open({ ...all, skills });
    for (let n = 0; n < 8; n++) await go(nextUp);
    expect(new Set(of('answer').map(({ skill }) => skill))).toEqual(new Set(skills));
    await nextUp.sets.type('a');
    const { pick } = at(nextUp.sets, 'question');
    const cold = (await open(all)).nextUp;
    expect(at(cold.sets, 'question')).toMatchObject({ pick, text: 'a' });
    expect((await go(cold))!.skill).toBeDefined();
    expect(at(cold.sets, 'question').plan.skills).toEqual([]);
  });
});

describe('a choice that goes back to the set under the question, after a night', () => {
  it('has a question on screen and saves its answer, and never shows the end of that set', async () => {
    const { start, of, wait } = device();
    const { engine, nextUp } = start(), { sets } = nextUp;
    // Begun with Start, and left at its second question.
    expect(await engine.start(all)).toBe(true);
    await engine.check(right);
    await engine.next();
    const { plan: old } = at(engine, 'question');
    await engine.setHidden(true);
    await nextUp.open(reading);
    await sets.setHidden(false);
    expect(at(sets, 'question').plan.program).toBe('sat-rw');
    await sets.setHidden(true);
    wait(13 * HOUR);
    await sets.setHidden(false);
    await nextUp.open(all);
    // What the plain controller still has to do settles first.
    await engine.retry();
    const { plan, pick } = at(sets, 'question');
    expect(plan.set).not.toBe(old.set);
    await sets.check(right);
    expect(at(sets, 'checked')).toMatchObject({ saved: 'saved', pick });
    expect(of('set_end')).toMatchObject([{ set: old.set, reason: 'left' }]);
    expect(of('answer').slice(-1)).toMatchObject([{ set: plan.set, n: 1, item: pick.item }]);
    expect(of('set_start').map(({ set }) => set)).toEqual([old.set, plan.set]);
  });
});

describe('a question that cannot be asked any more while it is on screen', () => {
  /** What the other device, or a pack that goes, does to the question of that skill. */
  const changes = {
    'its program is switched off': async ({ log, index }: ReturnType<typeof device>, { skill }: Pick) => {
      await log.append({ type: 'prefs', programs: { [index.skills.find(({ id }) => id === skill)!.program]: { on: false } } });
    },
    'its pack is taken away': async ({ deps }: ReturnType<typeof device>, { item }: Pick) => {
      deps.index = { ...deps.index, pools: Object.fromEntries(Object.entries(deps.index.pools).map(([id, pool]) => [id, pool.filter(entry => !item.startsWith(entry.id))])) };
    },
    'both, and it is flagged': async (all: ReturnType<typeof device>, pick: Pick) => {
      await changes['its program is switched off'](all, pick);
      await changes['its pack is taken away'](all, pick);
      await all.log.append({ type: 'flag', item: pick.item, rev: pick.rev, reason: 'hide', on: true });
    },
  };
  const cases = Object.keys(changes) as (keyof typeof changes)[];

  it.each(cases)('is saved as it was shown, and the next one goes by the new rules: %s', async change => {
    const made = device(), { nextUp } = await made.open(), { sets } = nextUp;
    const { pick, plan } = at(sets, 'question'), d = findItem(made.index, pick.skill, pick.item)!.d;
    await changes[change](made, pick);
    expect(at(sets, 'question').pick).toEqual(pick);
    await sets.check(right);
    expect(at(sets, 'checked')).toMatchObject({ saved: 'saved', pick: { item: pick.item }, plan });
    expect(made.of('answer')).toMatchObject([{ set: plan.set, item: pick.item, rev: pick.rev, skill: pick.skill, d, ok: true }]);
    const next = nextUp.coming()!;
    expect(next.item).not.toBe(pick.item);
    if (change !== 'its pack is taken away') expect(next.skill.slice(0, 3)).not.toBe(pick.skill.slice(0, 3));
    expect(await nextUp.close()).toBe('set');
  });

  it.each(cases)('holds for one that the button has named: %s', async change => {
    const made = device(), { nextUp } = await made.open(), { sets } = nextUp;
    await sets.check(right);
    const named = nextUp.coming()!;
    await changes[change](made, named);
    await sets.next();
    expect(at(sets, 'question').pick.item).toBe(named.item);
    await sets.check(wrong);
    expect(at(sets, 'checked').saved).toBe('saved');
    expect(made.of('answer')).toMatchObject([{}, { item: named.item, rev: named.rev, n: 2 }]);
  });
});

describe('a set that was chosen elsewhere', () => {
  const chosen: SetChoice = { mode: 'skill', minutes: 5, program: null, skills: ['bc-u3-chain'] };

  /** Every answer counts, in the set that it was given in. */
  function apart({ of, log, index }: ReturnType<typeof device>, modes: string[]) {
    const starts = of('set_start'), answers = of('answer');
    expect(starts.map(({ mode }) => mode)).toEqual(modes);
    expect(new Set(starts.map(({ set }) => set)).size).toBe(modes.length);
    expect(new Set(answers.map(({ set, n }) => `${set} ${n}`)).size).toBe(answers.length);
    const { skills } = foldLearner(log.lines(), index);
    expect([...skills.values()].reduce((sum, { n }) => sum + n, 0)).toBe(answers.length);
  }
  const ways: [string, (skill: string) => SetChoice, 'ask'?][] = [
    ['the practice of its skill', skill => ({ ...chosen, skills: [skill] })],
    ['a few chosen skills', skill => ({ ...all, skills: [skill, 'bc-u3-chain', 'cy-3-4'] })],
    ['a timed set', () => all],
    ['a placement', () => ({ mode: 'placement', minutes: 5, program: 'cy', skills: [] })],
    ['a focus session', skill => ({ mode: 'focus', minutes: 15, program: null, skills: [skill] })],
    ['the quick checks of a sheet', skill => ({ ...chosen, skills: [skill] }), 'ask'],
  ];

  it.each(ways.flatMap(way => (['left', 'done', 'restarted'] as const).map(end => [way[0], end, way] as const)))('leaves the waiting question a set of its own: %s, %s', async (_, end, [, choice, ask]) => {
    const made = device(), { open, wait } = made, { engine, nextUp } = await open();
    const { pick, plan } = at(nextUp.sets, 'question'), elsewhere = choice(pick.skill);
    await nextUp.sets.setHidden(true);
    // As its page does, which loads the first question ahead.
    engine.ahead(elsewhere);
    expect(await engine.start(elsewhere, ask && [{ ask: pick.item, skill: pick.skill }])).toBe(true);
    await engine.setHidden(false);
    await engine.check(wrong);
    if (end === 'done') {
      wait(MINUTE);
      await engine.end();
    }
    await engine.setHidden(true);
    const back = end === 'restarted' ? (await open()).nextUp : nextUp;
    await back.open(all);
    await back.sets.setHidden(false);
    // A timed set that is still open is Next up's to go on with, from the answer that is on screen.
    if (back.sets.view().phase === 'checked') await back.sets.next();
    await back.sets.check(right);
    const last = at(back.sets, 'checked');
    expect(last.saved).toBe('saved');
    apart(made, elsewhere.mode === 'quick' && last.n === 2 ? ['quick'] : [elsewhere.mode, 'quick']);
    // Nobody asked it elsewhere, so it is the question that waited, under the id that it had.
    if (elsewhere.mode === 'placement') expect(last).toMatchObject({ pick: { item: pick.item }, plan });
  });

  it('takes a new id where the log knows the one of the waiting question', async () => {
    const made = device(), { nextUp: { sets } } = await made.open();
    await made.log.append({ type: 'set_start', ...at(sets, 'question').plan });
    await sets.check(right);
    expect(at(sets, 'checked').saved).toBe('saved');
    apart(made, ['quick', 'quick']);
  });

  it('is named and stays open until the first answer', async () => {
    const { open, of } = device();
    const { engine, nextUp } = await open();
    await engine.start(chosen);
    await engine.check(right);
    await nextUp.open(all);
    expect(nextUp.other()).toMatchObject({ plan: chosen, done: [{}] });
    expect(at(nextUp.sets, 'question').plan.mode).toBe('quick');
    expect(of('set_end')).toEqual([]);
    const cold = await open();
    expect(cold.nextUp.other()).toMatchObject({ plan: chosen });
    await cold.nextUp.sets.check(right);
    expect(cold.nextUp.other()).toBeNull();
    expect(of('set_end')).toMatchObject([{ reason: 'left' }]);
  });
});

describe('the switch', () => {
  it('leaves an open question in its set, with what was entered', async () => {
    const { open, of } = device();
    const { engine, nextUp } = await open();
    await nextUp.sets.type('a');
    const { plan, pick } = at(nextUp.sets, 'question');
    expect(await nextUp.close()).toBe('set');
    expect(at(engine, 'question')).toMatchObject({ plan, pick, text: 'a' });
    await engine.check(right);
    expect(await nextUp.close()).toBe('set');
    await nextUp.open(all);
    expect(at(nextUp.sets, 'checked')).toMatchObject({ plan, given: 'a' });
    expect(of('set_start')).toHaveLength(1);
  });
  it('leaves nothing behind of a question that was only looked at', async () => {
    const { open, records, note } = device();
    const { engine, nextUp } = await open();
    expect(await nextUp.close()).toBe('start');
    expect(engine.view().phase).toBe('idle');
    expect(note()).toBeNull();
    expect(records().filter(({ type }) => type !== 'device')).toEqual([]);
  });
  it('goes on from feedback that was on screen after a restart', async () => {
    const { open } = device();
    await (await open()).nextUp.sets.check(right);
    const { engine, nextUp } = await open();
    at(nextUp.sets, 'checked');
    expect(await nextUp.close()).toBe('set');
    expect(at(engine, 'question').n).toBe(2);
  });
});

describe('something short to read', () => {
  const withSheets = () => { const index = syntheticIndex(); return device({ ...index, sheets: index.skills.map(({ id, title }) => ({ skill: id, rev: 1, title, minutes: 5 })) }); };
  /** Answers of one skill, long ago enough to be another sitting, so that no other skill is new either. */
  const known = async ({ log, index, wait }: ReturnType<typeof device>, ok = true) => {
    const set = 'e'.repeat(32);
    await log.append({ type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] });
    let n = 0;
    for (const { id: skill } of index.skills) for (const d of ['e', 'm', 'h'] as const) await log.append({ type: 'answer', set, n: ++n, item: `x-${skill}-${d}`, rev: 1, skill, d, kind: 'choice', given: 'a', ok, ms: 9000, why: 'new' });
    await log.append({ type: 'set_end', set, reason: 'done', ms: 9000 });
    wait(20 * HOUR);
  };
  const opened = async (world: ReturnType<typeof device>, choice = all) => (await world.open(choice, true)).nextUp;
  /** Misses until an answer calls for something to read, which the second miss in a row on a skill does. Returns that skill. */
  const missed = async ({ sets, piece }: NextUp): Promise<string> => {
    for (let k = 0; k < 60; k += 1) {
      await sets.check(wrong);
      const now = piece();
      if (now) return now.skill;
      await sets.next();
    }
    throw new Error('nothing came to read');
  };

  it('does not come after the first miss of a new skill: its explanation has just been read', async () => {
    const world = withSheets(), nextUp = await opened(world), { sets } = nextUp;
    await sets.check(wrong);
    expect(nextUp.piece()).toBeNull();
    await sets.next();
    at(sets, 'question');
  });

  it('comes after the second miss in a row on a skill, once, and then a question on that skill', async () => {
    const world = withSheets(), nextUp = await opened(world), { sets } = nextUp;
    const skill = await missed(nextUp);
    const lines = world.records().length;
    expect(nextUp.piece()).toEqual({ skill, kind: 'example' });
    expect(world.of('answer').filter(answer => answer.skill === skill).map(({ ok }) => ok)).toEqual([false, false]);
    const next = nextUp.coming();
    expect(next!.skill).toBe(skill);
    await sets.next();
    expect(at(sets, 'reading').skill).toBe(skill);
    world.wait(30_000);
    expect(world.records(), 'reading writes nothing').toHaveLength(lines);
    await sets.next();
    expect(at(sets, 'question').pick.item).toBe(next!.item);
    await sets.check(wrong);
    expect(nextUp.piece(), 'once for a skill in a sitting').toBeNull();
    expect(world.of('set_start')).toHaveLength(1);
    expect(world.of('answer').slice(-2).map(({ skill }) => skill)).toEqual([skill, skill]);
  });

  it('is not there after a right answer', async () => {
    const world = withSheets(), nextUp = await opened(world);
    await nextUp.sets.check(right);
    expect(nextUp.piece()).toBeNull();
    await nextUp.sets.next();
    at(nextUp.sets, 'question');
  });

  it('is an example after the second miss in a row, and not after the first one of a skill that is known', async () => {
    const world = withSheets();
    await known(world, false);
    const skill = 'sat-rw-c-01', nextUp = await opened(world, { ...all, skills: [skill] }), { sets } = nextUp;
    await sets.check(wrong);
    expect(nextUp.piece(), 'the last miss was in another sitting').toBeNull();
    await sets.next();
    await sets.check(wrong);
    expect(nextUp.piece()).toEqual({ skill, kind: 'example' });
  });

  it('is passed over with one press, for the question that would have come without it', async () => {
    const world = withSheets(), nextUp = await opened(world), { sets } = nextUp;
    const skill = await missed(nextUp), before = world.of('answer').length;
    await sets.next();
    at(sets, 'reading');
    await nextUp.pass();
    expect(at(sets, 'question').pick.skill).not.toBe(skill);
    await sets.check(right);
    expect(world.of('answer')).toHaveLength(before + 1);
  });

  it('is there again after a kill, and so is what comes after it', async () => {
    const world = withSheets(), nextUp = await opened(world);
    const skill = await missed(nextUp), before = world.of('answer').length;
    await nextUp.sets.next();
    const next = nextUp.coming();
    world.wait(HOUR);
    const cold = await opened(world);
    expect(at(cold.sets, 'reading').skill).toBe(skill);
    expect(cold.piece()?.skill).toBe(skill);
    await cold.sets.next();
    expect(at(cold.sets, 'question').pick.skill).toBe(next!.skill);
    // The set was over while the app was away: it goes on in another.
    expect(world.of('answer')).toHaveLength(before);
  });

  it('passes over the key idea that an older app had on screen when it was closed: that kind is shown no more', async () => {
    const world = withSheets(), nextUp = await opened(world), { skill } = at(nextUp.sets, 'question').pick;
    await nextUp.sets.check(wrong);
    const { set, n } = world.of('answer')[0];
    world.keepRead(JSON.stringify({ on: { skill, kind: 'idea', of: `${set} ${n}` }, had: {} }));
    const cold = await opened(world);
    expect(at(cold.sets, 'checked').pick.skill, 'the answer it stood over').toBe(skill);
    expect(cold.piece()).toBeNull();
    await cold.sets.next();
    at(cold.sets, 'question');
  });

  it('comes in a new sitting again, and gives way to another choice and to the switch', async () => {
    const world = withSheets(), nextUp = await opened(world, reading), { sets } = nextUp;
    await missed(nextUp);
    await sets.next();
    at(sets, 'reading');
    await nextUp.open({ ...all, program: 'cy' });
    at(sets, 'checked');
    expect(nextUp.coming()!.skill).toMatch(/^cy-/);
    await nextUp.open(reading);
    expect(nextUp.piece(), 'it had its turn').toBeNull();
    await sets.next();
    await sets.check(wrong);
    if (nextUp.piece()) await sets.next();
    expect(await nextUp.close()).toBe('set');
    at(sets, 'checked');
  });
});
