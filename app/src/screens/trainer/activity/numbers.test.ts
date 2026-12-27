import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { DEVICE, NOW, PHONE } from '../../../testing/trainer-learners';
import { lineWriter } from '../../../testing/trainer-log';
import { foldLearner } from '../../../trainer/model';
import { between, practise, prng, START } from '../../../trainer/simulate/learner';
import { FULL, syntheticIndex } from '../../../trainer/simulate/content';
import type { AnswerEvent, Band, Difficulty, Line, TrainerEvent, TrainerIndex } from '../../../trainer/types';
import { readHistory, type Answered } from '../skills/history';
import { changeOf, middleOf, numbersOf, periodsOf, shareOf, sortRows, TEST_SECONDS, windowStart, type Count, type Numbers, type Row } from './numbers';

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const bank = registry['trainer/index'] as TrainerIndex;
const DAY = 86_400_000, TODAY = Math.floor(NOW / DAY);
const home = process.env.TZ;
beforeAll(() => { process.env.TZ = 'UTC'; });
afterAll(() => { if (home === undefined) delete process.env.TZ; else process.env.TZ = home; });

// ---- Random logs --------------------------------------------------------------------------------------------------

const SKILLS = ['cy-1-1', 'cy-3-4', 'bc-u3-chain', 'sat-rw-c-01', 'sat-rw-c-03', 'sat-m-a-01'];
const VOID = `${SKILLS[1]}-s03`;
const index: TrainerIndex = { ...bank, voids: [{ id: VOID, revs: [1] }, { id: `${SKILLS[4]}-s01`, revs: 'all' }] };

/** Two devices, few questions so that many come back, answers given twice in a set, resets, flags, mock evidence, and skills this copy does not know. */
function randomLog(seed: number): Line[] {
  const random = prng(seed), below = (n: number) => Math.floor(random() * n), write = lineWriter();
  const days = [1, 2, 7, 15, 40, 56, 57, 130][below(8)], total = 5 + below(140), questions = 2 + below(12);
  const lines: Line[] = [], seqs: Record<string, number> = { [DEVICE]: 0, [PHONE]: 0 };
  const times = Array.from({ length: total }, () => NOW - random() * days * DAY).map(Math.floor).sort((a, b) => a - b);
  const put = (dev: string, event: Parameters<typeof write>[1]) => { lines.push(write(dev, event)); seqs[dev] += 1; };
  for (const [k, t] of times.entries()) {
    const dev = random() < 0.5 ? DEVICE : PHONE, set = String(1 + Math.floor(k / 6)).padStart(32, '0'), what = random();
    const skill = what > 0.97 ? 'cy-9-9' : SKILLS[below(SKILLS.length)], ok = random() < 0.6, d = (['e', 'm', 'h'] as const)[below(3)];
    if (what < 0.03) put(dev, { type: 'reset', t, scope: random() < 0.3 ? 'all' : skill, upto: { [DEVICE]: 1 + below(seqs[DEVICE] + 1), [PHONE]: 1 + below(seqs[PHONE] + 1) } });
    else if (what < 0.06) put(dev, { type: 'flag', t, item: `${skill}-s01`, rev: 1, on: random() < 0.7, reason: 'wrong' });
    else if (what < 0.1) put(dev, { type: 'evidence', t, attempt: 'mock', form: 'mock', question: `q${k}`, skill, d, ok, taken: t });
    else put(dev, {
      type: 'answer', t, set, n: 1 + k % 6, item: `${skill}-s${String(1 + below(questions)).padStart(2, '0')}`, rev: 1 + below(2), skill, d, kind: 'choice',
      given: !ok && random() < 0.2 ? null : 'a', ok, ms: random() < 0.05 ? 300_000 : 5_000 + below(200_000), why: 'weak',
    });
  }
  return lines;
}

// ---- The same numbers a second way: record by record, each asked about on its own ----------------------------------

interface Entry { line: Line; answer: AnswerEvent }
function secondWay(lines: Line[], skills: string[]): Numbers | null {
  const events = lines.map(line => ({ line, event: JSON.parse(line.raw) as TrainerEvent }));
  const records: Entry[] = events.flatMap(({ line, event }) => event.type === 'answer' ? [{ line, answer: event }] : []);
  const order = new Map(records.map((record, k) => [record, k]));
  const earlier = (record: Entry, same: (other: Entry) => boolean) => records.some(other => order.get(other)! < order.get(record)! && same(other));
  const isReset = ({ line, answer }: Entry) => events.some(({ event }) => event.type === 'reset' && (event.scope === 'all' || event.scope === answer.skill) && (event.upto[line.dev] ?? 0) >= line.seq);
  const isVoid = ({ answer }: Entry) => index.voids.some(({ id, revs }) => id === answer.item && (revs === 'all' || revs.includes(answer.rev)));
  const stands = (record: Entry) => skills.includes(record.answer.skill) && !isReset(record) && !isVoid(record);
  const counts = (record: Entry) => stands(record) && !earlier(record, ({ answer }) => answer.item === record.answer.item && answer.set === record.answer.set);
  const day = ({ line }: Entry) => Math.floor(line.t / DAY);

  const counted = records.filter(counts);
  if (!counted.some(record => day(record) > TODAY - 56)) return null;
  const span = Math.min(56, TODAY - Math.min(...counted.map(day)) + 1), half = Math.max(1, Math.trunc(span / 2));
  const inNow = (record: Entry) => TODAY - day(record) < half, inBefore = (record: Entry) => !inNow(record) && TODAY - day(record) < span;
  const inside = (record: Entry) => inNow(record) || inBefore(record);
  const fresh = counted.filter(record => inside(record) && !earlier(record, ({ answer }) => answer.item === record.answer.item));
  const pair = <T>(from: Entry[], work: (part: Entry[]) => T) => ({ now: work(from.filter(inNow)), before: work(from.filter(inBefore)) });
  const count = (part: Entry[]): Count => part.reduce((sum, { answer }) => ({ right: sum.right + Number(answer.ok), total: sum.total + 1 }), { right: 0, total: 0 });
  // As many are below the middle as above it.
  const middle = (part: Entry[]) => {
    const times = part.filter(({ answer }) => answer.given !== null && answer.ms < 300_000).map(({ answer }) => answer.ms);
    if (times.length < 5) return { ms: null, total: times.length };
    const rank = (at: number) => times.find(ms => times.filter(other => other < ms).length <= at && times.filter(other => other <= ms).length > at)!;
    return { total: times.length, ms: (rank(Math.floor((times.length - 1) / 2)) + rank(Math.floor(times.length / 2))) / 2 };
  };
  const program = (skill: string) => index.skills.find(({ id }) => id === skill)!.program;
  const change = (part: Entry[]) => {
    const like = (a: Entry, b: Entry) => a.answer.d === b.answer.d && a.answer.skill === b.answer.skill;
    const alone = (record: Entry) => part.filter(other => like(record, other) && inNow(other)).length >= 5 && part.filter(other => like(record, other) && inBefore(other)).length >= 5;
    const groups: Entry[][] = [];
    for (const record of part) {
      const group = groups.find(([other]) => alone(other) === alone(record) && other.answer.d === record.answer.d
        && (alone(record) ? other.answer.skill === record.answer.skill : program(other.answer.skill) === program(record.answer.skill)));
      if (group) group.push(record); else groups.push([record]);
    }
    const compared = groups.filter(group => group.some(inNow) && group.some(inBefore));
    if (compared.flat().filter(inNow).length < 5 || compared.flat().filter(inBefore).length < 5) return { verdict: 'few', now: 0, before: 0 };
    // Each group weighs as much as its two sides can tell: 1 / (1/a + 1/b).
    const weigh = (group: Entry[]) => 1 / (1 / group.filter(inNow).length + 1 / group.filter(inBefore).length);
    const weights = compared.reduce((sum, group) => sum + weigh(group), 0);
    const share = (side: (record: Entry) => boolean) => compared.reduce((sum, group) => {
      const mine = group.filter(side);
      return sum + weigh(group) * mine.filter(({ answer }) => answer.ok).length / mine.length;
    }, 0) / weights;
    const spread = compared.reduce((sum, group) => {
      const values = group.map(({ answer }) => Number(answer.ok)), mean = values.reduce((a, b) => a + b, 0) / values.length;
      return sum + weigh(group) * values.reduce((a, value) => a + (value - mean) ** 2, 0) / (values.length - 1);
    }, 0);
    const [is, was] = [share(inNow), share(inBefore)], margin = 1.96 * Math.sqrt(spread) / weights;
    const verdict = Math.abs(is - was) > 1e-12 && Math.abs(is - was) >= margin ? is > was ? 'more' : 'fewer' : margin > 0.12 ? 'few' : 'same';
    return { verdict, now: is, before: was };
  };
  const table = index.skills.filter(({ id }) => counted.some(record => inside(record) && record.answer.skill === id)).map(({ id: skill }) => {
    const part = fresh.filter(({ answer }) => answer.skill === skill), at = (d: Difficulty) => part.filter(({ answer }) => answer.d === d).length;
    const most = Math.max(at('e'), at('m'), at('h'));
    return { skill, count: count(part), time: middle(part), level: most ? (['h', 'm', 'e'] as const).find(d => at(d) === most)! : null };
  });
  const kept = counted.filter(record => {
    const times = records.filter(other => order.get(other)! < order.get(record)! && other.answer.skill === record.answer.skill && stands(other)).map(({ line }) => line.t);
    return times.length > 0 && record.line.t - Math.max(...times) >= 7 * DAY;
  });
  return {
    periods: { now: (TODAY - half + 1) * DAY, before: span === 1 ? null : (TODAY - span + 1) * DAY, days: half },
    levels: (['e', 'm', 'h'] as const).map(d => ({ d, ...pair(fresh.filter(({ answer }) => answer.d === d), count) })),
    total: pair(fresh, count), change: change(fresh), again: counted.filter(inNow).length - fresh.filter(inNow).length, kept: pair(kept, count), skills: table,
    times: (['cy', 'bc', 'sat-rw', 'sat-math'] as const).filter(id => fresh.some(({ answer }) => program(answer.skill) === id))
      .map(id => {
        const of = fresh.filter(({ answer }) => program(answer.skill) === id), halves = pair(of, middle);
        // A later period with too few answers is told with the one before it.
        return { program: id, ...halves.now.ms === null ? { now: middle(of), before: { ms: null, total: 0 } } : halves };
      }),
    slow: table.filter(({ skill, time }) => time.ms !== null && Math.round(time.ms / 1000) > TEST_SECONDS[program(skill)])
      .map(({ skill, time: { ms, total } }) => ({ skill, ms: ms!, total, seconds: TEST_SECONDS[program(skill)] })).sort((a, b) => b.ms / b.seconds - a.ms / a.seconds),
  } as Numbers;
}

/** The shares of a comparison are sums in another order, so their last digits may differ. */
const rounded = (numbers: Numbers | null) => JSON.parse(JSON.stringify(numbers, (key, value: unknown) => typeof value === 'number' && !Number.isInteger(value) ? Number(value.toFixed(9)) : value)) as unknown;
const byName = (numbers: Numbers | null) => numbers && { ...numbers, times: [...numbers.times].sort((a, b) => a.program < b.program ? -1 : 1) };

describe('every number of Progress', () => {
  it('is what a second count finds in 1,200 random logs, for all skills, a program and one skill', () => {
    const seen = { verdicts: new Set<string>(), kept: 0, none: 0, slow: 0, compared: 0 };
    for (let seed = 1; seed <= 1200; seed += 1) {
      const lines = randomLog(seed), skills = seed % 3 === 0 ? SKILLS : seed % 3 === 1 ? ['sat-rw-c-01', 'sat-rw-c-03'] : [SKILLS[seed % SKILLS.length]];
      const inside = (skill: string) => skills.includes(skill);
      const whole = numbersOf(readHistory(lines, index), index, inside, NOW), expected = secondWay(lines, skills);
      expect(rounded(byName(whole)), `seed ${seed}`).toEqual(rounded(byName(expected)));
      // Read from eight weeks ago, as Progress does, it is the same.
      expect(numbersOf(readHistory(lines, index, '', windowStart(NOW)), index, inside, NOW), `seed ${seed}, eight weeks`).toEqual(whole);
      if (!whole) { seen.none += 1; continue; }
      seen.verdicts.add(whole.change.verdict);
      seen.kept += whole.kept.now.total + whole.kept.before.total;
      seen.slow += whole.slow.length;
    }
    // The logs do reach what is tested. They are too short for "no clear change", which has a test of its own.
    expect([...seen.verdicts].sort()).toEqual(['few', 'fewer', 'more']);
    expect(Math.min(seen.kept, seen.none, seen.slow)).toBeGreaterThan(10);
  }, 120_000);

  it('gives each skill as many answers as the model counts', () => {
    for (let seed = 1; seed <= 200; seed += 1) {
      const lines = randomLog(seed), { answers } = readHistory(lines, index), state = foldLearner(lines, index);
      for (const skill of SKILLS) expect(answers.filter(answer => answer.skill === skill && answer.counts).length).toBe(state.skills.get(skill)!.n);
    }
  });
});

// ---- The hard cases -----------------------------------------------------------------------------------------------

let made = 0;
const given = (daysAgo: number, ok: boolean, more: { skill?: string; d?: Difficulty; ms?: number; given?: string | null; first?: boolean } = {}): Answered => {
  const { skill = 'sat-rw-c-01', d = 'm', ms = 60_000, first = true } = more, t = NOW - daysAgo * DAY, item = `x-${made += 1}`;
  return { id: item, t, skill, d, ok, first, voided: false, repeated: false, reset: false, counts: true,
    answer: { type: 'answer', item, rev: 1, skill, d, ok, ms, given: more.given === undefined ? 'a' : more.given } as AnswerEvent };
};
const many = (count: number, right: number, daysAgo: number, more = {}) => Array.from({ length: count }, (_, k) => given(daysAgo, k < right, more));
const numbers = (answers: Answered[]) => numbersOf({ answers: [...answers].sort((a, b) => a.t - b.t), sheets: [], sets: new Map(), before: new Map(), older: new Set() }, bank, () => true, NOW)!;
const programs = new Map(bank.skills.map(({ id, program }) => [id, program]));

describe('small numbers', () => {
  it('give no share and no middle time under five answers', () => {
    expect(shareOf({ right: 4, total: 4 })).toBeNull();
    expect(shareOf({ right: 4, total: 5 })).toBe(0.8);
    expect(middleOf(many(4, 4, 1)).ms).toBeNull();
    expect(middleOf(many(5, 4, 1)).ms).toBe(60_000);
  });

  it('are no change: four of five after one of five is too few to tell', () => {
    expect(changeOf({ before: many(5, 1, 40), now: many(5, 4, 1) }, programs).verdict).toBe('few');
    expect(changeOf({ before: many(4, 0, 40), now: many(400, 400, 1) }, programs).verdict).toBe('few');
    expect(changeOf({ before: many(40, 16, 40), now: many(40, 30, 1) }, programs).verdict).toBe('more');
    expect(changeOf({ before: many(40, 30, 40), now: many(40, 16, 1) }, programs).verdict).toBe('fewer');
  });

  it('are no clear change only when there are enough of them', () => {
    expect(changeOf({ before: many(60, 40, 40), now: many(60, 41, 1) }, programs).verdict).toBe('few');
    expect(changeOf({ before: many(200, 134, 40), now: many(200, 137, 1) }, programs).verdict).toBe('same');
    // All right both times: nothing varies.
    expect(changeOf({ before: many(9, 9, 40), now: many(9, 9, 1) }, programs).verdict).toBe('same');
  });
});

describe('like is set against like', () => {
  it('sees that a learner got better whose plain share fell, because the questions got harder', () => {
    const before = [...many(90, 72, 40, { d: 'e' }), ...many(10, 3, 40, { d: 'h' })], now = [...many(10, 10, 1, { d: 'e' }), ...many(90, 54, 1, { d: 'h' })];
    const { total, change } = numbers([...before, ...now]);
    expect(total.now.right / total.now.total).toBeLessThan(total.before.right / total.before.total);
    expect(change.verdict).toBe('more');
  });

  it('does not set an easy question of one program against one of another', () => {
    expect(changeOf({ before: many(40, 8, 40), now: many(40, 36, 1, { skill: 'cy-1-1' }) }, programs).verdict).toBe('few');
  });

  it('leaves out questions that were seen before, also from the time', () => {
    const { total, times } = numbers([...many(10, 5, 0), ...many(10, 10, 0, { first: false, ms: 1000 })]);
    expect(total.now).toEqual({ right: 5, total: 10 });
    expect(times).toEqual([{ program: 'sat-rw', now: { ms: 60_000, total: 10 }, before: { ms: null, total: 0 } }]);
  });
});

describe('the time for a question', () => {
  it('is that of the days before while the new day has too few answers, and is set against them once it has enough', () => {
    // The second day, after many answers on the first: the periods are one day each.
    const first = many(12, 8, 1, { ms: 40_000 });
    expect(numbers(first).times).toEqual([{ program: 'sat-rw', now: { ms: 40_000, total: 12 }, before: { ms: null, total: 0 } }]);
    expect(numbers([...first, ...many(4, 4, 0, { ms: 90_000 })]).times).toEqual([{ program: 'sat-rw', now: { ms: 40_000, total: 16 }, before: { ms: null, total: 0 } }]);
    expect(numbers([...first, ...many(5, 4, 0, { ms: 90_000 })]).times).toEqual([{ program: 'sat-rw', now: { ms: 90_000, total: 5 }, before: { ms: 40_000, total: 12 } }]);
    // Too few in both together: a count, and no time.
    expect(numbers([...many(2, 2, 1), ...many(2, 2, 0)]).times).toEqual([{ program: 'sat-rw', now: { ms: null, total: 4 }, before: { ms: null, total: 0 } }]);
  });

  it('is the middle one, so one long wait moves it little', () => {
    expect(middleOf([10, 20, 30, 40, 290].map(s => given(1, true, { ms: s * 1000 }))).ms).toBe(30_000);
    expect(middleOf([10, 20, 30, 40, 50, 290].map(s => given(1, true, { ms: s * 1000 }))).ms).toBe(35_000);
  });

  it('leaves out "I don’t know" and a question that was left lying', () => {
    const answers = [...many(5, 5, 1), ...many(9, 0, 1, { given: null, ms: 2000 }), ...many(9, 9, 1, { ms: 300_000 })];
    expect(middleOf(answers)).toEqual({ ms: 60_000, total: 5 });
  });

  it('names a skill as slow only over the time of its own test', () => {
    const slow = (skill: string, ms: number) => numbers(many(5, 5, 1, { skill, ms })).slow.map(row => row.skill);
    expect([slow('sat-rw-c-01', 72_000), slow('sat-rw-c-01', 71_000), slow('sat-m-a-01', 72_000), slow('bc-u3-chain', 130_000)]).toEqual([['sat-rw-c-01'], [], [], ['bc-u3-chain']]);
    // What is shown as the same number of seconds is not slower.
    expect([slow('sat-rw-c-01', 71_400), slow('sat-rw-c-01', 71_500)]).toEqual([[], ['sat-rw-c-01']]);
  });
});

describe('the two periods', () => {
  const days = (first: number, longer = false) => {
    const { now, before, days: count } = periodsOf(NOW - first * DAY, NOW, longer);
    return [count, TODAY - now / DAY, before === null ? null : TODAY - before / DAY];
  };
  it('are halves of the time so far, and at most four weeks each', () => {
    expect([0, 1, 6, 13, 55, 300].map(first => days(first))).toEqual([[1, 0, null], [1, 0, 1], [3, 2, 6], [7, 6, 13], [28, 27, 55], [28, 27, 55]]);
    // An answer from before the days that were read stands for a long time.
    expect(days(3, true)).toEqual([28, 27, 55]);
    // A clock that ran ahead on another device.
    expect(days(-2)).toEqual([1, 0, null]);
  });
});

describe('after a break', () => {
  const kept = (...answers: Answered[]) => numbers(answers).kept.now;
  it('an answer counts from seven days on, and only the first one of the skill', () => {
    expect(kept(given(30, true), given(7.001, true), given(0.0005, true), given(0, false))).toEqual({ right: 2, total: 2 });
    expect(kept(given(6.99, true), given(0, true))).toEqual({ right: 0, total: 0 });
    expect(kept(given(7, true, { skill: 'cy-1-1' }), given(0, true))).toEqual({ right: 0, total: 0 });
  });
});

it('sorts the table by any number, with skills that have none last either way', () => {
  const row = (skill: string, right: number, total: number, answers: number, strength: number, band: Band = 'shaky'): Row => ({ skill, answers, band, strength, count: { right, total }, time: { ms: null, total: 0 }, level: null });
  const rows = [row('a', 4, 5, 9, 0.6), row('b', 1, 1, 30, 0.1, 'new'), row('c', 1, 5, 7, 0.4)];
  const order = (...by: [Parameters<typeof sortRows>[1], boolean]) => sortRows(rows, ...by).map(({ skill }) => skill).join('');
  expect([order('share', true), order('share', false), order('strength', true), order('answers', false), order('time', true)]).toEqual(['cab', 'acb', 'cab', 'bac', 'abc']);
});

// ---- Learners who practise through the real picker -----------------------------------------------------------------

describe('better or not, for simulated learners', () => {
  const content = syntheticIndex(({ program }) => program.startsWith('sat') ? FULL[program] : null);
  /** What the page would say after eight weeks of ten minutes a day. `drift` is the change of the chance to be right in a week. */
  async function told(seed: number, drift: number): Promise<string> {
    const step = { e: 0.15, m: 0, h: -0.15 }, days = 56;
    const asked = await practise({
      seed: seed * 7919 + 13, learns: 0, ability: (_skill, random) => between(random, 0.3, 0.8), sets: () => [10],
      chance: (ability, d, day) => Math.min(0.98, Math.max(0.02, ability + step[d] + drift * day / 7)),
    }, content, days);
    const seen = new Set<string>();
    const answers = asked.map(({ t, pick: { skill, item }, d, ok }, k): Answered => {
      const first = !seen.has(item);
      seen.add(item);
      return { id: String(k), t, skill, d, ok, first, voided: false, repeated: false, reset: false, counts: true, answer: { given: 'a', ms: 60_000 } as AnswerEvent };
    });
    return numbersOf({ answers, sheets: [], sets: new Map(), before: new Map(), older: new Set() }, content, () => true, START + (days - 1) * DAY + 3_600_000)!.change.verdict;
  }
  const verdicts = async (drift: number) => {
    const all = await Promise.all(Array.from({ length: 8 }, (_, seed) => told(seed, drift)));
    return (verdict: string) => all.filter(said => said === verdict).length;
  };

  it('tells one who gets better so, one who gets worse that, and one who stays neither', async () => {
    const better = await verdicts(0.05), worse = await verdicts(-0.05), same = await verdicts(0);
    expect([better('more') >= 7, better('fewer')]).toEqual([true, 0]);
    expect([worse('fewer') >= 6, worse('more')]).toEqual([true, 0]);
    expect(same('more') + same('fewer')).toBeLessThanOrEqual(1);
  }, 120_000);
});
