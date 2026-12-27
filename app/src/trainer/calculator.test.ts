import { describe, expect, it } from 'vitest';
import { calculatorFor } from './calculator';
import type { Program, TrainerItem } from './types';

const numeric = (tolerance: string | null) => ({ answer: { kind: 'numeric', accept: ['1.5'], tolerance, entry: 'plain', unit: null, near: [] } }) as unknown as TrainerItem;
const choice = { answer: { kind: 'choice', order: 'fixed', options: [] } } as unknown as TrainerItem;
const short = { answer: { kind: 'short', accept: ['x'], normalize: 'exact', format: '', keyboard: 'text', near: [] } } as unknown as TrainerItem;

describe('which practice questions have the calculator (#719)', () => {
  it('gives it to every question of SAT Math', () => {
    for (const item of [choice, short, numeric(null), numeric('0.001')]) expect(calculatorFor('sat-math', item)).toBe(true);
  });

  it('gives it in Calculus BC only where a rounded decimal is accepted', () => {
    expect(calculatorFor('bc', numeric('0.001'))).toBe(true);
    expect(calculatorFor('bc', numeric('0.5'))).toBe(true);
    for (const item of [choice, short, numeric(null), numeric('0'), numeric('0.000')]) expect(calculatorFor('bc', item)).toBe(false);
  });

  it('never gives it in Cybersecurity or in Reading and Writing', () => {
    for (const program of ['cy', 'sat-rw'] as Program[]) {
      for (const item of [choice, short, numeric(null), numeric('0.001')]) expect(calculatorFor(program, item)).toBe(false);
    }
  });
});
