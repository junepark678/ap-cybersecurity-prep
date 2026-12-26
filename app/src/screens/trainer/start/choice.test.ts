import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { fakeEventLog, fakeLearner, fakePrivateStore } from '../../../trainer/fakes';
import { openEventLog } from '../../../trainer/log';
import { foldLearner } from '../../../trainer/model';
import { nextPick } from '../../../trainer/picker';
import type { EventLog, LearnerState, SetPlan, TrainerIndex } from '../../../trainer/types';
import { choicePlan, choiceNote, choiceOf, choiceWords, choosable, chosenSkills, currentChoice, EVERYTHING, keepChoice, type Choice } from './choice';

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;

const BC_CHAIN = 'bc-u3-chain', RW_WORDS = 'sat-rw-c-01', RW_INFER = 'sat-rw-i-01', CY = 'cy-3-4';
const reading: Choice = { program: 'sat-rw', skills: [] }, three: Choice = { program: null, skills: [CY, BC_CHAIN, RW_WORDS] };
const off = (...programs: (keyof LearnerState['prefs']['programs'])[]) => {
  const state = fakeLearner(index);
  for (const program of programs) state.prefs.programs[program].on = false;
  return state;
};
const set = (n: number) => String(n).padStart(32, '0');
const begin = (log: EventLog, n: number, plan: Omit<SetPlan, 'set'>) => log.append({ type: 'set_start', set: set(n), ...plan });
let ids = 0;
const realLog = () => openEventLog(fakePrivateStore(), () => 1000, bytes => (++ids).toString(16).padStart(bytes * 2, '0'), async () => ({ name: 'Test', platform: 'linux', app: '0', tz: 'UTC' }));
const memory = () => { const kept = new Map<string, string>(); return { getItem: (key: string) => kept.get(key) ?? null, setItem: (key: string, text: string) => { kept.set(key, text); } }; };
const noteOver = (storage = memory()) => choiceNote(() => storage);
const now = (log: EventLog, note = noteOver(), state = fakeLearner(index)) => currentChoice(log.lines(), note, state, index);

describe('what is remembered from the log', () => {
  it('is everything until a set was begun with something else', () => {
    expect(now(fakeEventLog())).toEqual(EVERYTHING);
  });

  it.each([['a program', reading], ['skills', three], ['everything', EVERYTHING]])('is %s, as the latest set was begun with it', async (_, choice) => {
    const log = fakeEventLog();
    await begin(log, 1, choicePlan({ program: 'cy', skills: [] }, 5));
    await begin(log, 2, choicePlan(choice, 5));
    expect(now(log)).toEqual(choice);
  });

  it('is not changed by the practice of one skill, a focus session or a placement', async () => {
    const log = fakeEventLog();
    await begin(log, 1, choicePlan(three, 5));
    await begin(log, 2, { mode: 'skill', minutes: 5, program: null, skills: [RW_INFER] });
    await begin(log, 3, { mode: 'focus', minutes: 15, program: null, skills: [RW_INFER, CY] });
    await begin(log, 4, { mode: 'placement', minutes: 5, program: 'sat-math', skills: [] });
    expect(now(log)).toEqual(three);
  });

  it('reaches a second device with the log, over what was chosen there before', async () => {
    let clock = 1000;
    const phone = fakeEventLog(() => clock), desk = fakeEventLog(() => clock, '00000000000000d2'), note = noteOver();
    keepChoice(note, desk.lines(), clock, reading);
    clock = 2000;
    await begin(phone, 1, choicePlan(three, 5));
    await desk.importLines(phone.lines());
    expect(now(desk, note)).toEqual(three);
  });

  it('is written as a record that the log takes and the picker keeps to', async () => {
    const log = await realLog();
    await begin(log, 1, choicePlan(three, 5));
    const state = foldLearner(log.lines(), index), [{ plan }] = state.openSets.values();
    expect(plan).toEqual({ set: set(1), mode: 'quick', minutes: 5, program: null, skills: three.skills });
    expect(three.skills).toContain(nextPick(state, index, plan, [], 1000)!.skill);
  });

  it('fits into one record of the log with more skills than a release has, by longer ids', async () => {
    // The release has 128, whose ids take 2,228 bytes in a list.
    const skills = Array.from({ length: 129 }, (_, k) => `bc-u10-${String(k).padStart(20, 'x')}`);
    const log = await realLog();
    await expect(begin(log, 1, choicePlan({ program: null, skills }, 5))).resolves.toBeDefined();
  });
});

describe('a choice that no set has begun with yet', () => {
  it('holds over a restart, also with nothing in the log', () => {
    const storage = memory();
    keepChoice(noteOver(storage), [], 1000, three);
    expect(now(fakeEventLog(), noteOver(storage))).toEqual(three);
  });

  it('comes before an earlier set, also one that a fast clock dated later, and after a later one', async () => {
    let clock = 9000;
    const log = fakeEventLog(() => clock), note = noteOver();
    await begin(log, 1, choicePlan(reading, 5));
    keepChoice(note, log.lines(), 1000, three);
    expect(now(log, note)).toEqual(three);
    keepChoice(note, log.lines(), 1000, EVERYTHING);
    expect(now(log, note)).toEqual(EVERYTHING);
    clock = 9001;
    await begin(log, 2, choicePlan({ program: 'cy', skills: [] }, 5));
    expect(now(log, note)).toEqual({ program: 'cy', skills: [] });
  });

  it('holds for the visit where nothing can be kept, and what cannot be read is no choice', () => {
    const refusing = choiceNote(() => { throw new Error('refused'); });
    expect(now(fakeEventLog(), refusing)).toEqual(EVERYTHING);
    keepChoice(refusing, [], 1000, reading);
    expect(now(fakeEventLog(), refusing)).toEqual(reading);
    for (const text of ['', 'null', '{', '[]', '{"program":"xx","skills":[],"t":1}', '{"program":null,"skills":[7],"t":1}', '{"program":null,"skills":[]}'])
      expect(now(fakeEventLog(), { read: () => text, write() {} })).toEqual(EVERYTHING);
  });
});

describe('what is left of a choice', () => {
  const kept = (choice: Choice, state: LearnerState, bank = index) => {
    const note = noteOver();
    keepChoice(note, [], 1, choice);
    return currentChoice([], note, state, bank);
  };

  it('is without the skills of a program that was switched off, and comes back with it', () => {
    expect(kept(three, off('cy'))).toEqual({ program: null, skills: [BC_CHAIN, RW_WORDS] });
    expect(kept(three, fakeLearner(index))).toEqual(three);
  });

  it('is everything when nothing of it is left', () => {
    expect(kept(three, off('cy', 'bc', 'sat-rw'))).toEqual(EVERYTHING);
    expect(kept(reading, off('sat-rw'))).toEqual(EVERYTHING);
    expect(kept({ program: null, skills: ['cy-9-9'] }, fakeLearner(index))).toEqual(EVERYTHING);
  });

  it('is without a skill whose last question is gone', () => {
    const bank = { ...index, pools: { ...index.pools, [CY]: [] } };
    expect(kept(three, fakeLearner(bank), bank)).toEqual({ program: null, skills: [BC_CHAIN, RW_WORDS] });
  });
});

describe('from the tiles to a choice and back', () => {
  const open = choosable(fakeLearner(index), index);
  const of = (program: string) => open.filter(skill => skill.program === program).map(({ id }) => id);

  it('takes all of a program for the program, and all or none of the skills for everything', () => {
    expect(choiceOf(new Set(of('sat-rw')), open)).toEqual(reading);
    expect(choiceOf(new Set(of('sat-rw').slice(1)), open)).toEqual({ program: null, skills: of('sat-rw').slice(1) });
    expect(choiceOf(new Set([...of('sat-rw'), ...of('cy')]), open).skills).toHaveLength(of('sat-rw').length + of('cy').length);
    expect(choiceOf(new Set(open.map(({ id }) => id)), open)).toEqual(EVERYTHING);
    expect(choiceOf(new Set(), open)).toEqual(EVERYTHING);
  });

  it('keeps the order of the curriculum, however the skills were tapped', () => {
    expect(choiceOf(new Set([RW_WORDS, BC_CHAIN, CY]), open)).toEqual(three);
  });

  it('ticks what a choice holds', () => {
    expect([...chosenSkills(three, open)]).toEqual(three.skills);
    expect([...chosenSkills(reading, open)]).toEqual(of('sat-rw'));
    expect([...chosenSkills(EVERYTHING, open)]).toEqual([]);
  });

  it('offers no skill of a program that is off, and none without a question', () => {
    expect(choosable(off('cy', 'bc', 'sat-math'), index).map(({ program }) => program)).toEqual(of('sat-rw').map(() => 'sat-rw'));
    expect(open.map(({ id }) => id)).not.toContain('cy-1-3');
  });
});

it('says what is practised', () => {
  expect([EVERYTHING, reading, three].map(choice => choiceWords(choice, index))).toEqual(['All skills', 'Reading and Writing', '3 skills']);
  expect(choiceWords({ program: null, skills: [RW_WORDS] }, index)).toBe('Words in Context');
});
