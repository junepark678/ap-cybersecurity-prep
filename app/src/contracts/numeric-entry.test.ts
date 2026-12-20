import { describe, expect, it } from 'vitest';
import { readRepoJson } from '../testing/plan-fixture';
import { acceptedEntries, strings, type OracleKey } from '../testing/spr-oracle';
import { enterableKey, gradeEntry, keyValue, readEntry } from './numeric-entry';

type Case = [entry: string, expected: string];
interface Group { rule: string; spec: string; key: string | string[]; cases: Case[] }

const fixtures = readRepoJson('tests/fixtures/plans/spr-boundaries.json') as { groups: Group[] };
const verdict = (entry: string, key: string | string[]) => {
  const grade = gradeEntry(entry, key);
  if (grade !== 'invalid') return grade;
  const check = readEntry(entry);
  return check.status === 'invalid' ? `invalid:${check.problem}` : 'invalid';
};

describe('boundary fixtures (tests/fixtures/plans/spr-boundaries.json)', () => {
  it.each(fixtures.groups.map(group => [group.rule, group] as const))('%s', (_rule, group) => {
    expect(group.cases.length).toBeGreaterThan(0);
    const got = group.cases.map(([entry]) => [entry, verdict(entry, group.key)]);
    expect(got).toEqual(group.cases);
  });

  it('covers every format problem and every grade', () => {
    const seen = new Set(fixtures.groups.flatMap(group => group.cases.map(([, expected]) => expected)));
    for (const expected of ['correct', 'incorrect', 'blank', ...['space', 'mixed', 'comma', 'percent', 'symbol', 'minus',
      'unfinished', 'shape', 'zero', 'long'].map(problem => `invalid:${problem}`)]) expect(seen).toContain(expected);
  });
});

describe('the specification\'s own invented examples (responses-and-scoring.md lines 29-36)', () => {
  it.each([
    ['3/8', '3/8', 'correct'],
    ['4.37682', '4.376', 'correct'],
    ['4.37682', '4.377', 'correct'],
    ['4.37682', '4.37', 'incorrect'],
    ['1.5', '1 1/2', 'invalid'],
    ['-12.34', '-12.34', 'correct'],
  ])('key %s, entry %s: %s', (key, entry, expected) => expect(gradeEntry(entry, key)).toBe(expected));
});

describe('the format check a field shows', () => {
  it('counts characters as typed and sets the limit by the first character', () => {
    expect(readEntry('')).toEqual({ status: 'blank', length: 0, limit: 5 });
    expect(readEntry('-')).toEqual({ status: 'invalid', problem: 'unfinished', length: 1, limit: 6 });
    expect(readEntry(' -1')).toMatchObject({ status: 'invalid', problem: 'space', limit: 5 });
    expect(readEntry('3/8')).toMatchObject({ status: 'valid', form: 'fraction', numerator: '3', denominator: '8', length: 3, full: false });
    expect(readEntry('-.6666')).toMatchObject({ status: 'valid', form: 'decimal', negative: true, places: 4, full: true });
    expect(readEntry('12')).toMatchObject({ status: 'valid', form: 'integer', places: 0, full: false });
    // An emoji is one character to the reader, not two UTF-16 units.
    expect(readEntry('1\u{1F600}')).toMatchObject({ status: 'invalid', problem: 'symbol', length: 2 });
  });

  it('never changes the text it reads', () => {
    for (const raw of [' 1/2 ', '0.50', '007', '-0', '2/4']) {
      const before = raw.slice();
      readEntry(raw);
      gradeEntry(raw, '1/2');
      expect(raw).toBe(before);
    }
  });

  it('gives no verdict without a key: the check is the same for every key', () => {
    for (const entry of ['1/2', '0.67', '-3', 'x']) {
      expect(readEntry(entry)).toEqual(readEntry(entry));
      expect(Object.keys(readEntry(entry))).not.toContain('correct');
    }
  });
});

describe('keys', () => {
  it('reads exact values of any length and refuses everything else', () => {
    expect(keyValue('2/4')).toEqual({ n: 2n, d: 4n });
    expect(keyValue('-.25')).toEqual({ n: -25n, d: 100n });
    expect(keyValue('4.37682')).toEqual({ n: 437682n, d: 100000n });
    for (const bad of ['', ' 1', '1 ', '5.', '1/0', '1.5/2', '+1', '1e3', '0x10', 'Infinity', '٣', '1/2/3'])
      expect(keyValue(bad), bad).toBeNull();
  });

  it('accepts a key only when some entry can earn it', () => {
    expect(enterableKey('99999.99')).toBe(true);
    expect(enterableKey('-99999')).toBe(true);
    expect(enterableKey('100000')).toBe(false);
    expect(enterableKey('-200000/2')).toBe(false);
    expect(enterableKey('1/0')).toBe(false);
  });

  it('refuses to grade against a key that is not an exact value', () => {
    expect(() => gradeEntry('1', '1 ')).toThrow(RangeError);
    expect(() => gradeEntry('1', [])).toThrow(RangeError);
  });

  it('does not use floating point: values beyond double precision stay exact', () => {
    // 0.1 + 0.2 is not 0.3 in doubles; these differ only past the 17th significant digit.
    expect(gradeEntry('.3', '0.30000000000000004')).toBe('incorrect');
    expect(gradeEntry('.3', '3/10')).toBe('correct');
    expect(gradeEntry('1/3', '0.33333333333333333')).toBe('incorrect');
    expect(gradeEntry('.3333', '0.33333333333333333')).toBe('correct');
  });
});

// The cross-check: over every string of digits, points and slashes up to five characters, with and without a leading
// minus, the grader accepts exactly what the oracle writes out. The keys cover signs, fractions, terminating and
// repeating decimals, ties, carries, whole numbers, zero and a whole part too long for a decimal place.
const ORACLE_KEYS: [string, OracleKey][] = [
  ['1/2', { num: 1, den: 2 }],
  ['-2/3', { num: -2, den: 3 }],
  ['5/7', { num: 5, den: 7 }],
  ['4.37682', { num: 437682, den: 100000 }],
  ['-12.34', { num: -1234, den: 100 }],
  ['0.4375', { num: 4375, den: 10000 }],
  ['-0.43625', { num: -43625, den: 100000 }],
  ['9.99996', { num: 999996, den: 100000 }],
  ['1234.56', { num: 123456, den: 100 }],
  ['12', { num: 12, den: 1 }],
  ['0', { num: 0, den: 1 }],
  ['1/7000', { num: 1, den: 7000 }],
];
const UNIVERSE = [...strings('0123456789./', 5), ...strings('0123456789./', 5, '-')];

describe('cross-check against an independent oracle', () => {
  it('enumerates a universe of every short entry', () => expect(UNIVERSE.length).toBe(2 * 271_453));

  it.each(ORACLE_KEYS)('key %s', (key, fraction) => {
    const accepted = acceptedEntries(fraction);
    expect(accepted.size).toBeGreaterThan(0);
    const extra: string[] = [];
    const missing: string[] = [];
    for (const entry of UNIVERSE) {
      const correct = gradeEntry(entry, key) === 'correct';
      if (correct && !accepted.has(entry)) extra.push(entry);
      if (!correct && accepted.has(entry)) missing.push(entry);
    }
    expect({ extra, missing }).toEqual({ extra: [], missing: [] });
  });

  it('agrees with examples worked by hand', () => {
    const hand: [OracleKey, string[], string[]][] = [
      [{ num: 2, den: 3 }, ['2/3', '4/6', '02/3', '2/03', '10/15', '20/30', '.6666', '.6667', '0.666', '0.667'],
        ['0.67', '.667', '0.6666', '200/300', '2/3.0']],
      [{ num: -1234, den: 100 }, ['-12.34'], ['-617/50', '12.34', '-12.3']],
      [{ num: 123456, den: 100 }, ['1234', '1235'], ['123', '1234.5', '1234.6']],
    ];
    for (const [key, yes, no] of hand) {
      const accepted = acceptedEntries(key);
      for (const entry of yes) expect(accepted, entry).toContain(entry);
      for (const entry of no) expect(accepted, entry).not.toContain(entry);
    }
  });
});
