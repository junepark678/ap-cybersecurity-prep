// The set controller over the in-memory log and store (ADR 0010 sections 2.5 and 3.6). A kill is a new controller over
// the same log and store.
import { describe, expect, it } from 'vitest';
import { validateTrainerEventShape } from '../content/generated/validators';
import { fakeEventLog, fakePrivateStore } from './fakes';
import { foldLearner } from './model';
import { createSetController, type SetController, type SetView } from './set';
import { syntheticIndex } from './simulate/content';
import type { SetPlan, TrainerEvent, TrainerIndex } from './types';

const index = syntheticIndex();
const HOUR = 3_600_000;

function device() {
  let bank = index;
  let now = Date.UTC(2027, 1, 1), ids = 0;
  const clock = () => now;
  const log = fakeEventLog(clock), store = fakePrivateStore(clock);
  const open = () => createSetController({
    log, store, get index() { return bank; }, fold: foldLearner, clock, random: bytes => (++ids).toString(16).padStart(bytes * 2, '0')
  });
  const records = () => log.lines().map(line => JSON.parse(line.raw) as TrainerEvent);
  const of = <T extends TrainerEvent['type']>(type: T) => records().filter((r): r is Extract<TrainerEvent, { type: T }> => r.type === type);
  return { log, store, open, records, of, clock, wait: (ms: number) => { now += ms; }, setBank: (next: TrainerIndex) => { bank = next; } };
}
const quick: Omit<SetPlan, 'set'> = { mode: 'quick', minutes: 5, program: null, skills: [] };
const answer = { kind: 'choice', given: 'a', ok: true } as const;
function at<P extends SetView['phase']>(controller: SetController, phase: P): Extract<SetView, { phase: P }> {
  const view = controller.view();
  expect(view.phase).toBe(phase);
  return view as Extract<SetView, { phase: P }>;
}

describe('a set', () => {
  it('starts, takes answers and "I don\'t know", and saves valid records', async () => {
    const { open, records, of, wait } = device();
    const set = open();
    expect(await set.start(quick)).toBe(true);
    const first = at(set, 'question');
    wait(20_000);
    await set.check(answer);
    expect(at(set, 'checked')).toMatchObject({ saved: 'saved', ok: true, given: 'a', n: 1, last: false });
    await set.check(answer); // a second tap changes nothing
    await set.next();
    expect(at(set, 'question').n).toBe(2);
    wait(5_000);
    await set.dontKnow('numeric');
    expect(of('answer')).toMatchObject([
      { n: 1, item: first.pick.item, skill: first.pick.skill, why: first.pick.why, given: 'a', ok: true, ms: 20_000 },
      { n: 2, kind: 'numeric', given: null, ok: false, ms: 5_000 }
    ]);
    await set.end();
    expect(at(set, 'ended')).toMatchObject({ reason: 'left', saved: 'saved', ms: 25_000 });
    expect(of('set_end')).toMatchObject([{ reason: 'left', ms: 25_000 }]);
    for (const record of records()) expect(validateTrainerEventShape(record), record.type).toBe(true);
  });

  it('ends after the question that crosses the time, not in the middle of one', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.start(quick);
    for (let n = 1; n <= 3; n++) {
      wait(90_000);
      await set.check(answer);
      expect(at(set, 'checked').last).toBe(false);
      await set.next();
    }
    wait(200_000); // 470 s of 300: the question stays
    at(set, 'question');
    await set.check(answer);
    expect(at(set, 'checked').last).toBe(true);
    await set.next();
    expect(at(set, 'ended').reason).toBe('time');
    expect(of('answer')).toHaveLength(4);
  });

  it('holds at least two questions, however slow the first', async () => {
    const { open, wait } = device();
    const set = open();
    await set.start({ ...quick, minutes: 2 });
    wait(150_000);
    await set.check(answer);
    expect(at(set, 'checked').last).toBe(false);
    await set.next();
    await set.check(answer);
    await set.end(); // from the last screen, "End" is no leaving early
    expect(at(set, 'ended').reason).toBe('time');
  });

  it('counts no time while hidden', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.start({ ...quick, minutes: 2 });
    wait(10_000);
    await set.setHidden(true);
    wait(HOUR);
    await set.setHidden(false);
    wait(5_000);
    await set.check(answer);
    expect(of('answer')[0].ms).toBe(15_000);
    await set.next();
    await set.end();
    expect(of('set_end')[0].ms).toBe(15_000);
  });

  it('counts at most five minutes of one silence, as a lid closed without a `hidden` event makes', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.start({ ...quick, minutes: 20 });
    wait(9 * HOUR);
    await set.check(answer);
    await set.next();
    await set.end();
    expect([of('answer')[0].ms, of('set_end')[0].ms]).toEqual([300_000, 300_000]);
  });

  it('ends at "next" when the answer was shown as the last, and only then, however long the reading took', async () => {
    const { open, wait } = device();
    const set = open();
    await set.start({ ...quick, minutes: 2 });
    await set.check(answer);
    await set.next();
    wait(100_000);
    await set.check(answer);
    expect(at(set, 'checked').last).toBe(false);
    wait(60_000); // past the time while reading
    await set.next();
    await set.check(answer);
    expect(at(set, 'checked').last).toBe(true);
    await set.next();
    expect(at(set, 'ended').reason).toBe('time');
  });

  it('closes a set left hidden for over 12 hours', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.start(quick);
    await set.setHidden(true);
    wait(11 * HOUR);
    expect(await set.resumable()).not.toBeNull();
    wait(2 * HOUR);
    await set.setHidden(false);
    expect(at(set, 'ended').reason).toBe('left');
    expect(of('set_end')).toHaveLength(1);
  });

  it('no longer offers a set that was left over 12 hours ago while the app kept running', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.start(quick);
    await set.setHidden(true); // its screen goes
    wait(13 * HOUR);
    expect(await set.resumable()).toBeNull();
    expect(of('set_end')).toEqual([expect.objectContaining({ reason: 'left' })]);
    expect(await set.resume()).toBe(false);
  });

  it('counts only time away from the running set, not since the screen of an earlier one went', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.start(quick);
    await set.end();
    await set.setHidden(true); // its screen goes
    wait(13 * HOUR);
    await set.start(quick);
    await set.setHidden(false); // the screen of the new one comes
    expect(at(set, 'question').n).toBe(1);
    expect(of('set_end')).toHaveLength(1);
  });

  it('runs a placement to its twelve questions, whatever the minutes', async () => {
    const { open, wait } = device();
    const set = open();
    await set.start({ mode: 'placement', minutes: 1, program: 'bc', skills: [] });
    let asked = 0;
    while (set.view().phase === 'question') {
      wait(100_000);
      await set.check(answer);
      asked++;
      expect(at(set, 'checked').last).toBe(asked === 12);
      await set.next();
    }
    expect([asked, at(set, 'ended').reason]).toEqual([12, 'done']);
  });

  it('does not start, or close the open one, when there is nothing to ask', async () => {
    const { open, of } = device();
    const set = open();
    await set.start(quick);
    expect(await set.start({ ...quick, mode: 'skill', skills: ['none'] })).toBe(false);
    expect([of('set_start').length, of('set_end').length]).toEqual([1, 0]);
  });

  it('closes this device\'s open set as left when a new one starts', async () => {
    const { open, of, wait } = device();
    await open().start(quick);
    wait(HOUR);
    const set = open();
    await set.start(quick);
    await set.start(quick);
    const [first, second] = of('set_start');
    expect(of('set_end')).toMatchObject([{ set: first.set, reason: 'left' }, { set: second.set, reason: 'left' }]);
  });
});

describe('an answer', () => {
  it('is for the question that was on screen when it was given, and for none of a set that began meanwhile', async () => {
    const { open, of } = device();
    const set = open();
    await set.start(quick);
    const first = at(set, 'question');
    // On a slow disk the taps come while the new set still waits for its first record: one call follows the other at once.
    const started = set.start(quick), checked = set.check(answer), passed = set.dontKnow('choice');
    expect(await started).toBe(true);
    await Promise.all([checked, passed]);
    const second = at(set, 'question');
    expect(second.plan.set).not.toBe(first.plan.set);
    expect(of('answer')).toEqual([]);
    // The question of the new set takes its own answer.
    await set.check(answer);
    expect(of('answer')).toMatchObject([{ set: second.plan.set, item: second.pick.item, n: 1 }]);
  });
});

describe('what comes next, said ahead', () => {
  const flag = (item: string) => ({ type: 'flag', item, rev: 1, reason: 'wrong', on: true }) as const;

  it('is what is asked, writes nothing, and does not change which questions are asked', async () => {
    const walk = async (looking: boolean) => {
      const { log, store, open, of, wait } = device();
      const set = open(), written = () => [log.lines().length, JSON.stringify([...store.files])];
      const look = (choice?: typeof quick) => {
        const before = written(), found = looking ? set.ahead(choice) : null;
        expect(written()).toEqual(before);
        return found;
      };
      const asked: string[] = [];
      for (let round = 0; round < 40; round++) {
        const choice = { ...quick, program: ([null, 'sat-math', 'cy'] as const)[round % 3] };
        const first = look(choice);
        await set.start(choice);
        if (looking) expect(at(set, 'question')).toMatchObject({ pick: first!.pick!, plan: first!.plan });
        for (let last = false; !last;) {
          expect(look(), 'an open question').toBeNull();
          wait(50_000);
          await set.check({ ...answer, ok: (asked.length * 7) % 10 < 6 });
          asked.push(of('answer').pop()!.item);
          last = at(set, 'checked').last;
          const next = look();
          await set.next();
          if (looking) expect(next?.pick ?? null).toEqual(last ? null : at(set, 'question').pick);
        }
        wait(20 * HOUR);
      }
      return asked;
    };
    const asked = await walk(true);
    expect(asked.length).toBeGreaterThan(200);
    expect(await walk(false)).toEqual(asked);
  });

  it('names the question to be put back, and of the next one once that is answered', async () => {
    const { open } = device();
    const set = open();
    await set.start(quick);
    const { pick } = at(set, 'question');
    expect((await set.resumable())!.coming, 'on screen').toMatchObject({ pick });
    expect((await open().resumable())!.coming, 'after a kill').toMatchObject({ pick });
    await set.check(answer);
    const again = open(), found = await again.resumable();
    await again.resume();
    expect(found!.coming!.pick).toEqual(at(again, 'question').pick);
  });

  it('holds across the end of the set before it', async () => {
    const { open } = device(), set = open();
    await set.start(quick);
    await set.check(answer);
    const said = set.ahead(quick)!;
    await set.end();
    expect(set.ahead(quick)).toEqual(said);
    await set.start(quick);
    expect(at(set, 'question').pick).toEqual(said.pick);
  });

  it('gives way to a flag, before a set and within one', async () => {
    const { open, log } = device(), set = open();
    const first = set.ahead(quick)!.pick!.item;
    await log.append(flag(first));
    await set.start(quick);
    expect(at(set, 'question').pick.item).not.toBe(first);
    await set.check(answer);
    const second = set.ahead()!.pick!.item;
    await log.append(flag(second));
    await set.next();
    expect(at(set, 'question').pick.item).not.toBe(second);
  });

  it('gives way to another choice of skills', async () => {
    const { open } = device(), set = open();
    const { skill } = set.ahead(quick)!, other = index.skills.find(({ id }) => id !== skill)!.id;
    await set.start({ ...quick, skills: [other] });
    expect(at(set, 'question').pick.skill).toBe(other);
  });

  it('gives way to the goals', async () => {
    const { open, log } = device(), set = open();
    const programOf = (id: string) => index.skills.find(skill => skill.id === id)!.program;
    const off = programOf(set.ahead(quick)!.skill);
    await log.append({ type: 'prefs', programs: { [off]: { on: false } } });
    await set.start(quick);
    expect(programOf(at(set, 'question').pick.skill)).not.toBe(off);
  });

  it('gives way to answers from another device, as if nothing had been said', async () => {
    // The other device has just answered what this one was about to ask.
    const run = async (looking: boolean) => {
      const { open, log, clock } = device(), set = open();
      const other = fakeEventLog(clock, '00000000000000d2');
      const peer = createSetController({ log: other, store: fakePrivateStore(clock), index, fold: foldLearner, clock, random: bytes => 'e'.repeat(bytes * 2) });
      const chosen = { ...quick, skills: [index.skills[0].id] };
      const said = looking ? set.ahead(chosen)!.pick!.item : null;
      await peer.start(chosen);
      for (let n = 0; n < 6; n++) { await peer.check(answer); await peer.next(); }
      await log.importLines(other.lines());
      await set.start(chosen);
      return { said, asked: at(set, 'question').pick.item };
    };
    const { said, asked } = await run(true);
    expect(asked).toBe((await run(false)).asked);
    expect(asked).not.toBe(said);
  });

  it('gives way to other questions in the bank', async () => {
    const { open, setBank } = device(), set = open();
    const { skill } = set.ahead(quick)!;
    setBank({ ...index, pools: { ...index.pools, [skill]: [] } });
    await set.start(quick);
    expect(at(set, 'question').pick.skill).not.toBe(skill);
  });

  it('stands while time passes until it is asked for again, and then speaks of what is due by then', async () => {
    const { open, wait } = device(), set = open();
    // Not a set of several chosen skills: there every second question goes to the one that has waited longest, whatever the day (C47).
    const few = quick;
    for (let n = 0; n < 12; n++) {
      await set.start(few);
      for (let last = false; !last;) { await set.check({ ...answer, ok: n % 4 > 0 }); wait(60_000); last = at(set, 'checked').last; await set.next(); }
    }
    let changed = 0;
    for (let n = 0; n < 12; n++) {
      const said = set.ahead(few)!;
      wait(50 * 60_000);
      expect(set.ahead(few)).toEqual(said);
      wait(200 * HOUR);
      const later = set.ahead(few)!;
      if (later.pick!.item !== said.pick!.item) changed++;
      wait(60 * HOUR);
      await set.start(few);
      expect(at(set, 'question').pick, 'what was said is what is asked').toEqual(later.pick);
      await set.end();
    }
    expect(changed).toBeGreaterThan(0);
  });
});

describe('interrupted', () => {
  async function started() {
    const world = device();
    const set = world.open();
    await set.start(quick);
    world.wait(8_000);
    await set.check(answer);
    await set.next();
    world.wait(4_000);
    await set.type('Büro 3');
    return { ...world, set, question: at(set, 'question') };
  }

  it('brings back the same question with the typed text, and the time counted', async () => {
    const { open, of, store, wait, question } = await started();
    expect(store.files.get('trainer/draft.json')).toMatch(/^[\x20-\x7e]+\n$/);
    wait(11 * HOUR);
    const set = open();
    expect((await set.resumable())!.done).toHaveLength(1);
    expect(await set.resume()).toBe(true);
    expect(at(set, 'question')).toEqual(question);
    wait(1_000);
    await set.check(answer);
    expect(of('answer')[1]).toMatchObject({ n: 2, ms: 5_000 });
  });

  it('survives a kill after each step', async () => {
    const { open, of, question, set: killed, store } = await started();
    let set = open();
    await set.resume();
    expect(at(set, 'question')).toEqual(question);
    set = open(); // at once again
    await set.resume();
    expect(at(set, 'question')).toEqual(question);
    await set.check(answer);
    set = open(); // after the answer, before "next": the answered draft is dropped
    await set.resume();
    const third = at(set, 'question');
    expect([third.n, third.text]).toEqual([3, '']);
    expect(third.pick.item).not.toBe(question.pick.item);
    store.files.delete('trainer/draft.json'); // between set_start or an answer and the draft's write
    set = open();
    await set.resume();
    expect(at(set, 'question').pick).toEqual(third.pick);
    expect(of('set_end')).toHaveLength(0);
    expect(killed.view().phase).toBe('question');
  });

  it('judges the time before a set is continued once, by the rule for continuing', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.setHidden(true); // the screen of an earlier set has gone
    wait(13 * HOUR);
    await open().start(quick); // the log now holds an open set that this controller does not have on screen
    wait(HOUR);
    expect(await set.resume()).toBe(true);
    await set.setHidden(false);
    expect(at(set, 'question').n).toBe(1);
    expect(of('set_end')).toHaveLength(0);
  });

  it('ends by time on return when the crossing question had been answered', async () => {
    const { open, wait } = device();
    const set = open();
    await set.start({ ...quick, minutes: 1 });
    await set.check(answer);
    await set.next();
    wait(70_000);
    await set.check(answer);
    const again = open();
    expect(await again.resume()).toBe(false);
    expect(at(again, 'ended')).toMatchObject({ reason: 'time', ms: 70_000 });
  });

  it('keeps the time read on a feedback screen, so that a set shown as over ends on return', async () => {
    const { open, of, wait } = device();
    const set = open();
    await set.start(quick);
    for (let n = 1; n <= 5; n++) {
      if (n > 1) {
        wait(30_000);
        await set.next();
      }
      wait(45_000);
      await set.check(answer);
    }
    expect(at(set, 'checked').last).toBe(true);
    wait(30_000);
    await set.setHidden(true); // and the system closes the app
    const again = open();
    expect(await again.resume()).toBe(false);
    expect(of('set_end')).toMatchObject([{ reason: 'time', ms: 375_000 }]);
    expect(of('answer')).toHaveLength(5);
  });

  it('is closed as left after 12 hours', async () => {
    const { open, of, wait } = await started();
    wait(12 * HOUR + 1);
    const set = open();
    expect(await set.resumable()).toBeNull();
    expect(await set.resume()).toBe(false);
    expect(of('set_end')).toMatchObject([{ reason: 'left', ms: 12_000 }]);
  });

  it('offers nothing while the close cannot be written, and closes on the next try', async () => {
    const { open, of, wait, log } = await started();
    wait(13 * HOUR);
    log.fail('no-space');
    const set = open();
    expect(await set.resumable()).toBeNull();
    expect(await set.resume()).toBe(false);
    await expect(set.start(quick)).rejects.toMatchObject({ code: 'no-space' });
    log.fail(null);
    expect(await set.resumable()).toBeNull();
    expect(of('set_end')).toMatchObject([{ reason: 'left' }]);
  });

  it('asks another question when the open one has been flagged since', async () => {
    const { open, log, question } = await started();
    await log.append({ type: 'flag', item: question.pick.item, rev: 1, reason: 'wrong', on: true });
    const set = open();
    await set.resume();
    expect(at(set, 'question').pick.item).not.toBe(question.pick.item);
  });

  it('is not offered to another device', async () => {
    const { open, log } = await started();
    await log.rotateDevice();
    expect(await open().resumable()).toBeNull();
  });
});

describe('a failed write', () => {
  it('leaves the answer on screen as not saved, and tries the same record again', async () => {
    const { log, open, of, question } = await (async () => {
      const world = device();
      const set = world.open();
      await set.start(quick);
      return { ...world, set, open: () => set, question: at(set, 'question') };
    })();
    const set = open();
    const events: unknown[] = [];
    const append = log.append.bind(log);
    log.append = event => { events.push(event); return append(event); };
    log.fail('no-space');
    await set.check(answer);
    expect(at(set, 'checked')).toMatchObject({ saved: 'failed', given: 'a', pick: question.pick });
    await set.next();
    await set.end();
    expect(await set.start(quick)).toBe(false);
    expect(at(set, 'checked').saved).toBe('failed');
    expect(of('answer')).toHaveLength(0);
    log.fail(null);
    await set.retry();
    expect(at(set, 'checked').saved).toBe('saved');
    expect(events).toHaveLength(2);
    expect(events[1]).toBe(events[0]);
    await set.next();
    expect(at(set, 'question').n).toBe(2);
  });

  it('brings the question back after a kill when its answer never got written', async () => {
    const { log, open } = device();
    const set = open();
    await set.start(quick);
    const question = at(set, 'question');
    log.fail('io');
    await set.check({ kind: 'short', given: 'rwx', ok: false });
    log.fail(null);
    const again = open();
    await again.resume();
    expect(at(again, 'question')).toEqual({ ...question, text: 'rwx' });
  });

  it('shows the end as not saved until it is', async () => {
    const { log, open, of } = device();
    const set = open();
    await set.start(quick);
    log.fail('io');
    await set.end();
    expect(at(set, 'ended').saved).toBe('failed');
    log.fail(null);
    await set.retry();
    expect([at(set, 'ended').saved, of('set_end').length]).toEqual(['saved', 1]);
  });

  it('goes on without the draft', async () => {
    const { store, open } = device();
    store.fail('replace', 'no-space');
    const set = open();
    await set.start(quick);
    await set.type('12');
    await set.check(answer);
    expect(at(set, 'checked').saved).toBe('saved');
  });

  it('rejects a start it cannot write, and leaves nothing on screen', async () => {
    const { log, open } = device();
    const set = open();
    log.fail('read-only');
    await expect(set.start(quick)).rejects.toMatchObject({ code: 'read-only' });
    at(set, 'idle');
  });
});

describe('typing', () => {
  const turn = () => new Promise(resolve => setTimeout(resolve));

  it('shows the last text at once, and a check after it waits for one write at most', async () => {
    const { open, store, of } = device();
    const set = open();
    await set.start(quick);
    // A slow disk: each write lands only when the test says.
    const replace = store.replace.bind(store);
    const writes: { given: unknown; land: () => void }[] = [];
    store.replace = (...args) => new Promise<void>(land => writes.push({ given: JSON.parse(args[1]).given, land }))
      .then(() => replace(...args));
    const calls = [set.type('1')];
    await turn();
    for (const text of ['12', '123', '1234', '12345']) calls.push(set.type(text));
    expect(at(set, 'question').text).toBe('12345');
    calls.push(set.check({ kind: 'numeric', given: '12345', ok: true }));
    writes[0].land();
    await turn();
    // The one under way, then the check's own: the four in between are never written.
    expect(writes.map(write => write.given)).toEqual(['1', '12345']);
    // The verdict does not wait for that last one.
    expect([at(set, 'checked').saved, of('answer').length]).toEqual(['saved', 1]);
    writes[1].land();
    await Promise.all(calls);
  });

  it('writes no draft for text that arrives as the answer is being checked', async () => {
    const { open, store } = device();
    const set = open();
    await set.start(quick);
    await Promise.all([set.check(answer), set.type('late')]);
    expect(JSON.parse(store.files.get('trainer/draft.json')!).given).toBe('a');
    at(set, 'checked');
  });
});
