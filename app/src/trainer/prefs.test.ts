// The goals as changes field by field (ADR 0010 section 3.6, C34).
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { asciiJson, mergeLines, parseSegment } from './log';
import { applyPrefs, defaultPrefs, hasPrefs, joinPrefs, latestPrefs, prefsChange, type NewPrefs } from './prefs';
import { prng } from './simulate/learner';
import type { Line, Prefs, Program } from './types';

const PROGRAMS: Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];
const { skills } = JSON.parse(readFileSync(new URL('../../../trainer/skills.json', import.meta.url), 'utf8')) as { skills: { id: string }[] };
const line = (change: NewPrefs, n: number, dev = 'a1a1a1a1a1a1a1a1', t = 1798163441379 + n): Line =>
  parseSegment(`${asciiJson({ v: 1, id: n.toString(16).padStart(32, '0'), dev, seq: n, t, ...change })}\n`).lines[0];
/** The stars in one order: which order the merge gives them says nothing. */
const plain = (prefs: Prefs): Prefs => ({ ...prefs, stars: [...prefs.stars].sort() });

function changes(seed: number) {
  const random = prng(seed), below = (n: number) => Math.floor(random() * n);
  const one = <T,>(list: readonly T[]): T => list[below(list.length)];
  /** The goals after one tap, or after the first page, where several fields are set at once. */
  const tap = (prefs: Prefs): Prefs => {
    const program = one(PROGRAMS), was = prefs.programs[program], skill = one(skills.slice(0, 6)).id;
    const set = (setting: Partial<typeof was>): Prefs => ({ ...prefs, programs: { ...prefs.programs, [program]: { ...was, ...setting } } });
    return [
      () => set({ on: !was.on }), () => set({ exam: one([null, '2027-03-13', '2027-05-12']) }), () => ({ ...prefs, minutes: one([5, 10, 20]) }),
      () => ({ ...prefs, stars: prefs.stars.includes(skill) ? prefs.stars.filter(star => star !== skill) : [...prefs.stars, skill] }), () => tap(tap(prefs))
    ][below(5)]();
  };
  return { below, tap };
}

describe('the goals', () => {
  it('are the defaults until a record holds something else', () => {
    expect(latestPrefs([])).toEqual({
      programs: { cy: { on: true, exam: null }, bc: { on: true, exam: null }, 'sat-rw': { on: true, exam: null }, 'sat-math': { on: true, exam: null } }, minutes: 5, stars: []
    });
    expect(hasPrefs([])).toBe(false);
    expect(hasPrefs([line({ type: 'prefs', minutes: 5 }, 1)])).toBe(true);
  });

  it('are written as what changed, and not at all when nothing did', () => {
    const before = applyPrefs(defaultPrefs(), { stars: { 'cy-3-4': true, 'cy-1-1': true } });
    expect(prefsChange(before, applyPrefs(before, {}))).toBeNull();
    expect(prefsChange(before, { ...before, stars: [...before.stars].reverse() })).toBeNull();
    expect(prefsChange(before, { ...before, minutes: 10 })).toEqual({ type: 'prefs', minutes: 10 });
    expect(prefsChange(before, { ...before, stars: ['cy-1-1', 'bc-u3-chain'] })).toEqual({ type: 'prefs', stars: { 'cy-3-4': false, 'bc-u3-chain': true } });
    expect(prefsChange(before, { ...before, programs: { ...before.programs, bc: { on: false, exam: null }, cy: { on: true, exam: '2027-05-12' } } }))
      .toEqual({ type: 'prefs', programs: { cy: { exam: '2027-05-12' }, bc: { on: false } } });
  });

  it('come out as they were chosen, from the changes one by one and from any of them joined', () => {
    for (let seed = 1; seed <= 200; seed++) {
      const { below, tap } = changes(seed);
      let chosen = defaultPrefs(), folded = chosen, joined: NewPrefs[] = [];
      for (let i = 0; i < 12; i++) {
        const next = tap(chosen), change = prefsChange(chosen, next);
        chosen = next;
        if (!change) continue;
        folded = applyPrefs(folded, change);
        const last = joined.pop();
        joined = last && below(2) ? [...joined, joinPrefs(last, change)] : [...joined, ...(last ? [last] : []), change];
      }
      expect(plain(folded), `seed ${seed}`).toEqual(plain(chosen));
      expect(plain(joined.reduce(applyPrefs, defaultPrefs())), `seed ${seed}`).toEqual(plain(chosen));
    }
  });

  it('are the same however the same changes are split over two or three devices and merged', () => {
    for (let seed = 1; seed <= 200; seed++) {
      const { below, tap } = changes(seed), at = 1798163441379;
      let now = defaultPrefs();
      const made = Array.from({ length: 20 }, () => { const change = prefsChange(now, tap(now)); if (change) now = applyPrefs(now, change); return change; }).filter(change => change !== null);
      // Some fall in the same millisecond, where the id decides.
      const stamps = made.map((_, i) => at + Math.floor(i / 2));
      const split = (devices: number): Line[][] => {
        const logs: Line[][] = Array.from({ length: devices }, () => []);
        made.forEach((change, i) => { const of = below(devices); logs[of].push(line(change, i + 1, String(of).repeat(16), stamps[i])); });
        return logs;
      };
      for (const logs of [split(1), split(2), split(3)]) {
        expect(latestPrefs(mergeLines(logs)), `seed ${seed}`).toEqual(now);
        expect(latestPrefs(mergeLines([mergeLines(logs.slice(1)), ...[...logs].reverse()])), `seed ${seed}`).toEqual(now);
      }
    }
  });

  it('keep both of two changes made at the same time on two devices, and the later one of the same field', () => {
    const programs = (cy: { on?: boolean; exam?: string }): NewPrefs => ({ type: 'prefs', programs: { cy } });
    const phone = 'b2b2b2b2b2b2b2b2', at = 1798163441379;
    const prefs = latestPrefs(mergeLines([
      [line(programs({ on: false }), 1, undefined, at), line({ type: 'prefs', minutes: 20, stars: { 'cy-3-4': true } }, 2, undefined, at + 2)],
      [line(programs({ exam: '2027-05-12' }), 3, phone, at), line({ type: 'prefs', minutes: 10, stars: { 'cy-1-1': true } }, 4, phone, at + 1)]
    ]));
    expect(prefs.programs.cy).toEqual({ on: false, exam: '2027-05-12' });
    expect([prefs.minutes, prefs.stars]).toEqual([20, ['cy-1-1', 'cy-3-4']]);
  });

  it('fit into one line with every program and every skill', () => {
    const exam = { on: false, exam: '2027-05-12' };
    const everything: NewPrefs = {
      type: 'prefs', programs: { cy: exam, bc: exam, 'sat-rw': exam, 'sat-math': exam }, minutes: 120, stars: Object.fromEntries(skills.map(({ id }) => [id, false]))
    };
    expect(skills).toHaveLength(128);
    // The longest `seq` and `t` there can be. With them it takes 3327 bytes.
    const raw = asciiJson({ v: 1, id: 'f'.repeat(32), dev: 'f'.repeat(16), seq: Number.MAX_SAFE_INTEGER, t: 8_640_000_000_000_000, ...everything });
    expect(raw.length + 1).toBeLessThan(4096);
    expect(parseSegment(`${raw}\n`)).toMatchObject({ lines: [{ type: 'prefs' }], bad: 0 });
  });
});
