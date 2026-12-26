import { describe, expect, it } from 'vitest';
import { asciiJson, mergeLines, parseSegment } from '../trainer/log';
import type { AnswerEvent, Line, TrainerEvent, TrainerIndex, TrainerPack } from '../trainer/types';
import { buildReport } from './report';

const SKILLS = ['cy-1-1', 'cy-1-2', 'cy-2-1', 'bc-u3-chain', 'bc-u3-implicit', 'sat-m-a-01'];
/** The index names no pack, so none is asked for. */
const pack = async (): Promise<TrainerPack> => { throw new Error('no pack'); };

/** mulberry32. */
function seeded(seed: number) {
  const next = (): number => {
    let x = (seed = (seed + 0x6d2b79f5) | 0);
    x = Math.imul(x ^ (x >>> 15), x | 1);
    x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
  const below = (n: number): number => Math.floor(next() * n);
  return { next, below, hex: (bytes: number): string => Array.from({ length: bytes }, () => below(256).toString(16).padStart(2, '0')).join('') };
}

/** A log of up to `most` records of one to three devices, many of them of one moment, with resets, flags and voided questions. */
function learner(seed: number, most: number): { lines: Line[]; index: TrainerIndex } {
  const { next, below, hex } = seeded(seed);
  const pool = 3 + below(seed % 3 ? 40 : 400);
  const items = Array.from({ length: pool }, (_, i) => ({
    item: `cy-1-1-s${100 + i}`, skill: SKILLS[below(SKILLS.length + 1)] ?? 'cy-9-9', rev: 1 + below(2)
  }));
  const index: TrainerIndex = {
    format: 1, content_version: 'synthetic', packs: [], pools: {}, sheets: [],
    voids: Array.from({ length: below(4) }, () => {
      const { item, rev } = items[below(pool)];
      return next() < 0.5 ? { id: item, revs: 'all' as const } : { id: item, revs: [rev] };
    }),
    skills: SKILLS.map((id, i) => ({
      id, order: i + 1, title: id, group_title: 'Group', source: id, group: id.slice(0, 4),
      program: id.startsWith('cy') ? 'cy' : id.startsWith('bc') ? 'bc' : 'sat-math'
    }))
  };
  const devs = Array.from({ length: 1 + below(3) }, () => hex(8));
  const seqs = new Map<string, number>();
  const wrong = [0.05, 0.3, 0.6, 0.95][below(4)];
  let t = 1798163441379, text = '';
  for (let k = below(most); k > 0; k--) {
    const dev = devs[below(devs.length)];
    const seq = (seqs.get(dev) ?? 0) + 1;
    seqs.set(dev, seq);
    if (next() < 0.6) t += below(3);
    const roll = next();
    const { item, skill, rev } = items[below(pool)];
    const ok = next() >= wrong;
    const body = roll < 0.01
      ? { type: 'reset', scope: next() < 0.5 ? 'all' : SKILLS[below(SKILLS.length)], upto: Object.fromEntries(devs.filter(() => next() < 0.8).map(of => [of, Math.max(1, (seqs.get(of) ?? 1) - below(5))])) }
      : roll < 0.04 ? { type: 'flag', item, rev: 1, reason: 'wrong', on: next() < 0.7 }
        : { type: 'answer', set: hex(16), n: 1, item, rev, skill, d: 'm', kind: 'choice', given: ok ? 'a' : next() < 0.2 ? null : 'c', ok, ms: 1000, why: 'due' };
    text += `${asciiJson({ v: 1, id: hex(16), dev, seq, t, ...body })}\n`;
  }
  const parsed = parseSegment(text);
  expect(parsed.bad).toBe(0);
  return { lines: mergeLines([parsed.lines]), index };
}

/** The plain way: the latest answer to every question of the whole log, then those that are wrong and still count. */
function plainlyMissed(lines: readonly Line[], index: TrainerIndex): unknown[] {
  const known = new Set(index.skills.map(({ id }) => id));
  const voided = new Set(index.voids.flatMap(({ id, revs }) => revs === 'all' ? [id] : revs.map(rev => `${id}@${rev}`)));
  const resets = new Map<string, number>(), flagged = new Set<string>();
  const latest = new Map<string, { line: Line; answer: AnswerEvent }>();
  for (const line of lines) {
    const record = JSON.parse(line.raw) as TrainerEvent;
    if (record.type === 'answer') latest.set(record.item, { line, answer: record });
    else if (record.type === 'flag') flagged[record.on ? 'add' : 'delete'](record.item);
    else if (record.type === 'reset') for (const [dev, seq] of Object.entries(record.upto)) {
      const bound = `${record.scope} ${dev}`;
      resets.set(bound, Math.max(seq, resets.get(bound) ?? 0));
    }
  }
  return [...latest.values()]
    .filter(({ line: { dev, seq }, answer: { item, rev, skill, ok } }) => !ok && known.has(skill) && !voided.has(item) && !voided.has(`${item}@${rev}`)
      && !flagged.has(item) && seq > Math.max(resets.get(`all ${dev}`) ?? 0, resets.get(`${skill} ${dev}`) ?? 0))
    .sort((a, b) => b.line.t - a.line.t || (a.answer.item < b.answer.item ? -1 : 1))
    .slice(0, 50)
    .map(({ line, answer: { item, rev, skill } }) => ({ item, rev, skill, t: line.t, trap: null }));
}

describe('the missed questions of a report', () => {
  it('are those that reading the whole log gives, for 400 random learners', async () => {
    let listed = 0, full = 0;
    for (let seed = 1; seed <= 400; seed++) {
      const { lines, index } = learner(seed, seed % 5 ? 300 : 1500);
      const { missed } = await buildReport(lines, index, pack);
      expect(missed, `seed ${seed}`).toEqual(plainlyMissed(lines, index));
      listed += missed.length ? 1 : 0;
      full += missed.length === 50 ? 1 : 0;
    }
    // The learners do reach both: a list, and one that is cut at fifty.
    expect(listed).toBeGreaterThan(300);
    expect(full).toBeGreaterThan(10);
  });
});
