import { describe, expect, it } from 'vitest';
import type { TrainerSheet } from '../../../trainer/types';
import type { Line } from '../../../trainer/types';
import { shortest } from './piece';
import { todayWords } from './today';

const at = (day: number, hour: number) => new Date(2027, 0, day, hour).getTime();
const line = (type: Line['type'], t: number, ok = true): Line => ({ type, v: 1, id: String(t), dev: 'a', seq: 1, t, raw: JSON.stringify({ type, ok }) });

describe('how today goes', () => {
  it('counts the answers since midnight, of every device, and nothing else', () => {
    const lines = [line('answer', at(14, 23)), line('answer', at(15, 0)), line('answer', at(15, 9), false), line('set_end', at(15, 9)), line('answer', at(15, 10)), line('answer', at(16, 1))];
    expect(todayWords(lines, at(15, 12))).toBe('3 today, 2 right');
  });
  it('names no share while nothing was right', () => {
    expect(todayWords([line('answer', at(15, 9), false)], at(15, 12))).toBe('1 today');
  });
});

describe('what is read of a sheet', () => {
  const words = (length: number) => [{ type: 'paragraph' as const, text: 'x'.repeat(length) }];
  const example = (length: number, level?: 'easy' | 'hard') => ({ level, prompt: words(length), steps: [{ do: words(10), why: 'y' }, { do: words(10), why: 'y' }], answer: words(5) });
  const sheet = (worked: number, ...more: [number, 'easy' | 'hard'][]) =>
    ({ key_idea: words(50), worked: [example(worked)], more: more.map(([length, level]) => example(length, level)) }) as unknown as TrainerSheet;

  it('is the key idea, or the shortest easy example where that fits a screen', () => {
    expect(shortest(sheet(100), 'idea')).toEqual({ idea: words(50) });
    expect(shortest(sheet(300, [200, 'easy'], [90, 'hard']), 'example')).toMatchObject({ example: { prompt: words(200) } });
    expect(shortest(sheet(900, [800, 'easy']), 'example')).toEqual({ idea: words(50) });
  });
});
