// Focus sessions and quick checks as sets of the set controller (ADR 0010 sections 2.5 and 3.9). A kill is a new
// controller over the same log and store.
import { describe, expect, it } from 'vitest';
import { validateTrainerEventShape } from '../content/generated/validators';
import { fakeEventLog, fakeLearner, fakePrivateStore } from './fakes';
import { checksNow, checkSteps, IN_MIND_MS, needOf, proposals, sessionSteps, timeLeft } from './focus';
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
const start = (set: SetController) => set.start({ ...session, skills: [...session.skills] }, sessionSteps([sheet(ONE.id), sheet(TWO.id)], foldLearner([], index), index, 0));

function device(content = index) {
  let now = Date.UTC(2027, 1, 1), ids = 0;
  const clock = () => now;
  const log = fakeEventLog(clock), store = fakePrivateStore(clock);
  const open = () => createSetController({
    log, store, index: content, fold: foldLearner, clock, random: bytes => (++ids).toString(16).padStart(bytes * 2, '0')
  });
  const records = () => log.lines().map(line => JSON.parse(line.raw) as TrainerEvent);
  const of = <T extends TrainerEvent['type']>(type: T) => records().filter((r): r is Extract<TrainerEvent, { type: T }> => r.type === type);
  return { log, store, open, records, of, clock, wait: (ms: number) => { now += ms; } };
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

  it('says ahead what comes: the sheet with no question, a check, and nothing once the time is up', async () => {
    const { open, wait } = device(), set = open();
    await start(set);
    expect((await open().resumable())!.coming, 'the sheet that is open').toMatchObject({ skill: ONE.id, pick: null });
    await set.next();
    await answerThrough(set, 1);
    await set.check(answer);
    expect(set.ahead()).toMatchObject({ skill: ONE.id, pick: { item: checksOf(ONE.id)[2], why: 'chosen' } });
    await set.next();
    await set.check(answer);
    expect(set.ahead()).toMatchObject({ skill: TWO.id, pick: null });
    await set.next();
    await set.next();
    for (let n = 0; n < 4; n++) { wait(4 * MINUTE); set.time(); }
    await set.check(answer);
    expect(at(set, 'checked').last).toBe(false);
    expect(set.ahead()).toBeNull();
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

  it('ends on time also when the app was closed at the choice', async () => {
    const { open, of, wait } = device();
    let set = open();
    await start(set);
    await set.next();
    await answerThrough(set, 1);
    for (let n = 0; n < 4; n++) { wait(4 * MINUTE); set.time(); }
    await answerThrough(set, 1);
    at(set, 'timeup');
    set = open();
    await set.resume();
    at(set, 'timeup');
    await set.end();
    expect(of('set_end')).toMatchObject([{ reason: 'time' }]);
  });

  it('keeps a clock that was put away, over a kill and at any stage', async () => {
    const { open } = device();
    let set = open();
    await start(set);
    expect(set.clockShown()).toBe(true);
    await set.showClock(false);
    set = open();
    await set.resume();
    expect(set.clockShown()).toBe(false);
    await set.next();
    await set.showClock(true);
    set = open();
    await set.resume();
    at(set, 'question');
    expect(set.clockShown()).toBe(true);
  });

  it('says at a sheet what follows it, and passes over quick checks answered just now', async () => {
    const { open, log, clock, wait } = device(), set = open();
    await set.start({ mode: 'skill', minutes: 5, program: null, skills: [ONE.id] }, checkSteps(sheet(ONE.id)));
    await answerThrough(set, 3);
    wait(10 * MINUTE);
    await set.start({ ...session, skills: [...session.skills] }, sessionSteps([sheet(ONE.id), sheet(TWO.id)], foldLearner(log.lines(), index), index, clock()));
    expect(at(set, 'reading')).toMatchObject({ skill: ONE.id, checks: 0, more: true });
    await set.next();
    expect(at(set, 'reading')).toMatchObject({ skill: TWO.id, checks: 3, more: false });
    const again = open();
    await again.resume();
    expect(at(again, 'reading')).toMatchObject({ skill: TWO.id, checks: 3, more: false });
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

describe('the further worked examples of a session', () => {
  /** Two skills with nothing but their quick checks, so that the questions run out. The second one's sheet has more examples. */
  const pools = Object.fromEntries([ONE, TWO].map(({ id }) => [id, checksOf(id).map(item => ({ id: item, rev: 1, d: 'e' as const, s: 60 }))]));
  const short: TrainerIndex = { ...index, pools };
  const more = [{ level: 'easy' }] as unknown as TrainerSheet['more'];
  const steps = () => sessionSteps([sheet(ONE.id), { ...sheet(TWO.id), more }], foldLearner([], short), short, 0);
  const begin = async (set: SetController) => {
    expect(await set.start({ ...session, skills: [...session.skills] }, steps())).toBe(true);
    await set.next();
    await answerThrough(set, 3);
    await set.next();
    await answerThrough(set, 2);
  };

  it('are offered when no question is left, on the time of the session, and also after a kill', async () => {
    const { open, of, wait } = device(short);
    let set = open();
    await begin(set);
    await set.check(answer);
    expect(at(set, 'checked').last, 'something follows').toBe(false);
    await set.next();
    expect(at(set, 'spare').skills, 'only those that have some').toEqual([TWO.id]);
    wait(3 * MINUTE);
    expect(set.time().ms).toBe(3 * MINUTE);
    await set.setHidden(true);
    set = open();
    expect(await set.resume()).toBe(true);
    expect(at(set, 'spare').skills).toEqual([TWO.id]);
    wait(MINUTE);
    await set.end();
    expect(of('set_end')).toMatchObject([{ reason: 'done', ms: 4 * MINUTE }]);
  });

  it('are not offered once the time is up', async () => {
    const { open, of, wait } = device(short), set = open();
    await begin(set);
    for (let n = 0; n < 4; n++) { wait(4 * MINUTE); set.time(); }
    await set.check(answer);
    expect(at(set, 'checked').last).toBe(true);
    await set.next();
    at(set, 'ended');
    expect(of('set_end')).toMatchObject([{ reason: 'time' }]);
  });

  it('are nothing where the sheets have none', async () => {
    const { open, of } = device(short), set = open();
    await set.start({ ...session, skills: [ONE.id] }, sessionSteps([sheet(ONE.id)], foldLearner([], short), short, 0));
    await set.next();
    await answerThrough(set, 3);
    at(set, 'ended');
    expect(of('set_end')).toMatchObject([{ reason: 'done' }]);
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

describe('the quick checks of a sheet', () => {
  const choice = { mode: 'skill', minutes: 5, program: null, skills: [ONE.id] } as const;
  const begin = (set: SetController) => set.start({ ...choice, skills: [ONE.id] }, checkSteps(sheet(ONE.id)));
  const items = (steps: ReturnType<typeof checksNow>['steps']) => steps.map(step => 'ask' in step ? step.ask : null);

  it('are what is left of them while their set is open, also after a kill', async () => {
    const { open, log, clock, wait } = device();
    let set = open();
    const now = async () => checksNow(sheet(ONE.id), foldLearner(log.lines(), index), index, clock(), await set.resumable());
    expect(items((await now()).steps)).toEqual(checksOf(ONE.id));
    await begin(set);
    await answerThrough(set, 1);
    for (const kill of [false, true]) {
      if (kill) { wait(2 * HOUR); set = open(); }
      expect(await now(), String(kill)).toMatchObject({ open: true, backAt: null });
      expect(items((await now()).steps)).toEqual(checksOf(ONE.id).slice(1));
    }
    // A set of the picker's questions on the same skill is not theirs.
    await set.start({ ...choice, skills: [ONE.id] });
    expect((await now()).open).toBe(false);
  });

  it('wait an hour once answered, and leave out what is flagged', async () => {
    const { open, of, log, clock, wait } = device(), set = open();
    const now = async () => checksNow(sheet(ONE.id), foldLearner(log.lines(), index), index, clock(), await set.resumable());
    await begin(set);
    await set.check(answer);
    wait(MINUTE);
    await set.next();
    await answerThrough(set, 2);
    at(set, 'ended');
    expect(await now()).toEqual({ steps: [], open: false, backAt: of('answer')[0].t + IN_MIND_MS });
    wait(IN_MIND_MS - MINUTE + 10);
    expect(items((await now()).steps)).toEqual(checksOf(ONE.id).slice(0, 1));
    wait(MINUTE);
    await log.append({ type: 'flag', item: checksOf(ONE.id)[1], rev: 1, reason: 'hide', on: true });
    expect(await now()).toMatchObject({ backAt: null });
    expect(items((await now()).steps)).toEqual([checksOf(ONE.id)[0], checksOf(ONE.id)[2]]);
  });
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

it('writes the time left', () => {
  expect([0, 1, 61_000, 899_500, 1_000_000].map(ms => timeLeft({ ms, limit: 900_000 }))).toEqual(['15:00', '15:00', '13:59', '0:01', '0:00']);
});
