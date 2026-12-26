import { asciiJson, parseSegment } from '../trainer/log';
import { DAY } from '../trainer/model';
import type { Difficulty, Line, Program, TrainerEvent, TrainerIndex, TrainerItem } from '../trainer/types';
import { DEVICE, NOW, PHONE } from './trainer-learners';

/** A made-up learner's log, generated from a seed (#535). Nothing in it comes from a real person. */
export interface SyntheticOptions {
  answers: number;
  /** The days before `now` that the answers spread over. */
  days: number;
  seed?: number;
  now?: number;
  /** The questions of the content, so that what the learner gave fits them. Any other skill gets questions of invented ids. */
  items?: readonly TrainerItem[];
  /** How much likelier a right answer gets each week. Below 0 the learner gets worse. */
  drift?: number;
}

const hex = (value: number, digits: number) => value.toString(16).padStart(digits, '0');
/** Mulberry32. The same numbers in every engine. */
function numbers(seed: number): () => number {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let mixed = Math.imul(state ^ (state >>> 15), state | 1);
    mixed ^= mixed + Math.imul(mixed ^ (mixed >>> 7), mixed | 61);
    return ((mixed ^ (mixed >>> 14)) >>> 0) / 4294967296;
  };
}

type Body<E> = E extends unknown ? Omit<E, 'v' | 'id' | 'dev' | 'seq'> : never;

/** Writes records as the log would, counting `seq` for each device. `first` keeps the ids of two writers apart. */
export function lineWriter(first = 1) {
  const seqs = new Map<string, number>();
  let ids = first;
  return (dev: string, event: Body<TrainerEvent>): Line => {
    const seq = (seqs.get(dev) ?? 0) + 1;
    seqs.set(dev, seq);
    const { lines, bad } = parseSegment(`${asciiJson({ v: 1, id: hex(ids++, 32), dev, seq, ...event })}\n`);
    if (bad) throw new Error(`Not a record of the log: ${JSON.stringify(event)}`);
    return lines[0];
  };
}

/** What a learner gives who is right or wrong as `ok` says: an option, a value, or now and then "I don't know". */
export function givenFor(item: TrainerItem, ok: boolean, chance: number): string | null {
  const { answer } = item;
  if (answer.kind === 'choice') {
    if (!ok && chance < 0.1) return null;
    const options = answer.options.filter(({ correct }) => correct === ok);
    return options[Math.floor(chance * options.length)].id;
  }
  if (ok) return answer.accept[0];
  return chance < 0.3 ? null : answer.near[0]?.value ?? '0';
}

/**
 * Sets on most days from two devices, over a year or less. Some skills are strong, some weak and some never met; there
 * are answers from mock exams, sheets, a question answered twice in a set, a reset and a star.
 */
export function syntheticLog(index: TrainerIndex, { answers, days, seed = 535, now = NOW, items = [], drift = 0 }: SyntheticOptions): Line[] {
  const next = numbers(seed), pick = <T>(list: readonly T[]): T => list[Math.floor(next() * list.length)];
  const write = lineWriter();
  const lines: Line[] = [];
  const bySkill = new Map<string, TrainerItem[]>();
  for (const item of items) bySkill.set(item.skill, [...bySkill.get(item.skill) ?? [], item]);
  // One skill in four is never met, unless there are questions for it.
  const met = index.skills.filter(({ id }) => bySkill.has(id) || next() > 0.25);
  const ability = new Map(met.map(({ id }) => [id, 0.25 + 0.72 * next()]));

  lines.push(write(DEVICE, { type: 'device', t: now - days * DAY, name: 'Laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' }));
  lines.push(write(PHONE, { type: 'device', t: now - days * DAY, name: 'Phone', platform: 'android', app: '0.1.0', tz: 'UTC' }));
  const perSet = 8, sets = Math.ceil(answers / perSet);
  let left = answers;
  // The times of the sets: fewer on some weeks, none on some days.
  const starts = Array.from({ length: sets }, () => {
    let day: number;
    do day = Math.floor(next() * days); while (day % 7 === 3 || day % 11 === 5);
    return now - day * DAY - Math.floor(next() * 10 * 3_600_000) - 1_800_000;
  }).sort((a, b) => a - b);
  starts.forEach((start, k) => {
    const dev = next() < 0.6 ? PHONE : DEVICE, set = hex(k + 1, 32);
    let t = start;
    lines.push(write(dev, { type: 'set_start', t, set, mode: 'quick', minutes: 5, program: null, skills: [] }));
    const count = Math.min(perSet, left);
    left -= count;
    let previous: Body<TrainerEvent> | null = null;
    for (let n = 1; n <= count; n++) {
      const ms = 15_000 + Math.floor(next() * 60_000);
      t += ms + 4_000;
      if (previous && k % 40 === 7 && n === count) { lines.push(write(dev, { ...previous, t })); continue; }
      const { id: skill } = pick(met), known = bySkill.get(skill);
      const item = known && pick(known);
      const d: Difficulty = item ? item.difficulty[0] as Difficulty : pick(['e', 'm', 'h'] as const);
      const ok = next() < ability.get(skill)! + drift * (t - now + days * DAY) / (7 * DAY);
      previous = {
        type: 'answer', t, set, n, item: item?.id ?? `${skill}-s${String(1 + Math.floor(next() * 30)).padStart(2, '0')}`, rev: item?.rev ?? 1, skill, d,
        kind: item?.answer.kind ?? 'choice', given: item ? givenFor(item, ok, next()) : pick(['a', 'b', 'c', 'd'] as const), ok, ms, why: 'weak'
      };
      lines.push(write(dev, previous));
    }
    lines.push(write(dev, { type: 'set_end', t: t + 1000, set, reason: 'time', ms: t - start }));
    if (k % 9 === 0) lines.push(write(dev, { type: 'sheet', t: t + 300_000, skill: pick(met).id, rev: 1, ms: 240_000 }));
  });
  if (!met.length) return lines;
  const middle = now - Math.floor(days / 2) * DAY;
  for (let q = 1; q <= 40; q++) lines.push(write(DEVICE, { type: 'evidence', t: middle + q, attempt: 'mock', form: 'mock', question: `q${q}`, skill: pick(met).id, d: 'm', ok: next() < 0.6, taken: middle - DAY }));
  const seen = lines.filter(({ dev, t }) => dev === DEVICE && t < middle);
  lines.push(write(DEVICE, { type: 'reset', t: middle, scope: met[0].id, upto: { [DEVICE]: Math.max(...seen.map(({ seq }) => seq)) } }));
  lines.push(write(DEVICE, { type: 'prefs', t: now - DAY, stars: { [met[1].id]: true, [met[met.length - 1].id]: true } }));
  return lines.sort((a, b) => a.t - b.t || (a.id < b.id ? -1 : 1));
}
