import { describe, expect, it } from 'vitest';
import { readRepoJson } from '../testing/plan-fixture';
import { acceptedEntries, strings, type OracleKey } from '../testing/spr-oracle';
import { enterableKey, gradeEntry, keyApproximations, keyValue, readEntry } from './numeric-entry';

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
      'sign', 'unfinished', 'room', 'shape', 'zero', 'long'].map(problem => `invalid:${problem}`)]) expect(seen).toContain(expected);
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

// Astra's round 1 on #451 (R1): rounding at a coarser place than the key leaves, which the entry-based rule accepted
// once a carry lengthened the whole part. Worked by hand from lines 23-25: an exact decimal that fits in any form is
// entered exactly; a longer one is cut off or rounded at the places each written form of the key leaves, and a value
// below one has two forms, ".dddd" and "0.ddd", since the zero before the point is one of the digits that fit.
describe('approximations come from the key, per written form, never from the entry (Astra round 1, R1)', () => {
  it.each([
    // 9.996 fits as written (five characters), so nothing else is accepted.
    ['9.996', '10.00', 'incorrect'], ['9.996', '9.996', 'correct'], ['9.996', '10', 'incorrect'],
    // 99.95 fits as written.
    ['99.95', '100.0', 'incorrect'], ['99.95', '99.95', 'correct'],
    // -999.5 fits as written in six characters with its minus sign.
    ['-999.5', '-1000', 'incorrect'], ['-999.5', '-999.5', 'correct'],
    // 999.51 does not fit; three whole digits leave one place: 999.5 cut off and rounded alike, never 1000.
    ['999.51', '1000', 'incorrect'], ['999.51', '999.5', 'correct'], ['999.51', '999', 'incorrect'],
    // 9.99996 does not fit; one whole digit leaves three places: 9.999 cut off, 10.000 rounded, which is 10.00 as entered.
    ['9.99996', '10.00', 'correct'], ['9.99996', '9.999', 'correct'], ['9.99996', '10', 'correct'], ['9.99996', '9.99', 'incorrect'],
    // 2/3: four places without the zero, three with it; fewer than its own form allows is not accepted.
    ['2/3', '.6666', 'correct'], ['2/3', '.6667', 'correct'], ['2/3', '0.666', 'correct'], ['2/3', '0.667', 'correct'],
    ['2/3', '2/3', 'correct'], ['2/3', '0.66', 'incorrect'], ['2/3', '.666', 'incorrect'], ['2/3', '0.67', 'incorrect'],
    // -2/3: the sign has its own character, so the same places in six characters.
    ['-2/3', '-.6666', 'correct'], ['-2/3', '-.6667', 'correct'], ['-2/3', '-0.666', 'correct'], ['-2/3', '-0.667', 'correct'],
    ['-2/3', '-.666', 'incorrect'], ['-2/3', '-0.67', 'incorrect'], ['-2/3', '.6667', 'incorrect'],
    // 0.4375 fits as .4375, so only exact values are accepted.
    ['0.4375', '.4375', 'correct'], ['0.4375', '7/16', 'correct'], ['0.4375', '0.437', 'incorrect'], ['0.4375', '0.438', 'incorrect'],
    // 0.43759 fits in neither form: .4375 or .4376 without the zero, 0.437 or 0.438 with it.
    ['0.43759', '.4375', 'correct'], ['0.43759', '.4376', 'correct'], ['0.43759', '0.437', 'correct'], ['0.43759', '0.438', 'correct'],
    ['0.43759', '.437', 'incorrect'], ['0.43759', '0.44', 'incorrect'], ['0.43759', '.4377', 'incorrect'],
    // 0.0001 fits as .0001; zero is no approximation of it.
    ['0.0001', '.0001', 'correct'], ['0.0001', '0.000', 'incorrect'], ['0.0001', '-0.000', 'incorrect'],
  ])('key %s, entry %s: %s', (key, entry, expected) => expect(gradeEntry(entry, key)).toBe(expected));

  it('lists the cut-off and rounded values of a key for each written form, or none when it fits', () => {
    const list = (key: string) => keyApproximations(keyValue(key)!)
      .map(({ value: { n, d }, lead }) => `${n}/${d}${lead ? ` ${lead}` : ''}`);
    expect(list('9.996')).toEqual([]);
    expect(list('.4375')).toEqual([]);
    expect(list('0.0001')).toEqual([]);
    expect(list('9.99996')).toEqual(['9999/1000', '10000/1000']);
    expect(list('999.51')).toEqual(['9995/10']);
    expect(list('-2/3')).toEqual(['-6666/10000 bare', '-6667/10000 bare', '-666/1000 zero', '-667/1000 zero']);
    expect(list('1234.56')).toEqual(['1234/1', '1235/1']);
    expect(list('-0.43625')).toEqual(['-4362/10000 bare', '-4363/10000 bare', '-436/1000 zero']);
  });
});

describe('the format check a field shows', () => {
  it('counts characters as typed and sets the limit by the first character', () => {
    expect(readEntry('')).toEqual({ status: 'blank', length: 0, limit: 5 });
    expect(readEntry('-')).toEqual({ status: 'invalid', problem: 'sign', length: 1, limit: 6 });
    expect(readEntry(' -1')).toMatchObject({ status: 'invalid', problem: 'space', limit: 5 });
    expect(readEntry('3/8')).toMatchObject({ status: 'valid', form: 'fraction', numerator: '3', denominator: '8', length: 3 });
    expect(readEntry('-.6666')).toMatchObject({ status: 'valid', form: 'decimal', negative: true, places: 4, lead: 'bare' });
    expect(readEntry('00.67')).toMatchObject({ status: 'valid', form: 'decimal', places: 2, lead: 'zero' });
    expect(readEntry('10.00')).not.toHaveProperty('lead');
    expect(readEntry('12')).toMatchObject({ status: 'valid', form: 'integer', places: 0 });
    // An emoji is one character to the reader, not two UTF-16 units.
    expect(readEntry('1\u{1F600}')).toMatchObject({ status: 'invalid', problem: 'symbol', length: 2 });
  });

  it('tells a start one digit can finish from one with no room left to finish (R3)', () => {
    const problem = (raw: string) => { const check = readEntry(raw); return check.status === 'invalid' ? check.problem : check.status; };
    expect(['-', '3/', '.', '-.', '123.', '-123/', '1234', '-1234'].map(problem))
      .toEqual(['sign', 'unfinished', 'unfinished', 'unfinished', 'unfinished', 'unfinished', 'valid', 'valid']);
    expect(['1234/', '1234.', '-1234/', '-1234.', '0000.'].map(problem)).toEqual(['room', 'room', 'room', 'room', 'room']);
    expect(['12345/', '12345.', '-12345.'].map(problem)).toEqual(['long', 'long', 'long']);
    // A start that one more digit would finish is valid with that digit: nothing reported as unfinished is a dead end.
    for (const raw of ['-', '3/', '.', '-.', '123.', '-123/'])
      expect(readEntry(`${raw}1`).status, raw).toBe('valid');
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

  it('does not use floating point: ties and values beyond double precision stay exact', () => {
    // 1.0005 is 1.000499999... as a double, so rounding it in floating point gives 1.000 alone. Exactly, it is a tie,
    // rounded half away from zero to 1.001.
    expect(gradeEntry('1.001', '1.0005')).toBe('correct');
    expect(gradeEntry('1.000', '1.0005')).toBe('correct');
    expect(gradeEntry('-1.001', '-1.0005')).toBe('correct');
    // Seventeen nines are 1 as a double, which would cut off to 1.0000. Exactly, they cut off to .9999.
    expect(gradeEntry('.9999', '0.99999999999999999')).toBe('correct');
    expect(gradeEntry('1', '0.99999999999999999')).toBe('correct');
    expect(gradeEntry('.9998', '0.99999999999999999')).toBe('incorrect');
    // An exact value is never an approximation of a different one.
    expect(gradeEntry('1/3', '0.33333333333333333')).toBe('incorrect');
    expect(gradeEntry('.3333', '0.33333333333333333')).toBe('correct');
    expect(gradeEntry('.3', '3/10')).toBe('correct');
  });
});

// The cross-check: over every string of digits, points and slashes up to five characters, with and without a leading
// minus, the grader accepts exactly what the oracle writes out. The keys cover signs, fractions, terminating and
// repeating decimals, ties, carries, whole numbers, zero, a whole part too long for a decimal place, exact decimals that
// fit only just (Astra's round 1), values below one in both written forms, a carry from below one, trailing zeros a
// shortened value may drop, a value whose approximation is zero, and a carry past the largest entry.
const ORACLE_KEYS: [string, OracleKey][] = [
  ['1/2', { num: 1, den: 2 }],
  ['2/3', { num: 2, den: 3 }],
  ['0.43759', { num: 43759, den: 100000 }],
  ['0.99996', { num: 99996, den: 100000 }],
  ['0.43009', { num: 43009, den: 100000 }],
  ['9.996', { num: 9996, den: 1000 }],
  ['99.95', { num: 9995, den: 100 }],
  ['-999.5', { num: -9995, den: 10 }],
  ['999.51', { num: 99951, den: 100 }],
  ['99.996', { num: 99996, den: 1000 }],
  ['0.0001', { num: 1, den: 10000 }],
  ['-0.00004', { num: -4, den: 100000 }],
  ['1/32', { num: 1, den: 32 }],
  ['99999.5', { num: 199999, den: 2 }],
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

  // Over half a million grades a key: the timeout gives a loaded machine room beyond the five-second default.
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
  }, 60_000);

  it('agrees with examples worked by hand', () => {
    const hand: [OracleKey, string[], string[]][] = [
      [{ num: 2, den: 3 }, ['2/3', '4/6', '02/3', '2/03', '10/15', '20/30', '.6666', '.6667', '0.666', '0.667'],
        ['0.66', '.666', '0.67', '.667', '00.67', '0.6666', '200/300', '2/3.0']],
      [{ num: -2, den: 3 }, ['-.6666', '-.6667', '-0.666', '-0.667'], ['-.666', '-0.67', '.6667']],
      [{ num: 4375, den: 10000 }, ['.4375', '7/16'], ['0.437', '0.438']],
      [{ num: 43759, den: 100000 }, ['.4375', '.4376', '0.437', '0.438'], ['.437', '0.44']],
      [{ num: -1234, den: 100 }, ['-12.34'], ['-617/50', '12.34', '-12.3']],
      [{ num: 123456, den: 100 }, ['1234', '1235', '01234'], ['123', '1234.5', '1234.6']],
      [{ num: 9996, den: 1000 }, ['9.996'], ['10.00', '10', '9.99']],
      [{ num: 9995, den: 100 }, ['99.95'], ['100.0', '100', '99.9']],
      [{ num: -9995, den: 10 }, ['-999.5'], ['-1000', '-999']],
      [{ num: 99951, den: 100 }, ['999.5'], ['1000', '999', '999.6']],
      [{ num: 999996, den: 100000 }, ['9.999', '10.00', '10.0', '10', '20/2'], ['9.99', '10.01']],
      [{ num: 1, den: 10000 }, ['.0001'], ['0.000', '-0.000', '0']],
      [{ num: -4, den: 100000 }, ['0', '-0', '-.0000', '0.000'], ['-.0001']],
    ];
    for (const [key, yes, no] of hand) {
      const accepted = acceptedEntries(key);
      for (const entry of yes) expect(accepted, entry).toContain(entry);
      for (const entry of no) expect(accepted, entry).not.toContain(entry);
    }
  });
});
