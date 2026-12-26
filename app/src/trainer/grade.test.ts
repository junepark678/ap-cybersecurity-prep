// Marking the three answer kinds (ADR 0010 section 3.3). The items are made up for this test.
import { describe, expect, it } from 'vitest';
import type { TrainerItem } from '../content/generated/trainer';
import { gradeAnswer } from './grade';

type Answer<K> = Extract<TrainerItem['answer'], { kind: K }>;
const status = (answer: TrainerItem['answer'], given: string | null) => gradeAnswer(answer, given).status;
const right = { status: 'right', feedback: null, trap: null };
const unexplained = { status: 'wrong', feedback: null, trap: null };

const numeric = (over: Partial<Answer<'numeric'>> = {}): Answer<'numeric'> =>
  ({ kind: 'numeric', accept: ['3/2'], tolerance: null, entry: 'plain', unit: null, near: [], ...over });
const short = (over: Partial<Answer<'short'>> = {}): Answer<'short'> =>
  ({ kind: 'short', accept: ['deny in tcp 23'], normalize: 'exact', format: 'Four words', keyboard: 'text', near: [], ...over });

describe('choice', () => {
  const option = (id: 'a' | 'b' | 'c' | 'd', correct: boolean, trap?: string) =>
    ({ id, correct, content: [], feedback: `Feedback ${id}`, ...(trap ? { trap } : {}) });
  const answer: Answer<'choice'> =
    { kind: 'choice', order: 'shuffle', options: [option('a', false, 'outer-only'), option('b', true), option('c', false), option('d', false)] };

  it('goes by the option id, with that option\'s feedback and trap', () => {
    expect(gradeAnswer(answer, 'b')).toEqual({ status: 'right', feedback: 'Feedback b', trap: null });
    expect(gradeAnswer(answer, 'a')).toEqual({ status: 'wrong', feedback: 'Feedback a', trap: 'outer-only' });
    expect(() => gradeAnswer(answer, 'e')).toThrow(RangeError);
  });
});

it('counts "I don\'t know" as wrong for every kind', () => {
  for (const answer of [numeric(), numeric({ entry: 'sat' }), short()]) expect(gradeAnswer(answer, null)).toEqual(unexplained);
});

describe('plain numbers', () => {
  it.each(['3/2', '1.5', '1.50', '6/4', '01.5', ' 1.5 '])('accepts %j for 3/2', given => {
    expect(gradeAnswer(numeric(), given)).toEqual(right);
  });
  it('compares exactly, where floating point could not', () => {
    expect(status(numeric({ accept: ['0.3'] }), '3/10')).toBe('right');
    expect(status(numeric({ accept: ['1/3'] }), '.33333333333333')).toBe('wrong');
    expect(status(numeric({ accept: ['0.1000000000000000000001'] }), '0.1')).toBe('wrong');
  });
  it('counts both edges of the tolerance as right', () => {
    const answer = numeric({ accept: ['1.234'], tolerance: '0.001' });
    for (const given of ['1.233', '1.234', '1.235']) expect(status(answer, given), given).toBe('right');
    for (const given of ['1.23299', '1.23501', '-1.234']) expect(status(answer, given), given).toBe('wrong');
    expect(status(numeric({ accept: ['-2/3'], tolerance: '0.001' }), '-0.667')).toBe('right');
  });
  it('reads U+2212 as a minus sign', () => {
    const answer = numeric({ accept: ['-3/2'] });
    for (const given of ['\u22123/2', '\u22121.5', ' \u22121.5 ']) expect(gradeAnswer(answer, given), given).toEqual(right);
    expect(status(numeric(), '\u22121.5')).toBe('wrong');
  });
  it('takes any of several accepted values', () => {
    expect(status(numeric({ accept: ['2', '-2'] }), '-2')).toBe('right');
  });
  it('returns the feedback of a near value, in any form and within the tolerance', () => {
    const answer = numeric({ tolerance: '0.001', near: [{ value: '-3/2', feedback: 'The sign was lost.', trap: 'sign' }] });
    for (const given of ['-3/2', '-1.5', '-1.501'])
      expect(gradeAnswer(answer, given)).toEqual({ status: 'wrong', feedback: 'The sign was lost.', trap: 'sign' });
    expect(gradeAnswer(answer, '2')).toEqual(unexplained);
  });
  it.each(['', '  ', 'x', '1,5', '3/', '3/0', '1.', '1 1/2', '1e3', '+2', '50%', '12345678901234567'])
    ('calls %j not a number, not wrong', given => {
      expect(gradeAnswer(numeric(), given)).toEqual({ status: 'not-a-number' });
    });
  it('reads up to 16 characters', () => {
    expect(status(numeric(), '1.50000000000000')).toBe('right');
  });
});

describe('SAT entries', () => {
  const answer = numeric({ accept: ['2/3'], entry: 'sat', near: [{ value: '3/2', feedback: 'Upside down.' }] });
  it('follows the exam\'s entry rules', () => {
    for (const given of ['2/3', '.6666', '.6667', '0.666']) expect(status(answer, given), given).toBe('right');
    expect(status(answer, '.66')).toBe('wrong');
    expect(gradeAnswer(answer, '1.5')).toEqual({ status: 'wrong', feedback: 'Upside down.', trap: null });
  });
  it.each(['', '1 1/2', '0.66666', ' 2/3', '2,0'])('calls %j not a number', given => {
    expect(status(answer, given)).toBe('not-a-number');
  });
});

// What `setText.formatPlaces`, `formatPlain` and `formatSat` tell the learner to do with a decimal that does not end.
describe('a decimal that does not end', () => {
  const thirds: Partial<Answer<'numeric'>> = { accept: ['2/3'] }, ninths: Partial<Answer<'numeric'>> = { accept: ['200/9'] };
  it('is right in the plain box only as a fraction where the key has no tolerance', () => {
    expect(['2/3', '4/6', '0.667', '0.66666666666667'].map(given => status(numeric(thirds), given))).toEqual(['right', 'right', 'wrong', 'wrong']);
  });
  it('is right there with three places, cut off or rounded, or as a fraction, where it has one of 0.001', () => {
    for (const given of ['0.667', '0.666', '.667', '2/3']) expect(status(numeric({ ...thirds, tolerance: '0.001' }), given), given).toBe('right');
    for (const given of ['22.222', '200/9']) expect(status(numeric({ ...ninths, tolerance: '0.001' }), given), given).toBe('right');
    expect(status(numeric({ ...thirds, tolerance: '0.001' }), '0.67')).toBe('wrong');
  });
  it('is right in the SAT box with all of its characters, or as a fraction', () => {
    for (const given of ['.6667', '.6666', '0.667', '2/3']) expect(status(numeric({ ...thirds, entry: 'sat' }), given), given).toBe('right');
    for (const given of ['22.22', '200/9']) expect(status(numeric({ ...ninths, entry: 'sat' }), given), given).toBe('right');
    expect(status(numeric({ accept: ['-2/3'], entry: 'sat' }), '-.6667')).toBe('right');
    for (const [key, given] of [[thirds, '.667'], [ninths, '22.2']] as const) expect(status(numeric({ ...key, entry: 'sat' }), given), given).toBe('wrong');
  });
});

describe('short answers', () => {
  it.each([
    ['exact', 'deny in tcp 23', 'right'], ['exact', 'Deny in tcp 23', 'wrong'], ['exact', 'deny in tcp  23', 'wrong'],
    ['case', 'DENY IN TCP 23', 'right'], ['case', 'deny in tcp  23', 'wrong'],
    ['space', '  deny   in tcp 23 ', 'right'], ['space', 'Deny in tcp 23', 'wrong'], ['space', 'denyintcp23', 'wrong']
  ] as const)('normalize %s: %j is %s', (normalize, given, expected) => {
    expect(status(short({ normalize }), given)).toBe(expected);
  });
  it.each(['exact', 'case', 'space'] as const)('normalize %s: trims the ends, and records nothing for a blank', normalize => {
    expect(gradeAnswer(short({ normalize }), ' deny in tcp 23 \n')).toEqual(right);
    for (const given of ['', '   ', '\t\n']) expect(gradeAnswer(short({ normalize }), given)).toEqual({ status: 'not-a-number' });
  });
  it('returns the feedback of a near value, matched the same way', () => {
    const answer = short({ normalize: 'space', near: [{ value: 'allow in tcp 23', feedback: 'That rule permits the traffic.', trap: 'wrong-action' }] });
    expect(gradeAnswer(answer, 'allow  in tcp 23')).toEqual({ status: 'wrong', feedback: 'That rule permits the traffic.', trap: 'wrong-action' });
    expect(gradeAnswer(answer, 'allow out tcp 23')).toEqual(unexplained);
    expect(gradeAnswer(answer, 'deny in tcp 23')).toEqual(right);
  });
});
