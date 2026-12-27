// The picker's rules (ADR 0010 section 3.9), one at a time.
import { describe, expect, it } from 'vitest';
import { fakeEventLog, fakeLearner } from './fakes';
import { fnv1a } from './hash';
import { DAY, foldLearner } from './model';
import { findItem, nextPick, programsWithQuestions } from './picker';
import { FULL, syntheticIndex, type Supply } from './simulate/content';
import { between, prng } from './simulate/learner';
import type { DoneAnswer, LearnerState, Line, Pick, Program, SetPlan, SkillState, TrainerIndex } from './types';

const NOW = Date.UTC(2027, 1, 1, 12);
const full = syntheticIndex();
const only = (...skills: string[]) => syntheticIndex(skill => skills.includes(skill.id) ? FULL[skill.program] : null);
const supply = (skills: Record<string, Partial<Supply>>) =>
  syntheticIndex(skill => skills[skill.id] ? { hand: 0, templates: 0, levels: [], ...skills[skill.id] } : null);
/** A set id whose rhythm starts at `offset` (rule 3). */
const setAt = (offset: number) => Array.from({ length: 200 }, (_, i) => i.toString(16).padStart(32, '0'))
  .find(set => fnv1a(set) % 10 === offset)!;
const plan = (over: Partial<SetPlan> = {}): SetPlan => ({ set: setAt(0), mode: 'quick', minutes: 5, program: null, skills: [], ...over });
const done = (pick: Pick, ok = true, d: DoneAnswer['d'] = 'm'): DoneAnswer => ({ item: pick.item, skill: pick.skill, d, ok, why: pick.why });
const [A, B, C, D, E] = ['sat-rw-i-01', 'sat-rw-i-02', 'sat-rw-i-03', 'sat-rw-c-01', 'sat-rw-c-02'];
const weak = (strength: number): Partial<SkillState> => ({ n: 3, band: strength < 0.5 ? 'shaky' : 'building', strength, step: 2, dueAt: NOW + 2 * DAY });
const solid: Partial<SkillState> = { n: 4, band: 'solid', strength: 0.9, step: 3, dueAt: NOW + 5 * DAY };
const due = (days: number, step: SkillState['step'] = 2): Partial<SkillState> => ({ n: 4, band: 'solid', strength: 0.9, step, dueAt: NOW - days * DAY });
const ask = (state: LearnerState, index: TrainerIndex, over: Partial<SetPlan> = {}, answered: DoneAnswer[] = []) =>
  nextPick(state, index, plan(over), answered, NOW);
it('offers the programs that have a question in this copy of the app, and each by itself once it has one', () => {
  expect(programsWithQuestions(full)).toEqual(['cy', 'bc', 'sat-rw', 'sat-math']);
  expect(programsWithQuestions(only(A))).toEqual(['sat-rw']);
  expect(programsWithQuestions(only(A, 'cy-1-1'))).toEqual(['cy', 'sat-rw']);
  expect(programsWithQuestions(syntheticIndex(() => null))).toEqual([]);
});

/** Answers up to `length` questions of one set, each as `ok` says. */
function play(state: LearnerState, index: TrainerIndex, length: number, over: Partial<SetPlan> = {}, ok: (i: number) => boolean = () => true) {
  const answered: DoneAnswer[] = [], picks: Pick[] = [];
  while (picks.length < length) {
    const pick = ask(state, index, over, answered);
    if (!pick) break;
    answered.push(done(pick, ok(picks.length), findItem(index, pick.skill, pick.item)!.d));
    picks.push(pick);
  }
  return picks;
}

it('hashes by FNV-1a', () => {
  expect([fnv1a(''), fnv1a('a'), fnv1a('foobar')]).toEqual([0x811c9dc5, 0xe40c292c, 0xbf9cf968]);
});

it('gives the same pick for the same input, and ties go by the set id', () => {
  const state = fakeLearner(full, { [A]: solid });
  expect(ask(state, full)).toEqual(ask(state, full));
  const firsts = new Set(Array.from({ length: 40 }, (_, i) => ask(state, full, { set: i.toString(16).padStart(32, '0') })!.skill.split('-')[0]));
  expect(firsts.size).toBeGreaterThan(1);
});

describe('program', () => {
  const state = fakeLearner(full);
  const share = (recent: Program[], exam: Partial<Record<Program, string>> = {}) => {
    state.recent = recent;
    for (const [program, pref] of Object.entries(state.prefs.programs)) pref.exam = exam[program as Program] ?? null;
    return full.skills.find(skill => skill.id === ask(state, full)!.skill)!.program;
  };
  const recent = (cy: number, bc: number, rw: number, math: number) =>
    ([['cy', cy], ['bc', bc], ['sat-rw', rw], ['sat-math', math]] as const).flatMap(([program, count]) => Array<Program>(count).fill(program));

  it('takes the one furthest below its share of the recent answers', () => {
    expect(share(recent(13, 13, 11, 13))).toBe('sat-rw');
  });
  it('counts a program double from 21 days before its exam through the day, and not after', () => {
    // bc has the most answers, but with double weight its share is 0.4, against 0.2 for the others.
    const history = recent(9, 16, 12, 13);
    for (const date of ['2027-02-01', '2027-02-22']) expect(share(history, { bc: date }), date).toBe('bc');
    for (const date of ['2027-01-31', '2027-02-23']) expect(share(history, { bc: date }), date).toBe('cy');
  });
  it('stays within a named program or skills, also one that is switched off', () => {
    const off = fakeLearner(full);
    off.prefs.programs.cy.on = false;
    expect(ask(off, full, { program: 'cy' })!.skill).toMatch(/^cy-/);
    expect(ask(off, full, { mode: 'skill', skills: ['cy-3-4'] })).toMatchObject({ skill: 'cy-3-4', why: 'chosen' });
    for (const pick of play(off, full, 20)) expect(pick.skill).not.toMatch(/^cy-/);
  });
  it('offers the program that has content when the others have none', () => {
    const index = syntheticIndex(skill => skill.program === 'sat-rw' ? FULL['sat-rw'] : null);
    const picks = play(fakeLearner(index), index, 10);
    expect(picks).toHaveLength(10);
    for (const pick of picks) expect(pick.skill).toMatch(/^sat-rw-/);
  });

  const programOf = (skill: string) => full.skills.find(({ id }) => id === skill)!.program;
  const both = syntheticIndex(skill => skill.program === 'sat-rw' || skill.program === 'bc' ? FULL[skill.program] : null);
  /** A learner with those two alone switched on. */
  const two = () => {
    const learner = fakeLearner(both);
    learner.prefs.programs.cy.on = learner.prefs.programs['sat-math'].on = false;
    return learner;
  };
  /** The programs of `length` questions in sets of four, each answered rightly and counted into the recent ones. */
  const across = (learner: LearnerState, length: number): Program[] => {
    const asked: Program[] = [];
    let answered: DoneAnswer[] = [];
    while (asked.length < length) {
      if (answered.length === 4) answered = [];
      const pick = ask(learner, both, { set: setAt(Math.floor(asked.length / 4) % 10) }, answered)!;
      answered.push(done(pick));
      asked.push(programOf(pick.skill));
      learner.recent = [...learner.recent, asked[asked.length - 1]].slice(-50);
    }
    return asked;
  };
  const thrice = (asked: Program[]) => asked.filter((program, i) => program === asked[i - 1] && program === asked[i - 2]);
  const count = (asked: Program[], program: Program) => asked.filter(seen => seen === program).length;

  it('lets a program new to a long history catch up, never three times in a row', () => {
    const learner = two();
    learner.recent = Array<Program>(50).fill('sat-rw');
    const asked = across(learner, 200);
    expect(asked.slice(0, 6)).toEqual(['bc', 'bc', 'sat-rw', 'bc', 'bc', 'sat-rw']);
    expect(thrice(asked)).toEqual([]);
    expect(Math.abs(count(learner.recent, 'bc') - 25)).toBeLessThanOrEqual(1);
  });
  it('still gives the program that counts double two thirds', () => {
    const learner = two();
    learner.prefs.programs['sat-rw'].exam = '2027-02-10';
    learner.recent = Array<Program>(50).fill('bc');
    const asked = across(learner, 200);
    expect(thrice(asked)).toEqual([]);
    expect([33, 34]).toContain(count(learner.recent, 'sat-rw'));
  });
  it('asks it again at once when the others have nothing to ask', () => {
    const index = syntheticIndex(skill => skill.program === 'bc' ? FULL.bc
      : skill.id === A ? { hand: 1, templates: 0, levels: [] } : null);
    const learner = fakeLearner(index);
    learner.recent = [...Array<Program>(48).fill('sat-rw'), 'bc', 'bc'];
    // Calculus is far below its share, yet the one Reading and Writing question comes first. Then there is no other.
    expect(play(learner, index, 4).map(pick => programOf(pick.skill))).toEqual(['sat-rw', 'bc', 'bc', 'bc']);
  });
});

describe('slot', () => {
  const index = only(A, B, C, D, E);
  const state = fakeLearner(index, { [A]: weak(0.4), [B]: weak(0.6), [C]: due(3), [E]: solid });

  it('follows the rhythm, taking the lowest strength, the most overdue and the first new skill', () => {
    expect(play(state, index, 4).map(({ skill, why }) => [skill, why]))
      .toEqual([[A, 'weak'], [C, 'due'], [D, 'new'], [A, 'weak']]);
  });
  it('starts the rhythm where the set id says, so a short set can begin at any slot', () => {
    const all = fakeLearner(index, { [A]: weak(0.4), [B]: due(3), [E]: solid });
    expect(Array.from({ length: 10 }, (_, offset) => ask(all, index, { set: setAt(offset) })!.why))
      .toEqual(['weak', 'due', 'new', 'weak', 'due', 'new', 'weak', 'due', 'new', 'stretch']);
    expect(play(all, index, 2, { set: setAt(9) }).map(pick => pick.why)).toEqual(['stretch', 'weak']);
  });
  it('gives a new skill three places in ten, so that every skill is met soon, and those places to the weak once all are met', () => {
    const fresh = fakeLearner(index, { [A]: weak(0.4), [B]: due(3), [E]: solid });
    const whys = (state: LearnerState) => Array.from({ length: 10 }, (_, offset) => ask(state, index, { set: setAt(offset) })!.why);
    expect(whys(fresh).filter(why => why === 'new')).toHaveLength(3);
    const met = fakeLearner(index, { [A]: weak(0.4), [B]: due(3), [C]: solid, [D]: solid, [E]: solid });
    expect(whys(met)).toEqual(['weak', 'due', 'weak', 'weak', 'due', 'weak', 'weak', 'due', 'weak', 'stretch']);
  });
  it('lets the other weak skills come first once one has had two questions in the set', () => {
    const scoped = only(A, B, C, D);
    const two = fakeLearner(scoped, { [A]: weak(0.3), [B]: weak(0.6), [C]: solid, [D]: solid });
    // The last two are solid ones, so that only their questions in the set tell the weak ones apart.
    const after = (...skills: string[]) => ask(two, scoped, {}, [...skills, C, D]
      .map((skill, i): DoneAnswer => ({ item: `x${i}`, skill, d: 'm', ok: true, why: 'weak' })))!.skill;
    expect([after(A), after(A, A), after(A, A, B, B), after(A, A, A, B, B), after(A, A, B, B, B)]).toEqual([A, B, A, B, A]);
  });
  it('takes the new skill with the fewest answers', () => {
    const some = fakeLearner(index, { [A]: { n: 2 }, [B]: { n: 1 } });
    expect(ask(some, index, { set: setAt(2) })).toMatchObject({ skill: C, why: 'new' });
  });
  it('takes the solid skill left longest for a stretch', () => {
    const last = (days: number): Partial<SkillState> => ({ ...solid, lastT: NOW - days * DAY });
    const all = fakeLearner(index, { [A]: last(1), [B]: last(9), [C]: last(3), [D]: last(5), [E]: last(2) });
    expect(ask(all, index, { set: setAt(9) })).toMatchObject({ skill: B, why: 'stretch' });
    all.skills.get(B)!.lastT = NOW;
    expect(ask(all, index, { set: setAt(9) })).toMatchObject({ skill: D, why: 'stretch' });
  });
  it('fills an empty slot from weak, due, new and stretch in that order', () => {
    expect(ask(fakeLearner(index, { [A]: solid, [B]: solid, [C]: due(1), [D]: solid }), index)).toMatchObject({ why: 'due' });
    expect(ask(fakeLearner(index, { [A]: solid, [B]: solid, [C]: solid, [D]: solid }), index)).toMatchObject({ skill: E, why: 'new' });
    expect(ask(fakeLearner(index, { [A]: solid, [B]: solid, [C]: solid, [D]: solid, [E]: solid }), index)).toMatchObject({ why: 'stretch' });
  });
  it('ranks the due by how far past their interval they are, one stamped ahead last', () => {
    // Three days past a 3-day step beats five past a 14-day one; step 0 counts as a day.
    const dueOnly = only(A, B);
    const second = (first: Partial<SkillState>, other: Partial<SkillState>) =>
      ask(fakeLearner(dueOnly, { [A]: first, [B]: other }), dueOnly, {}, [{ item: 'x', skill: C, d: 'm', ok: true, why: 'new' }])!.skill;
    expect(second(due(3), due(5, 4))).toBe(A);
    expect(second(due(2, 0), due(3))).toBe(A);
    const ahead: Partial<SkillState> = { ...due(0), dueAt: NOW + 400 * DAY };
    expect(second(ahead, due(1))).toBe(B);
    expect(ask(fakeLearner(dueOnly, { [A]: ahead, [B]: solid }), dueOnly)).toMatchObject({ skill: A, why: 'due' });
  });
  it('puts a starred new skill first', () => {
    const fresh = fakeLearner(index);
    fresh.prefs.stars = [E];
    expect(ask(fresh, index)!.skill).toBe(E);
  });
});

describe('interleave', () => {
  it('does not repeat either of the last two skills', () => {
    const skills = play(fakeLearner(full), full, 30, { program: 'sat-rw' }).map(pick => pick.skill);
    skills.forEach((skill, i) => expect([skills[i - 1], skills[i - 2]]).not.toContain(skill));
  });
  it('gives way when two skills are left, then one', () => {
    const two = only(A, B);
    const skills = play(fakeLearner(two), two, 6).map(pick => pick.skill);
    skills.forEach((skill, i) => { if (i) expect(skill).not.toBe(skills[i - 1]); });
    const one = only(A);
    expect(play(fakeLearner(one), one, 4)).toHaveLength(4);
  });
  it('does not apply to a set of one chosen skill', () => {
    const skills = play(fakeLearner(full), full, 4, { mode: 'skill', skills: [A] }).map(pick => pick.skill);
    expect(skills).toEqual([A, A, A, A]);
  });
});

describe('retry', () => {
  const state = fakeLearner(full, { [A]: weak(0.6) });
  it('brings a missed skill back three questions later, one level easier, as another item, once', () => {
    const picks = play(state, full, 10, { program: 'sat-rw' }, i => i !== 0 && i !== 3);
    expect(picks[3]).toMatchObject({ skill: picks[0].skill, why: 'retry' });
    expect(picks[3].item).not.toBe(picks[0].item);
    expect(findItem(full, picks[3].skill, picks[3].item)!.d).toBe('e');
    expect(picks.filter(pick => pick.why === 'retry')).toHaveLength(1);
  });
  it('is dropped when the skill has no item left', () => {
    const index = supply({ [A]: { hand: 1 }, [B]: { hand: 9 }, [C]: { hand: 9 } });
    const picks = play(fakeLearner(index, { [A]: weak(0.4) }), index, 4, {}, i => i !== 0);
    expect(picks[0].skill).toBe(A);
    expect(picks[3].why).not.toBe('retry');
  });
});

describe('difficulty and item', () => {
  const one = (strength: number, index = only(A), answered: DoneAnswer[] = []) =>
    findItem(index, A, ask(fakeLearner(index, { [A]: weak(strength) }), index, { skills: [A] }, answered)!.item)!.d;
  const miss: DoneAnswer = { item: 'x', skill: A, d: 'm', ok: false, why: 'weak' };

  it('follows the strength, one level down after two misses in the set', () => {
    expect([one(0.49), one(0.5), one(0.75)]).toEqual(['e', 'm', 'h']);
    expect(one(0.6, only(A), [miss, { ...miss, ok: true }])).toBe('m');
    expect(one(0.6, only(A), [miss, miss, { ...miss, ok: true }, { ...miss, ok: true }])).toBe('e');
  });
  it('takes the nearest lower level, then the higher, when one is empty', () => {
    const levels = (...d: ('e' | 'm' | 'h')[]) => supply({ [A]: { templates: 1, levels: d } });
    expect(one(0.6, levels('e', 'h'))).toBe('e');
    expect(one(0.6, levels('h'))).toBe('h');
    expect(one(0.9, levels('e', 'm'))).toBe('m');
  });
  const medium = [1, 2, 3, 4].map(n => `${A}-s0${n}`);
  /** `seen[i]` says how many days ago item `i` was answered, and whether rightly. */
  const chosen = (index: TrainerIndex, items: string[], seen: ([number, boolean] | null)[]) => {
    const state = fakeLearner(index, { [A]: weak(0.6) });
    seen.forEach((entry, i) => { if (entry) state.seen.set(items[i], { t: NOW - entry[0] * DAY, ok: entry[1] }); });
    return items.indexOf(ask(state, index, { skills: [A] })!.item);
  };

  it('takes unseen items first, then the oldest that may come back, then the oldest', () => {
    const index = { ...only(A), pools: { [A]: medium.map(id => ({ id, rev: 1, d: 'm' as const, s: 60 })) } };
    const of = (seen: ([number, boolean] | null)[]) => chosen(index, medium, seen);
    expect(of([[40, true], [40, true], null, [40, true]])).toBe(2);
    expect(of([[29, true], [31, true], [35, true], [2, false]])).toBe(2);
    expect(of([[29, true], [2, false], [3, false], [1, true]])).toBe(2);
    expect(of([[9, true], [2, false], [12, true], [1, true]])).toBe(2);
  });
  it('counts a level with nothing fresh as empty, and keeps to the level asked when none has any', () => {
    const items = [`${A}-s01`, `${A}-s02`, `${A}-s03`]; // easy, medium, hard; medium is asked
    const index = supply({ [A]: { hand: 3 } });
    const of = (...seen: ([number, boolean] | null)[]) => chosen(index, items, seen);
    expect(of(null, [1, true], null)).toBe(0);
    expect(of([1, true], [1, true], null)).toBe(2);
    expect(of([5, true], [1, true], [9, true])).toBe(1);
    expect(of(null, [3, false], null)).toBe(1);
    expect(of(null, [2, false], null)).toBe(0);
    expect(of(null, [30, true], null)).toBe(1);
  });
});

describe('written and template questions', () => {
  const ids = (prefix: string, n: number) => Array.from({ length: n }, (_, i) => `${A}-${prefix}${String(i + 1).padStart(prefix.length > 1 ? 3 : 2, '0')}`);
  // Twelve written questions, two of them drills, and two templates of 40 variants, all of the level asked.
  const written = [...ids('s', 10), ...ids('d', 2)];
  const index: TrainerIndex = {
    ...only(A), pools: {
      [A]: [...written.map(id => ({ id, rev: 1, d: 'm' as const, s: 60 })),
        ...['t1m', 't2m'].map(key => ({ id: `${A}-${key}`, rev: 1, d: 'm' as const, s: 60, n: 40 }))]
    }
  };
  const source = (item: string) => /-(t\d)m-/.exec(item)?.[1] ?? 'written';
  /** Questions of one set on the skill, each in `seen` before the next is chosen, as the fold has it. */
  const sources = (state: LearnerState, length: number, set = setAt(0)) => {
    const answered: DoneAnswer[] = [];
    return Array.from({ length }, (_, i) => {
      const pick = ask(state, index, { set, mode: 'skill', skills: [A] }, answered)!;
      answered.push(done(pick));
      state.seen.set(pick.item, { t: NOW - length + i, ok: true });
      return source(pick.item);
    });
  };
  const learner = (...seen: string[]) => {
    const state = fakeLearner(index, { [A]: weak(0.6) });
    seen.forEach((item, i) => state.seen.set(item, { t: NOW - (seen.length - i) * DAY, ok: true }));
    return state;
  };
  const twice = (list: string[]) => list.filter((from, i) => from !== 'written' && from === list[i - 1]);

  it('begins with a written one, gives them the share of one template, and no template twice in a row', () => {
    for (let offset = 0; offset < 10; offset++) {
      const list = sources(learner(), 30, setAt(offset));
      expect(list[0]).toBe('written');
      expect(['written', 't1', 't2'].map(from => list.filter(one => one === from).length)).toEqual([10, 10, 10]);
      expect(twice(list)).toEqual([]);
    }
  });
  it('asks no template twice in a row, also one that is far behind the rest', () => {
    // A template added to a skill that has been practised: everything else has been met ten times.
    const list = sources(learner(...ids('t1m-', 10), ...written.slice(0, 10)), 12);
    expect(list.filter(from => from === 't2').length).toBeGreaterThanOrEqual(5);
    expect(twice(list)).toEqual([]);
  });
  it('catches up on the written ones of a skill practised on templates', () => {
    expect(sources(learner(...ids('t1m-', 20), ...ids('t2m-', 20)), 12)).toEqual(Array(12).fill('written'));
  });
  it('takes the other template once no written one is unseen, and the same one only when it alone has unseen ones', () => {
    const list = sources(learner(...written), 6);
    expect(list.filter(from => from === 'written')).toEqual([]);
    expect(twice(list)).toEqual([]);
    const state = learner(...written, ...Array.from({ length: 40 }, (_, i) => `${A}-t2m-${String(i + 1).padStart(3, '0')}`));
    expect(sources(state, 3)).toEqual(['t1', 't1', 't1']);
  });
  it('does not keep taking an answer stamped an hour ahead for the latest', () => {
    const state = learner(...written);
    state.seen.set(`${A}-t1m-001`, { t: NOW + 60 * 60_000, ok: true });
    const list = sources(state, 8);
    expect(twice(list)).toEqual([]);
    expect(new Set(list)).toEqual(new Set(['t1', 't2']));
  });
  it('takes an answer the log stamped a few minutes ahead, after a faster device, for the latest', () => {
    for (let offset = 0; offset < 10; offset++) {
      // The other device runs 4 minutes fast. This one stamps its own answer after that one's (ADR 0010 section 3.6).
      const state = learner(...written);
      state.seen.set(`${A}-t1m-001`, { t: NOW + 4 * 60_000, ok: true });
      state.seen.set(`${A}-t2m-001`, { t: NOW + 4 * 60_000 + 1, ok: true });
      expect(sources(state, 1, setAt(offset))).toEqual(['t1']);
    }
  });
  it('chooses the same on two devices that hold the same records in another order', () => {
    const answers = [...ids('t1m-', 5), ...written.slice(0, 3), ...ids('t2m-', 4)];
    const log = fakeEventLog(() => NOW - DAY);
    answers.forEach((item, i) => void log.append({
      type: 'answer', set: 'a'.repeat(32), n: i + 1, item, rev: 1, skill: A, d: 'm', kind: 'choice', given: 'a', ok: true, ms: 1000, why: 'chosen'
    }));
    const lines = log.lines();
    const [one, other] = [lines, [...lines].reverse()].map(held => sources(foldLearner(held, index), 8));
    expect(other).toEqual(one);
  });
});

describe('flagged and voided items', () => {
  const index = supply({ [A]: { hand: 3 }, [B]: { templates: 1, levels: ['m'] } });
  const ofA = [1, 2, 3].map(n => `${A}-s0${n}`);

  it('moves on from a skill with nothing left, and ends only when nothing is left', () => {
    const state = fakeLearner(index);
    for (const item of ofA) state.flagged.add(item);
    expect(ask(state, index)!.skill).toBe(B);
    const voided = { ...index, voids: Array.from({ length: 40 }, (_, i) => ({ id: `${B}-t1m-${String(i + 1).padStart(3, '0')}`, revs: 'all' as const })) };
    expect(ask(state, voided)).toBeNull();
    expect(ask(fakeLearner(index), voided)!.skill).toBe(A);
  });
  it('keeps an item whose void names an earlier revision', () => {
    const at = (revs: number[]) => findItem({ ...index, voids: [{ id: ofA[0], revs }] }, A, ofA[0]);
    expect([at([2])?.rev, at([1])]).toEqual([1, undefined]);
  });
  it('never shows an item twice in a set', () => {
    const items = play(fakeLearner(index), index, 100).map(pick => pick.item);
    expect([items.length, new Set(items).size]).toEqual([43, 43]);
  });
});

describe('placement', () => {
  const groupOf = (skill: string) => full.skills.find(entry => entry.id === skill)!.group;
  const placement = (program: Program): Partial<SetPlan> => ({ mode: 'placement', program });

  it.each(['cy', 'bc', 'sat-rw', 'sat-math'] as const)('asks 12 of %s, one a group in order first and at most three each', program => {
    const picks = play(fakeLearner(full), full, 30, placement(program), i => i % 2 === 0);
    const groups = [...new Set(full.skills.filter(skill => skill.program === program).map(skill => skill.group))];
    expect(picks).toHaveLength(12);
    expect(picks.slice(0, groups.length).map(pick => groupOf(pick.skill))).toEqual(groups);
    for (const group of groups) expect(picks.filter(pick => groupOf(pick.skill) === group).length).toBeLessThanOrEqual(3);
    expect(new Set(picks.map(pick => pick.why))).toEqual(new Set(['placement']));
    expect(new Set(picks.map(pick => pick.skill)).size).toBeGreaterThanOrEqual(groups.length);
  });
  const level = (pick: Pick) => findItem(full, pick.skill, pick.item)!.d;

  const groups = [...new Set(full.skills.filter(skill => skill.program === 'sat-rw').map(skill => skill.group))];
  const rated = (...rates: number[]) => {
    const state = fakeLearner(full);
    groups.forEach((group, i) => state.groupRate.set(group, rates[i]));
    return state;
  };

  it('goes next to the group whose rate is nearest one half', () => {
    expect(groupOf(play(rated(0.9, 0.8, 0.45, 0.2), full, 5, placement('sat-rw'))[4].skill)).toBe(groups[2]);
  });
  it('breaks a tie by curriculum order, and moves the group\'s level with its last answer', () => {
    const state = rated(0.75, 0.25, 0.9, 0.8); // the first two are equally far from 0.5
    const picks = play(state, full, 5, placement('sat-rw'));
    expect(groupOf(picks[4].skill)).toBe(groups[0]);
    expect([level(picks[0]), level(picks[4])]).toEqual(['m', 'h']);
    const wrong = play(state, full, 5, placement('sat-rw'), i => i !== 0);
    expect([level(wrong[0]), level(wrong[4])]).toEqual(['m', 'e']);
  });
  it('counts what the learner did before the set', async () => {
    const log = fakeEventLog(() => NOW);
    const skills = full.skills.filter(skill => skill.program === 'sat-rw');
    // Two right answers in every skill, but in the third group one right and one wrong.
    let n = 0;
    for (const skill of skills) {
      for (const ok of [true, skill.group !== 'sat-rw-e']) {
        await log.append({ type: 'evidence', id: (++n).toString(16).padStart(32, '0'), attempt: 'x', form: 'mock', question: `q${n}`, skill: skill.id, d: 'm', ok, taken: null });
      }
    }
    const picks = play(foldLearner(log.lines(), full), full, 5, placement('sat-rw'));
    expect(groupOf(picks[4].skill)).toBe('sat-rw-e');
  });
  const programOf = (skill: string) => full.skills.find(entry => entry.id === skill)!.program;
  const using = (...on: Program[]) => {
    const state = fakeLearner(full);
    for (const id of ['cy', 'bc', 'sat-rw', 'sat-math'] as const) state.prefs.programs[id] = { on: on.includes(id), exam: null };
    return state;
  };

  it.each([[['sat-rw', 'sat-math']], [['cy', 'bc', 'sat-math']], [['cy', 'bc', 'sat-rw', 'sat-math']]] as [Program[]][])('without a program shares the 12 among those that are on: %j', on => {
    const picks = play(using(...on), full, 30, { mode: 'placement' }, i => i % 2 === 0);
    expect(picks).toHaveLength(12);
    for (const program of on) {
      const units = new Set(full.skills.filter(skill => skill.program === program).map(skill => skill.group)), share = 12 / on.length;
      const asked = picks.filter(pick => programOf(pick.skill) === program).map(pick => groupOf(pick.skill));
      expect(asked).toHaveLength(share);
      expect(new Set(asked).size, 'as many units as it can').toBe(Math.min(share, units.size));
    }
    // One program after the other, so that stopping early leaves none out.
    expect(new Set(picks.slice(0, on.length).map(pick => programOf(pick.skill)))).toEqual(new Set(on));
  });
  it('spreads a share that is too small for every unit over the whole program', () => {
    const units = [...new Set(full.skills.filter(skill => skill.program === 'bc').map(skill => skill.group))];
    const asked = play(using('cy', 'bc', 'sat-rw', 'sat-math'), full, 30, { mode: 'placement' }).filter(pick => programOf(pick.skill) === 'bc').map(pick => units.indexOf(groupOf(pick.skill)));
    expect(asked).toEqual([1, 5, 8]);
  });
  it('gives the share of a program with nothing left to the others', () => {
    const [first] = full.skills.filter(skill => skill.program === 'sat-rw');
    const small = { ...full, pools: Object.fromEntries(Object.entries(full.pools).filter(([skill]) => programOf(skill) !== 'sat-rw' || skill === first.id)) };
    const picks = play(using('sat-rw', 'sat-math'), small, 30, { mode: 'placement' });
    expect(picks.filter(pick => programOf(pick.skill) === 'sat-rw')).toHaveLength(3);
    expect(picks).toHaveLength(12);
  });
  it('asks nothing with no program on', () => {
    expect(ask(using(), full, { mode: 'placement' })).toBeNull();
  });
});

it('picks in under 20 ms with the full index and 100,000 answers folded', () => {
  const random = prng(11);
  const skills = full.skills.map(skill => skill.id);
  const lines: Line[] = Array.from({ length: 100_000 }, (_, i) => {
    const skill = skills[Math.floor(random() * skills.length)];
    const entry = full.pools[skill][Math.floor(random() * full.pools[skill].length)];
    const item = entry.n ? `${entry.id}-${String(1 + Math.floor(random() * entry.n)).padStart(3, '0')}` : entry.id;
    const id = i.toString(16).padStart(32, '0'), t = NOW - (100_000 - i) * 60_000;
    const record = {
      v: 1, id, dev: 'd'.repeat(16), seq: i + 1, t, type: 'answer', set: Math.floor(i / 10).toString(16).padStart(32, '0'),
      n: 1 + i % 10, item, rev: 1, skill, d: entry.d, kind: 'choice', given: 'a', ok: random() < 0.7, ms: 1000, why: 'weak'
    };
    return { id, dev: record.dev, seq: record.seq, t, type: 'answer', v: 1, raw: JSON.stringify(record) };
  });
  const state = foldLearner(lines, full);
  expect(state.seen.size).toBeGreaterThan(14_000);
  const times = Array.from({ length: 100 }, (_, i) => {
    const answered: DoneAnswer[] = Array.from({ length: i % 10 }, (_, n) =>
      ({ item: `x${n}`, skill: skills[Math.floor(between(random, 0, skills.length))], d: 'm', ok: false, why: 'weak' }));
    const start = performance.now();
    nextPick(state, full, plan({ set: i.toString(16).padStart(32, '0') }), answered, NOW);
    return performance.now() - start;
  }).sort((a, b) => a - b);
  console.info(`nextPick over ${lines.length} answers: median ${times[50].toFixed(2)} ms, slowest ${times[99].toFixed(2)} ms`);
  expect(times[50]).toBeLessThan(20);
}, 60_000);

describe('the questions of a dropped pack', () => {
  // A template skill: 40 variants of one level, and so never short of unseen ones.
  const template = supply({ [A]: { templates: 1, levels: ['e'] } });
  const packed = (...ids: string[]): TrainerIndex =>
    ({ ...template, pools: { [A]: [...template.pools[A], ...ids.map(id => ({ id, rev: 1, d: 'e' as const, s: 30 }))] } });
  const items = (index: TrainerIndex, state = fakeLearner(index)) => play(state, index, 4, { skills: [A] }).map(pick => pick.item);

  it('come before the built-in ones while unseen, so a new pack is met in the next set on its skill', () => {
    const index = packed('x-new-001', 'x-new-002');
    // Under any set id, so that it is the rule and not the hash that puts them first.
    for (let offset = 0; offset < 10; offset++)
      expect(play(fakeLearner(index), index, 2, { set: setAt(offset), skills: [A] }).map(pick => pick.item).sort()).toEqual(['x-new-001', 'x-new-002']);
    // Once seen they are spaced like any other.
    const state = fakeLearner(index);
    for (const item of ['x-new-001', 'x-new-002']) state.seen.set(item, { t: NOW - DAY, ok: true });
    expect(items(index, state).filter(item => item.startsWith('x-'))).toEqual([]);
  });
  it('change nothing where there is no pack', () => {
    expect(items(template)).toEqual(['sat-rw-i-01-t1e-011', 'sat-rw-i-01-t1e-010', 'sat-rw-i-01-t1e-013', 'sat-rw-i-01-t1e-012']);
  });
});
