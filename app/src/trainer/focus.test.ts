// Focus sessions and quick checks as sets of the set controller (ADR 0010 sections 2.5 and 3.9). A kill is a new
// controller over the same log and store.
import { describe, expect, it } from 'vitest';
import { validateTrainerEventShape } from '../content/generated/validators';
import { fakeEventLog, fakeLearner, fakePrivateStore } from './fakes';
import { bySkill, checkSteps, needOf, proposals, sessionSteps, timeLeft } from './focus';
import { DAY, foldLearner } from './model';
import { createSetController, type SetController, type SetView } from './set';
import { syntheticIndex } from './simulate/content';
import type { TrainerEvent, TrainerIndex, TrainerSheet } from './types';

const bank = syntheticIndex();
const [ONE, TWO, THREE] = bank.skills.filter(({ program }) => program === 'sat-rw');
const MINUTE = 60_000, HOUR = 60 * MINUTE;
/** Three questions of the skill, as its sheet names them. */
const checksOf = (skill: string): string[] => bank.pools[skill].flatMap(({ id, n }) => n ? Array.from({ length: n }, (_, k) => `${id}-${String(k + 1).padStart(3, '0')}`) : [id]).slice(0, 3);
const sheet = (skill: string) => ({ skill, checks: checksOf(skill) }) as TrainerSheet;
const index: TrainerIndex = { ...bank, sheets: bank.skills.map(({ id, title }) => ({ skill: id, rev: 1, title, minutes: 5 })) };
const session = { mode: 'focus', minutes: 15, program: null, skills: [ONE.id, TWO.id] } as const;
const start = (set: SetController) => set.start({ ...session, skills: [...session.skills] }, sessionSteps([sheet(ONE.id), sheet(TWO.id)]));

function device() {
  let now = Date.UTC(2027, 1, 1), ids = 0;
  const clock = () => now;
  const log = fakeEventLog(clock), store = fakePrivateStore(clock);
  const open = () => createSetController({
    log, store, index, fold: foldLearner, clock, random: bytes => (++ids).toString(16).padStart(bytes * 2, '0')
  });
  const records = () => log.lines().map(line => JSON.parse(line.raw) as TrainerEvent);
  const of = <T extends TrainerEvent['type']>(type: T) => records().filter((r): r is Extract<TrainerEvent, { type: T }> => r.type === type);
  return { log, store, open, records, of, wait: (ms: number) => { now += ms; } };
}
const answer = { kind: 'choice', given: 'a', ok: true } as const;
function at<P extends SetView['phase']>(controller: SetController, phase: P): Extract<SetView, { phase: P }> {
  const view = controller.view();
  expect(view.phase).toBe(phase);
  return view as Extract<SetView, { phase: P }>;
}
async function answerThrough(set: SetController, count: number) {
  for (let n = 0; n < count; n++) { at(set, 'question'); await set.check(answer); await set.next(); }
}

describe('a focus session', () => {
  it('goes through each sheet and its quick checks, then on with questions of its skills, in one set', async () => {
    const { open, of, records } = device(), set = open();
    expect(await start(set)).toBe(true);
    expect(at(set, 'reading').skill).toBe(ONE.id);
    await set.next();
    await answerThrough(set, 3);
    expect(at(set, 'reading').skill).toBe(TWO.id);
    await set.next();
    await answerThrough(set, 5);
    const answers = of('answer');
    expect(answers.map(({ item }) => item).slice(0, 6)).toEqual([...checksOf(ONE.id), ...checksOf(TWO.id)]);
    expect(answers.slice(0, 6).every(({ why }) => why === 'chosen')).toBe(true);
    expect(new Set(answers.map(({ item }) => item)).size, 'nothing is asked twice').toBe(8);
    expect(answers.every(({ skill }) => session.skills.includes(skill))).toBe(true);
    expect(of('set_start')).toMatchObject([{ mode: 'focus', minutes: 15, skills: [ONE.id, TWO.id] }]);
    for (const record of records()) expect(validateTrainerEventShape(record), record.type).toBe(true);
  });

  it('counts reading as its time and nothing while hidden', async () => {
    const { open, of, wait } = device(), set = open();
    await start(set);
    wait(4 * MINUTE);
    await set.setHidden(true);
    wait(HOUR);
    await set.setHidden(false);
    expect(set.time()).toEqual({ ms: 4 * MINUTE, limit: 15 * MINUTE });
    await set.next();
    wait(30_000);
    await set.check(answer);
    await set.end();
    expect(of('answer')[0].ms, 'the sheet is not time on the question').toBe(30_000);
    expect(of('set_end')).toMatchObject([{ reason: 'left', ms: 4 * MINUTE + 30_000 }]);
  });

  it('lets the question on screen be finished when the time is up, then asks, and goes on for 5 minutes or stops', async () => {
    const { open, of, wait } = device(), set = open();
    await start(set);
    await set.next();
    await answerThrough(set, 1);
    for (let n = 0; n < 4; n++) { wait(4 * MINUTE); set.time(); }
    at(set, 'question');
    await set.check(answer);
    expect(at(set, 'checked').last, 'whether it is the last is still open').toBe(false);
    await set.next();
    expect(at(set, 'timeup').answers).toHaveLength(2);
    wait(3 * MINUTE);
    expect(set.time().ms, 'the clock stands while it asks').toBe(16 * MINUTE);
    expect(of('set_end')).toEqual([]);

    await set.extend(5);
    expect(set.time()).toEqual({ ms: 16 * MINUTE, limit: 21 * MINUTE });
    await answerThrough(set, 1);
    expect(at(set, 'reading').skill, 'its steps go on where they were').toBe(TWO.id);
    await set.next();
    wait(5 * MINUTE);
    await set.check(answer);
    await set.next();
    at(set, 'timeup');
    await set.end();
    expect(at(set, 'ended')).toMatchObject({ reason: 'time', ms: 21 * MINUTE });
    expect(of('set_end')).toMatchObject([{ reason: 'time', ms: 21 * MINUTE }]);
  });

  it('comes back at the same stage after a kill: the sheet, the question with its text, or the choice at the end', async () => {
    const { open, wait } = device();
    let set = open();
    await start(set);
    wait(2 * MINUTE);
    await set.setHidden(true);
    set = open();
    expect((await set.resumable())?.plan.mode).toBe('focus');
    expect(await set.resume()).toBe(true);
    expect(at(set, 'reading').skill).toBe(ONE.id);
    expect(set.time()).toEqual({ ms: 2 * MINUTE, limit: 15 * MINUTE });

    await set.next();
    await answerThrough(set, 1);
    await set.type('c');
    set = open();
    await set.resume();
    expect(at(set, 'question')).toMatchObject({ n: 2, text: 'c', pick: { item: checksOf(ONE.id)[1] } });
    await answerThrough(set, 2);
    expect(at(set, 'reading').skill, 'the steps that were left are kept').toBe(TWO.id);

    // Past the time, at a sheet: closing the app does not skip it.
    for (let n = 0; n < 4; n++) { wait(4 * MINUTE); set.time(); }
    await set.setHidden(true);
    set = open();
    await set.resume();
    expect(at(set, 'reading').skill).toBe(TWO.id);
    await set.next();
    at(set, 'timeup');
    set = open();
    await set.resume();
    at(set, 'timeup');
    await set.extend(5);
    expect(at(set, 'question').pick.item).toBe(checksOf(TWO.id)[0]);
    set = open();
    await set.resume();
    expect(set.time().limit - set.time().ms, 'the added minutes are kept').toBe(5 * MINUTE);
  });

  it('keeps the time of a long read although the app is killed without a warning', async () => {
    const { open, wait } = device();
    let set = open();
    await start(set);
    for (let n = 0; n < 125; n++) { wait(1000); set.time(); }
    await set.resumable();
    set = open();
    await set.resume();
    expect(set.time().ms).toBeGreaterThanOrEqual(115_000);
  });

  it('goes on without the steps when the draft is lost', async () => {
    const { open, store } = device();
    await start(open());
    store.files.set('trainer/draft.json', '{"set":');
    const set = open();
    await set.resume();
    expect(session.skills).toContain(at(set, 'question').pick.skill);
  });

  it('leaves out a quick check that is flagged or gone', async () => {
    const { log, open } = device(), set = open();
    const [first, second] = checksOf(ONE.id);
    await log.append({ type: 'flag', item: first, rev: 1, reason: 'wrong', on: true });
    await set.start({ ...session, skills: [ONE.id] }, [{ ask: 'x-gone-001', skill: ONE.id }, ...checkSteps(sheet(ONE.id))]);
    expect(at(set, 'question').pick.item).toBe(second);
  });
});

it('quick checks alone are a set that ends after them, however long they take', async () => {
  const { open, of, wait } = device();
  let set = open();
  await set.start({ mode: 'skill', minutes: 5, program: null, skills: [ONE.id] }, checkSteps(sheet(ONE.id)));
  wait(4 * MINUTE);
  await answerThrough(set, 1);
  wait(4 * MINUTE);
  await answerThrough(set, 1);
  set = open();
  await set.resume();
  expect(at(set, 'question').n).toBe(3);
  await set.check(answer);
  expect(at(set, 'checked').last).toBe(true);
  await set.next();
  expect(at(set, 'ended').reason).toBe('done');
  expect(of('answer').map(({ item }) => item)).toEqual(checksOf(ONE.id));
});

describe('the proposals', () => {
  const now = Date.UTC(2027, 1, 1);
  it('put weak skills first, then due ones, then new ones of every program', () => {
    const state = fakeLearner(index, {
      [ONE.id]: { n: 5, band: 'building', strength: 0.6, step: 1, dueAt: now - DAY },
      [TWO.id]: { n: 5, band: 'solid', strength: 0.9, step: 1, dueAt: now - DAY },
      [THREE.id]: { n: 5, band: 'shaky', strength: 0.3, step: 1, dueAt: now + DAY },
    });
    const found = proposals(state, index, now);
    expect(found.slice(0, 3).map(({ skill, need }) => [skill.id, need])).toEqual([[THREE.id, 'weak'], [ONE.id, 'weak'], [TWO.id, 'due']]);
    expect(new Set(found.slice(3, 6).map(({ skill }) => skill.program)).size).toBe(3);
    expect(needOf(state, THREE.id, now)).toBe('weak');
    state.prefs.programs['sat-rw'].on = false;
    expect(proposals(state, index, now).some(({ skill }) => skill.program === 'sat-rw')).toBe(false);
  });
});

it('counts the answers of each skill and writes the time left', () => {
  const done = (skill: string, ok: boolean) => ({ item: '', skill, d: 'e', ok, why: 'chosen' }) as const;
  expect(bySkill([done('b', true), done('a', false), done('b', false)])).toEqual([{ skill: 'b', right: 1, count: 2 }, { skill: 'a', right: 0, count: 1 }]);
  expect([0, 1, 61_000, 899_500, 1_000_000].map(ms => timeLeft({ ms, limit: 900_000 }))).toEqual(['15:00', '15:00', '13:59', '0:01', '0:00']);
});
