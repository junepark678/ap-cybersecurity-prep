// The learner model (ADR 0010 sections 3.6, 3.8 and 4). The learners here are made up, and every expected number in the
// worked examples is the ADR's own, rounded to six places as it prints them.
import { ESLint } from 'eslint';
import { describe, expect, it, vi } from 'vitest';
import { validateTrainerEventShape } from '../content/generated/validators';
import { explain } from './explain';
import { fakeEventLog, fakeLearner } from './fakes';
import { DAY, dueReason, foldLearner, type FoldedState } from './model';
import { defaultPrefs, type PrefsChange } from './prefs';
import type { Difficulty, Line, NewEvent, Skill, TrainerIndex } from './types';

const PC = 'a1a1a1a1a1a1a1a1', PHONE = 'b2b2b2b2b2b2b2b2';
const T0 = Date.UTC(2026, 11, 1);
const S = 'cy-3-4', NEAR = 'cy-3-1', FAR = 'bc-u3-chain';
const skill = (id: string, program: Skill['program'], group: string, order: number): Skill =>
  ({ id, program, group, group_title: group, title: id, order, source: id });
const index: TrainerIndex = {
  format: 1, content_version: '0', packs: [], pools: {}, sheets: [], voids: [],
  skills: [skill(NEAR, 'cy', 'cy-u3', 1), skill(S, 'cy', 'cy-u3', 2), skill(FAR, 'bc', 'bc-u3', 1)]
};

const hex = (n: number) => n.toString(16).padStart(32, '0');
let made = 0;
type Body = NewEvent extends infer E ? E extends unknown ? Omit<E, 'id'> & { id?: string } : never : never;
/** A line as the log writes it, `at` milliseconds after the first day. Every one passes the event schema. */
function line(body: Body, at: number, dev = PC, seq?: number): Line {
  made += 1;
  const record = { v: 1 as const, id: hex(made), dev, seq: seq ?? made, t: T0 + at, ...body };
  expect(validateTrainerEventShape(record), JSON.stringify(record)).toBe(true);
  return { v: 1, id: record.id, dev, seq: record.seq, t: record.t, type: record.type, raw: JSON.stringify(record) };
}
interface Over { skill?: string; item?: string; rev?: number; set?: string; dev?: string; seq?: number; given?: string | null }
function answer(at: number, ok: boolean, d: Difficulty = 'm', over: Over = {}): Line {
  const n = made + 1;
  const { skill: of = S, item = `${of}-s${String(n % 900 + 100)}`, rev = 1, set = hex(n), dev = PC, seq, given = 'a' } = over;
  return line({ type: 'answer', set, n: 1, item, rev, skill: of, d, kind: 'choice', given, ok: given !== null && ok, ms: 1000, why: 'weak' }, at, dev, seq);
}
const evidence = (at: number, ok: boolean, d: Difficulty | null, over: { id?: string; dev?: string; seq?: number; skill?: string; taken?: number | null } = {}): Line =>
  line({ type: 'evidence', id: over.id ?? hex(1_000_000 + made), attempt: 'mock-1', form: 'mock', question: `q${made}`, skill: over.skill ?? S, d, ok, taken: over.taken ?? null },
    at, over.dev, over.seq);
const reset = (scope: string, upto: Record<string, number>, at = 0): Line => line({ type: 'reset', scope, upto }, at, PC, 10_000 + made);

const fold = (lines: readonly Line[], from = index) => foldLearner(lines, from);
const six = (value: number) => Number(value.toFixed(6));
const facts = (state: FoldedState, of = S) => {
  const { n, misses, strength, band, step, dueAt } = state.skills.get(of)!;
  return {
    P: six(state.facts.get(of)!.groupRate), strength: six(strength), band, n, misses, step,
    due: dueAt === null ? null : (dueAt - T0) / DAY
  };
};
/** The `step` after each record in turn. */
const steps = (lines: Line[]) => lines.map((_, i) => fold(lines.slice(0, i + 1)).skills.get(S)!.step);
/** The state as text: what "identical" means. */
const text = (state: FoldedState) => JSON.stringify(state, (_key, value: unknown) =>
  value instanceof Map ? [...value] : value instanceof Set ? [...value] : value);

describe('the twelve worked examples of ADR 0010 section 4', () => {
  const asFour = () => [answer(0, true), answer(DAY, true), answer(4 * DAY, true)];
  const FOUR = { P: 0.774775, strength: 0.898547, band: 'solid', n: 3, misses: 0, step: 3, due: 11 };

  it('1: no records', () => {
    expect(facts(fold([]))).toEqual({ P: 0.5, strength: 0.5, band: 'new', n: 0, misses: 0, step: 0, due: null });
  });
  it('2: one right answer', () => {
    expect(facts(fold([answer(0, true)]))).toEqual({ P: 0.666667, strength: 0.777778, band: 'new', n: 1, misses: 0, step: 1, due: 1 });
  });
  it('3: "I don\'t know" on an easy question', () => {
    expect(facts(fold([answer(0, false, 'e', { given: null })])))
      .toEqual({ P: 0.30303, strength: 0.183655, band: 'new', n: 1, misses: 1, step: 0, due: 0 });
  });
  it('4: right on days 0, 1 and 4', () => {
    const lines = asFour();
    expect(steps(lines)).toEqual([1, 2, 3]);
    expect(facts(fold(lines))).toEqual(FOUR);
  });
  it('5: three right answers within ten minutes move one step', () => {
    const lines = [answer(0, true), answer(5 * 60_000, true), answer(10 * 60_000, true)];
    expect(steps(lines)).toEqual([1, 1, 1]);
    expect(facts(fold(lines))).toEqual({ ...FOUR, step: 1, due: 1 });
  });
  it('6: exactly 90% of the interval counts, a minute less does not', () => {
    const first = answer(0, true);
    const at = (hours: number, minutes: number) => facts(fold([first, answer((hours * 60 + minutes) * 60_000, true)]));
    expect(at(21, 36)).toEqual({ P: 0.736842, strength: 0.861496, band: 'new', n: 2, misses: 0, step: 2, due: 3.9 });
    expect(at(21, 35)).toMatchObject({ step: 1, due: 1 });
  });
  it('7: a miss moves down two steps', () => {
    const lines = [answer(0, true), answer(DAY, true), answer(4 * DAY, true), answer(11 * DAY, true), answer(25 * DAY, false)];
    expect(steps(lines)).toEqual([1, 2, 3, 4, 2]);
    expect(facts(fold(lines))).toEqual({ P: 0.626977, strength: 0.674342, band: 'building', n: 5, misses: 1, step: 2, due: 28 });
  });
  it('8: the difficulty weights a right and a wrong answer', () => {
    const lines = [answer(0, true, 'h'), answer(DAY, false, 'e'), answer(2 * DAY, true)];
    expect(steps(lines)).toEqual([1, 0, 1]);
    expect(facts(fold(lines))).toEqual({ P: 0.581281, strength: 0.614647, band: 'building', n: 3, misses: 1, step: 1, due: 3 });
  });
  it('9: a skill without records starts from its group', () => {
    const state = fold(asFour().map((_, i) => answer([0, 1, 4][i] * DAY, true, 'm', { skill: NEAR })));
    expect(facts(state)).toEqual({ P: 0.774775, strength: 0.774775, band: 'new', n: 0, misses: 0, step: 0, due: null });
    expect(facts(state, FAR)).toMatchObject({ P: 0.5, strength: 0.5 });
  });
  it('10: mock evidence weighs half', () => {
    const lines = [evidence(0, true, 'm'), evidence(0, false, 'h')];
    expect(steps(lines)).toEqual([1, 0]);
    expect(facts(fold(lines))).toEqual({ P: 0.509091, strength: 0.515702, band: 'new', n: 2, misses: 1, step: 0, due: 0 });
  });
  it('11: a record that arrives late takes its place in the order', () => {
    const lines = asFour();
    expect(facts(fold(lines))).toEqual(FOUR);
    const late = answer(2 * DAY, false, 'm', { dev: PHONE, seq: 1 });
    const arrived = [...lines, late];
    expect(steps([lines[0], lines[1], late, lines[2]])).toEqual([1, 2, 0, 1]);
    expect(facts(fold(arrived))).toEqual({ P: 0.636511, strength: 0.691644, band: 'building', n: 4, misses: 1, step: 1, due: 5 });
  });
  it('12: only one of four records counts', () => {
    const covered = answer(0, false, 'm', { item: 'cy-3-4-s01', seq: 5 });
    const voided = answer(0, false, 'm', { item: 'cy-3-4-s02', seq: 7 });
    const set = 'f'.repeat(32);
    const counted = answer(0, true, 'm', { item: 'cy-3-4-s03', seq: 8, set });
    const again = answer(1000, false, 'm', { item: 'cy-3-4-s03', seq: 9, set });
    const state = fold([reset(S, { [PC]: 6 }), covered, voided, counted, again],
      { ...index, voids: [{ id: 'cy-3-4-s02', revs: 'all' }] });
    expect(facts(state)).toEqual({ P: 0.666667, strength: 0.777778, band: 'new', n: 1, misses: 0, step: 1, due: 1 });
  });
});

describe('arrival order', () => {
  /** A few weeks of two devices and a mock, with every record type the model reads. */
  function history(): Line[] {
    const skills = [NEAR, S, FAR];
    const lines: Line[] = [];
    for (let i = 0; i < 300; i += 1) {
      const dev = i % 4 === 0 ? PHONE : PC, of = skills[(i * 7) % 3], set = hex(5000 + Math.floor(i / 10) + (dev === PC ? 0 : 500));
      if (i % 10 === 0) lines.push(line({ type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] }, i * 3_600_000, dev));
      lines.push(answer(i * 3_600_000 + 1, i % 5 !== 0, (['e', 'm', 'h'] as const)[i % 3], { skill: of, item: `${of}-s${10 + (i % 40)}`, set, dev }));
      if (i % 10 === 9 && i < 280) lines.push(line({ type: 'set_end', set, reason: 'done', ms: 1 }, i * 3_600_000 + 2, dev));
      if (i % 41 === 0) lines.push(evidence(i * 3_600_000, i % 2 === 0, 'h', { skill: of, dev }));
      if (i % 53 === 0) lines.push(line({ type: 'flag', item: `${S}-s${10 + (i % 3)}`, rev: 1, reason: 'unclear', on: i % 2 === 0 }, i * 3_600_000, dev));
    }
    // Ties on `t`, which the order breaks by id.
    lines.push(answer(100, true), answer(100, false), reset(NEAR, { [PC]: 40, [PHONE]: 30 }, 5));
    return lines;
  }

  it('does not change the state', () => {
    const lines = history();
    const expected = text(fold(lines));
    expect(text(fold([...lines].reverse()))).toBe(expected);
    for (const stride of [7, 101]) expect(text(fold(lines.map((_, i) => lines[(i * stride) % lines.length])))).toBe(expected);
  });

  it('does not change the state after two logs have taken in each other\'s lines', async () => {
    const event = (i: number): NewEvent => ({
      type: 'answer', set: hex(i), n: 1, item: `${S}-s${10 + i}`, rev: 1, skill: S, d: 'm', kind: 'choice', given: 'a', ok: i % 3 > 0, ms: 1, why: 'due'
    });
    const a = fakeEventLog(() => T0, PC), b = fakeEventLog(() => T0 + 500, PHONE);
    for (let i = 0; i < 12; i += 1) await (i % 2 ? b : a).append(event(i));
    await a.importLines(b.stored());
    await b.importLines(a.stored());
    expect(text(fold(a.lines()))).toBe(text(fold(b.lines())));
    expect(fold(a.lines()).skills.get(S)!.n).toBe(12);
  });

  it('gives the same state when it goes on from the fold of an earlier log', () => {
    const start = (set: string, at: number, dev = PC) => line({ type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] }, at, dev);
    const end = (set: string, at: number, dev = PC) => line({ type: 'set_end', set, reason: 'done', ms: 1 }, at, dev);
    const late = 400 * DAY, item = `${S}-s77`, [one, two, three] = [hex(9001), hex(9002), hex(9003)];
    const twice = answer(late + 33, false);
    const lines = [
      ...history(),
      // A set left open under a later one comes back when that one ends.
      start(one, late), answer(late + 1, true, 'm', { set: one, item }), start(two, late + 2), answer(late + 3, true, 'm', { set: two, item }),
      end(two, late + 4), answer(late + 5, false, 'm', { set: one, item }), end(one, late + 6),
      // An answer to a set that has ended, a start after its answers, and one set started twice and by two devices.
      answer(late + 7, false, 'm', { set: one, item }), answer(late + 8, true, 'm', { set: three }), start(three, late + 9),
      start(three, late + 10, PHONE), answer(late + 11, true, 'h', { set: three, dev: PHONE }), start(three, late + 12), end(three, late + 13, PHONE), start(three, late + 14),
      // A reset reaches back, and to what comes later under a lower `seq`.
      reset(S, { [PC]: made - 3 }, late + 20), answer(late + 21, false, 'm', { seq: 5 }), answer(late + 22, true),
      line({ type: 'prefs', minutes: 10, stars: { [S]: true } }, late + 30), evidence(late + 31, false, 'e'), twice, { ...answer(late + 34, false), id: twice.id }
    ].sort((a, b) => a.t - b.t || (a.id < b.id ? -1 : 1));
    const parse = vi.spyOn(JSON, 'parse');
    let folds = 0, short = 0;
    for (let cut = 0; cut <= lines.length; cut += cut < 300 ? 9 : 1) {
      for (const upto of [cut + 1, cut + 7, lines.length]) {
        // Another index object makes it read the whole log.
        const whole = text(fold(lines.slice(0, upto), { ...index }));
        fold(lines.slice(0, cut));
        parse.mockClear();
        expect(text(fold(lines.slice(0, upto))), `${cut} to ${upto}`).toBe(whole);
        folds += 1;
        if (parse.mock.calls.length <= 7) short += 1;
      }
    }
    parse.mockRestore();
    // One that arrives after those that come later.
    for (const last of lines.filter(({ type }) => type === 'evidence' || type === 'flag')) {
      const others = lines.filter(other => other !== last);
      fold(others);
      expect(text(fold([...others, last]))).toBe(text(fold(lines, { ...index })));
    }
    // The reset, and what is odd above, have some of them read it all.
    expect(short).toBeGreaterThan(folds / 3);
  });

  it('leaves the fold it goes on from as it was, for the next log that goes on from it', () => {
    const start = (set: string, at: number) => line({ type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] }, at);
    const late = 400 * DAY, item = `${S}-s88`, [one, two] = [hex(9101), hex(9102)];
    const lines = [...history(), start(one, late), answer(late + 1, true, 'm', { set: one, item })].sort((a, b) => a.t - b.t || (a.id < b.id ? -1 : 1));
    // Two ways the same log may grow: answers to its open set, a flag, a new set and goals, or one answer.
    const first = [
      answer(late + 10, false, 'm', { set: one }), line({ type: 'flag', item, rev: 1, reason: 'wrong', on: true }, late + 11), start(two, late + 12),
      answer(late + 13, true, 'h', { set: two, skill: FAR }), line({ type: 'prefs', minutes: 9 }, late + 14)
    ];
    const second = [answer(late + 20, true, 'e', { set: one, skill: NEAR })];
    for (const [a, b] of [[first, second], [second, first]]) {
      const whole = text(fold([...lines, ...b], { ...index }));
      fold(lines);
      fold([...lines, ...a]);
      expect(text(fold([...lines, ...b]))).toBe(whole);
    }
  });

  it('takes nothing from one log to the next after an empty one', () => {
    const counted = answer(10, true), wipe = reset('all', { [PC]: counted.seq }, 20);
    fold([], { ...index });
    fold([]);
    expect(fold([counted, wipe]).skills.get(S)!.n).toBe(0);
    expect(fold([counted]).skills.get(S)!.n).toBe(1);
  });

  it('reads the whole log when a set is started whose end it has', () => {
    const set = hex(9201);
    const ended = [answer(1, true), line({ type: 'set_end', set, reason: 'left', ms: 1 }, 2)];
    fold(ended, { ...index });
    fold(ended);
    expect(fold([...ended, line({ type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] }, 3)]).openSets.size).toBe(0);
  });

  it('keeps nothing that the holder of a state can write to', () => {
    const set = hex(9301), late = 400 * DAY;
    const lines = [...history(), line({ type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] }, late), answer(late + 1, true, 'm', { set })]
      .sort((a, b) => a.t - b.t || (a.id < b.id ? -1 : 1));
    const more = [...lines, answer(late + 2, false, 'h', { set })];
    const whole = text(fold(more, { ...index }));
    const state = fold(lines);
    state.seen.set(`${S}-s99`, { t: 1, ok: false });
    state.flagged.add(`${S}-s99`);
    state.recent.push('bc');
    state.openSets.get(PC)!.done.push({ item: `${S}-s99`, skill: S, d: 'm', ok: false, why: 'due' });
    expect(text(fold(more))).toBe(whole);
  });
});

describe('what is not counted', () => {
  it('stops counting up to `upto`, per device, whenever the line arrives and whatever the clock said', () => {
    // The reset was made by a device whose clock ran far ahead.
    const all = reset('all', { [PC]: 20, [PHONE]: 3 }, 400 * DAY);
    const lines = [
      answer(0, false, 'm', { seq: 20 }), answer(1, true, 'm', { seq: 21 }),
      answer(2, false, 'm', { dev: PHONE, seq: 3 }), answer(3, true, 'm', { dev: PHONE, seq: 4 }),
      evidence(4, false, 'm', { seq: 19 }), answer(5, false, 'm', { skill: FAR, seq: 2 }),
      // A device the learner had not heard from when pressing Reset.
      answer(6, true, 'm', { dev: 'c3c3c3c3c3c3c3c3', seq: 1 })
    ];
    const state = fold([...lines, all]);
    expect(state.skills.get(S)).toMatchObject({ n: 3, misses: 0 });
    expect(state.skills.get(FAR)).toMatchObject({ n: 0, dueAt: null });
  });

  it('limits a skill reset to its skill', () => {
    const state = fold([answer(0, false, 'm', { seq: 1 }), answer(0, false, 'm', { skill: FAR, seq: 2 }), reset(S, { [PC]: 2 })]);
    expect([state.skills.get(S)!.n, state.skills.get(FAR)!.n]).toEqual([0, 1]);
  });

  it('leaves out a void item at the voided revisions only', () => {
    const voids = [{ id: `${S}-s01`, revs: [1] }, { id: `${S}-s01`, revs: [2] }, { id: `${S}-s02`, revs: 'all' as const }];
    const state = fold([
      answer(0, false, 'm', { item: `${S}-s01`, rev: 1 }), answer(1, false, 'm', { item: `${S}-s01`, rev: 2 }),
      answer(2, true, 'm', { item: `${S}-s01`, rev: 3 }), answer(3, false, 'm', { item: `${S}-s02`, rev: 9 })
    ], { ...index, voids });
    expect(state.skills.get(S)).toMatchObject({ n: 1, misses: 0 });
    expect(state.seen.size).toBe(2);
  });

  it('counts a second answer to an item in one set once, and again in another set', () => {
    const item = `${S}-s01`, one = hex(1), two = hex(2);
    const state = fold([answer(0, true, 'm', { item, set: one }), answer(1, false, 'm', { item, set: one }), answer(2, false, 'm', { item, set: two })]);
    expect(state.skills.get(S)).toMatchObject({ n: 2, misses: 1 });
  });

  it('weighs mock evidence of unknown level as medium, says so, and does not look at when the mock was taken', () => {
    const log = (d: Difficulty | null, taken: number | null) => [true, false, true, false].flatMap((ok, i) => [
      evidence(i * DAY, ok, d, { id: hex(9_000_000 + i), taken }), answer(i * DAY + 1, !ok, 'h', { item: `${S}-s0${i + 1}`, set: hex(8_000_000 + i) })
    ]);
    // The records are the same but for the two fields, so the states may differ only in the level of the last miss.
    const known = fold(log('m', null)), unknown = fold(log(null, T0 - 400 * DAY));
    expect(text(unknown).replace(/"d":null/g, '"d":"m"')).toBe(text(known));
    expect(facts(unknown)).toEqual(facts(known));
    expect(explain(fold([evidence(0, false, null)]), S, T0).lastMiss).toEqual({ t: T0, d: null, mock: true });
  });

  it('counts mock evidence held twice once, as the line that wins the merge', () => {
    const id = hex(77);
    const early = evidence(0, true, 'm', { id, dev: PHONE, seq: 2 }), late = evidence(DAY, true, 'm', { id, dev: PC, seq: 9 });
    for (const lines of [[early, late], [late, early]]) {
      expect(fold(lines).skills.get(S)).toMatchObject({ n: 1, lastT: T0 });
      // The reset goes by the `dev` and `seq` of the line that counts.
      expect(fold([...lines, reset('all', { [PC]: 100 })]).skills.get(S)!.n).toBe(1);
      expect(fold([...lines, reset('all', { [PHONE]: 2 })]).skills.get(S)!.n).toBe(0);
    }
  });

  it('takes a repeated id once, whatever the record type', () => {
    const first = answer(0, true), flag = line({ type: 'flag', item: `${S}-s01`, rev: 1, reason: 'wrong', on: true }, 1);
    // Later lines under the same ids, which the merge would drop.
    const later = { ...answer(DAY, false), id: first.id };
    const off = { ...line({ type: 'flag', item: `${S}-s01`, rev: 1, reason: 'wrong', on: false }, 2), id: flag.id };
    for (const lines of [[first, later, flag, off], [off, flag, later, first]]) {
      const state = fold(lines);
      expect(state.skills.get(S)).toMatchObject({ n: 1, misses: 0 });
      expect(state.recent).toEqual(['cy']);
      expect([...state.flagged]).toEqual([`${S}-s01`]);
    }
  });

  it('counts items the index no longer has, and not skills it does not know', () => {
    const state = fold([answer(0, true, 'm', { item: 'x-gonepack-001' }), answer(1, true, 'm', { skill: 'cy-9-9' }), evidence(2, true, 'm', { skill: 'cy-9-9' })]);
    expect(state.skills.get(S)!.n).toBe(1);
    expect([...state.skills.keys()]).toEqual([NEAR, S, FAR]);
    expect(state.seen.size).toBe(2);
    expect(state.recent).toEqual(['cy']);
  });

  it('ignores record types and versions it does not know', () => {
    const known = answer(0, false);
    const state = fold([
      { ...known, id: hex(1), v: 2, raw: '{"v":2,"type":"answer"}' },
      { ...known, id: hex(2), type: 'note', raw: '{"v":1,"type":"note"}' }
    ]);
    expect(state.skills.get(S)!.n).toBe(0);
    expect(state.seen.size).toBe(0);
  });
});

describe('the rest of the state', () => {
  it('is that of a new learner for an empty log', () => {
    const { facts: _, ...state } = fold([]);
    expect(state).toEqual(fakeLearner(index));
  });

  it('keeps the latest answer to each item, counted or not, and the latest flag', () => {
    const item = `${S}-s01`, flag = (on: boolean, at: number, of = item) => line({ type: 'flag', item: of, rev: 1, reason: 'wrong', on }, at);
    const state = fold([
      answer(5, false, 'm', { item }), answer(1, true, 'm', { item }),
      flag(true, 2), flag(false, 3), flag(false, 2, `${S}-s02`), flag(true, 4, `${S}-s02`)
    ]);
    expect(state.seen.get(item)).toEqual({ t: T0 + 5, ok: false });
    expect([...state.flagged]).toEqual([`${S}-s02`]);
  });

  it('keeps the programs of the last 50 answers, oldest first', () => {
    const lines = Array.from({ length: 60 }, (_, i) => answer(i, true, 'm', { skill: i < 58 ? S : FAR }));
    const { recent } = fold(lines);
    expect(recent).toHaveLength(50);
    expect(recent.slice(-3)).toEqual(['cy', 'bc', 'bc']);
  });

  it('applies the goals field by field, in the order of their stamps', () => {
    const prefs = (at: number, change: PrefsChange, dev = PC) => line({ type: 'prefs', ...change }, at, dev);
    expect(fold([]).prefs).toEqual(defaultPrefs());
    const state = fold([
      prefs(9, { minutes: 10, stars: { [S]: true, [FAR]: false } }), prefs(1, { minutes: 20, programs: { cy: { on: false }, bc: { exam: '2027-05-03' } } }),
      prefs(5, { programs: { cy: { exam: '2027-05-12' }, bc: { on: false } }, stars: { [FAR]: true, [NEAR]: true } }, PHONE)
    ]);
    const { programs } = defaultPrefs();
    expect(state.prefs).toEqual({
      programs: { ...programs, cy: { on: false, exam: '2027-05-12' }, bc: { on: false, exam: '2027-05-03' } }, minutes: 10, stars: [NEAR, S]
    });
    expect(Object.keys(state.prefs)).toEqual(['programs', 'minutes', 'stars']);
  });

  it('finds the latest set of each device that has no end', () => {
    const start = (set: string, at: number, dev: string) =>
      line({ type: 'set_start', set, mode: 'skill', minutes: 10, program: 'cy', skills: [S] }, at, dev);
    const old = hex(1), open = hex(2), ended = hex(3), phone = hex(4), item = `${S}-s01`;
    const state = fold([
      start(old, 0, PC), start(open, 10, PC), start(ended, 20, PC), line({ type: 'set_end', set: ended, reason: 'done', ms: 1 }, 30, PC),
      start(phone, 5, PHONE),
      answer(40, false, 'e', { set: open, item }), answer(50, true, 'm', { set: open, item }), answer(45, true, 'h', { set: phone, dev: PHONE, item })
    ]);
    expect([...state.openSets]).toEqual([
      [PC, { plan: { set: open, mode: 'skill', minutes: 10, program: 'cy', skills: [S] }, done: [{ item, skill: S, d: 'e', ok: false, why: 'weak' }], lastT: T0 + 50 }],
      [PHONE, { plan: { set: phone, mode: 'skill', minutes: 10, program: 'cy', skills: [S] }, done: [{ item, skill: S, d: 'h', ok: true, why: 'weak' }], lastT: T0 + 45 }]
    ]);
  });

  it('has no open set once every set has ended', () => {
    const set = hex(1);
    const state = fold([
      line({ type: 'set_end', set, reason: 'left', ms: 1 }, 0),
      line({ type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] }, 1)
    ]);
    expect(state.openSets.size).toBe(0);
  });
});

describe('due dates and the facts behind a skill', () => {
  it('makes a skill due now when its last answer is dated more than a day ahead', () => {
    const state = fold([answer(0, true), answer(DAY, true)]);
    const found = state.skills.get(S)!;
    // Step 2, taken on day 1 and due on day 4.
    expect([0.9 * DAY, DAY, 3 * DAY, 4 * DAY].map(at => dueReason(found, T0 + at))).toEqual([null, null, null, 'schedule']);
    expect(dueReason(found, T0)).toBeNull();
    expect(dueReason(found, T0 - 1)).toBe('clock');
    expect(dueReason(fold([]).skills.get(S)!, T0)).toBeNull();
  });

  it('gives the counts, the last miss, the interval and why it is due', () => {
    const state = fold([answer(0, true), answer(DAY, false, 'h'), evidence(2 * DAY, true, 'e')]);
    expect(explain(state, S, T0 + 3 * DAY)).toEqual({
      ...state.skills.get(S)!, groupRate: state.facts.get(S)!.groupRate,
      lastMiss: { t: T0 + DAY, d: 'h', mock: false }, intervalDays: 1, due: 'schedule'
    });
    expect(explain(state, S, T0 + 3 * DAY)).toMatchObject({ n: 3, misses: 1, step: 1 });
    expect(explain(state, NEAR, T0)).toMatchObject({ n: 0, lastMiss: null, intervalDays: 0, due: null });
    expect(() => explain(state, 'cy-9-9', T0)).toThrow(RangeError);
  });
});

it('folds 100,000 answers without slowing down quadratically', () => {
  const skills = Array.from({ length: 128 }, (_, i) => skill(`cy-${1 + (i >> 3)}-${1 + (i % 8)}`, 'cy', `cy-u${i >> 3}`, i + 1));
  const lines = Array.from({ length: 100_000 }, (_, i): Line => {
    const record = {
      v: 1, id: hex(i + 1), dev: PC, seq: i + 1, t: T0 + i * 60_000, type: 'answer', set: hex(i >> 4), n: (i % 16) + 1,
      item: `${skills[i % 128].id}-s${10 + (i % 90)}`, rev: 1, skill: skills[i % 128].id, d: 'm', kind: 'choice', given: 'b',
      ok: i % 4 > 0, ms: 9000, why: 'due'
    };
    return { v: 1, id: record.id, dev: PC, seq: record.seq, t: record.t, type: 'answer', raw: JSON.stringify(record) };
  });
  const many = { ...index, skills };
  // The best of five: the machine may be busy with other work, which only ever adds time.
  const times = Array.from({ length: 5 }, () => {
    const started = performance.now();
    // Another object each time, so that none goes on from the one before.
    foldLearner(lines, { ...many });
    return performance.now() - started;
  });
  console.log(`fold of 100,000 answers, ms: ${times.map(Math.round).join(', ')}`);
  // The target is 200 ms, which a loaded machine misses. This looser bound still catches a quadratic fold.
  expect(Math.min(...times)).toBeLessThan(1500);
}, 60_000);

it.each([
  'Math.exp(1)', 'Math.pow(2, 3)', 'Math.log(2)', 'Math["log2"](2)', 'const { pow } = Math', '2 ** 3', 'Math.random()',
  'Date.now()', 'new Date()', 'performance.now()', 'a.localeCompare(b)', 'n.toLocaleString()', 's.toLocaleLowerCase()',
  'new Intl.Collator()', 'globalThis.Date.now()', 'Math.sin(1)', 'crypto.randomUUID()'
])('the lint rule keeps %s out of the model and the grader', async code => {
  const eslint = new ESLint();
  for (const file of ['model', 'grade', 'explain']) {
    const [result] = await eslint.lintText(code, { filePath: `src/trainer/${file}.ts` });
    expect(result.fatalErrorCount).toBe(0);
    expect(result.messages.map(message => message.ruleId), file).toEqual(expect.arrayContaining([expect.stringMatching(/^no-restricted-/)]));
  }
}, 30_000);
