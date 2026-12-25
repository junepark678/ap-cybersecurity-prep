// The goals as changes field by field (ADR 0010 section 3.6, C34).
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { fakePrivateStore } from './fakes';
import { asciiJson, mergeLines, openEventLog, parseSegment } from './log';
import { applyPrefs, defaultPrefs, hasPrefs, joinPrefs, latestPrefs, prefsChange, type NewPrefs } from './prefs';
import { prng } from './simulate/learner';
import type { DeviceLog, Line, Prefs, Program } from './types';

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

/** The goals worked out in another way than the app's: for each field, the value in the last record that names it. */
function expected(lines: readonly Line[]): Prefs {
  const records = lines.filter(({ type }) => type === 'prefs').sort((a, b) => b.t - a.t || (a.id < b.id ? 1 : -1)).map(({ raw }) => JSON.parse(raw) as NewPrefs);
  const last = <T,>(field: (record: NewPrefs) => T | undefined, start: T): T => records.map(field).find(value => value !== undefined) ?? start;
  return {
    programs: Object.fromEntries(PROGRAMS.map(program => [program, {
      on: last(({ programs }) => programs?.[program]?.on, true), exam: last<string | null>(({ programs }) => programs?.[program]?.exam, null)
    }])) as Prefs['programs'],
    minutes: last(({ minutes }) => minutes, 5),
    stars: skills.map(({ id }) => id).filter(id => last(({ stars }) => stars?.[id], false)).sort()
  };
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

  it('come out the same on every device, whatever order the records arrive in and however far a clock is off', async () => {
    const DAY = 86_400_000;
    let written = 0;
    for (let seed = 1; seed <= 40; seed++) {
      const { below, tap } = changes(seed), count = 2 + below(2);
      let now = 1798163441379, opened = 0;
      // One device may run 400 days fast, and one a day slow.
      const off = Array.from({ length: count }, (_, i) => i === 0 && below(2) ? 400 * DAY : i === 1 && below(3) === 0 ? -DAY : 0);
      const stores = off.map(() => fakePrivateStore()), logs: DeviceLog[] = [];
      const open = async (at: number) => {
        const random = prng(seed * 1000 + opened++);
        const hex = (bytes: number) => Array.from({ length: bytes }, () => Math.floor(random() * 256).toString(16).padStart(2, '0')).join('');
        logs[at] = await openEventLog(stores[at], () => now + off[at], hex, async () => ({ name: 'Test laptop', platform: 'linux', app: '0.2.0', tz: 'UTC' }));
      };
      for (let at = 0; at < count; at++) await open(at);
      for (let step = 0; step < 40; step++) {
        now += [1, 1, 1000, 60_000, 3_600_000][below(5)];
        const at = below(count), roll = below(10);
        if (roll < 5) {
          const before = logs[at].lines(), shown = latestPrefs(before), next = tap(shown), change = prefsChange(shown, next);
          if (!change) continue;
          const { t } = await logs[at].append(change);
          written++;
          expect(before.every(seen => seen.type !== 'prefs' || seen.t < t), `seed ${seed}`).toBe(true);
          expect(plain(latestPrefs(logs[at].lines())), `seed ${seed}`).toEqual(plain(next));
        } else if (roll < 9) {
          // Some of the records of another device, in any order and some of them twice.
          const some = logs[below(count)].stored().filter(() => below(3)).map(line => ({ line, key: below(1000) })).sort((a, b) => a.key - b.key).map(({ line }) => line);
          await logs[at].importLines([...some, ...some.slice(0, below(3))]);
        } else await open(at);
      }
      for (let round = 0; round < 2; round++) for (const to of logs) for (const from of logs) await to.importLines(from.stored());
      for (const log of logs) expect(plain(latestPrefs(log.lines())), `seed ${seed}`).toEqual(expected(logs[0].stored()));
    }
    expect(written).toBeGreaterThan(400);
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
