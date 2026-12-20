import { describe, expect, it } from 'vitest';
import { practiceComposite } from './composite';

const shown = (correct: number, total: number, earned: number, possible: number) =>
  practiceComposite({ correct, total, earned, possible })?.display;

describe('the practice composite: 50% keyed fraction plus 50% rubric fraction', () => {
  it('is 0.0 for nothing right and nothing earned, and 100.0 for everything', () => {
    expect(shown(0, 42, 0, 19)).toBe('0.0');
    expect(shown(42, 42, 19, 19)).toBe('100.0');
  });

  it('weighs each side at half, however many questions or points each has (hand-checked)', () => {
    // All the keyed questions and no rubric points are half of the composite, and the reverse is the other half.
    expect(shown(42, 42, 0, 19)).toBe('50.0');
    expect(shown(0, 42, 19, 19)).toBe('50.0');
    // 21/42 = 1/2 and 10/19: 50 × 0.5 + 50 × 10/19 = 25 + 26.3157… = 51.3157…
    expect(shown(21, 42, 10, 19)).toBe('51.3');
    // 30/42 and 12/19: 35.7142… + 31.5789… = 67.2932…
    expect(shown(30, 42, 12, 19)).toBe('67.3');
    // 1/3 and 1/3 of each side is one third of the composite: 33.333…
    expect(shown(14, 42, 6, 18)).toBe('33.3');
  });

  it('rounds half away from zero at one decimal, from exact counts and never from floating point', () => {
    // Half of 49/200 is 12.25 exactly, which goes up to 12.3. 247/1000 gives 12.35, up to 12.4. 1/1000 gives 0.05, up to 0.1.
    expect(shown(0, 1, 49, 200)).toBe('12.3');
    expect(shown(0, 1, 247, 1000)).toBe('12.4');
    expect(shown(0, 1, 1, 1000)).toBe('0.1');
    // One count below each boundary stays down: 1/1001 gives 0.04995…, and 4899/20000 gives 12.2475.
    expect(shown(0, 1, 1, 1001)).toBe('0.0');
    expect(shown(0, 1, 4899, 20000)).toBe('12.2');
    // The same boundary reached from the keyed side.
    expect(shown(49, 200, 0, 1)).toBe('12.3');
    expect(shown(1, 1000, 0, 1)).toBe('0.1');
    // At the top of the range, with every rubric point earned: 99.95 exactly goes up to 100.0, 99.925 stays at 99.9.
    expect(shown(1998, 2000, 1, 1)).toBe('100.0');
    expect(shown(1997, 2000, 1, 1)).toBe('99.9');
  });

  it('stays exact where doubles cannot: more than 2^53 combined points', () => {
    const big = Number.MAX_SAFE_INTEGER;
    const composite = practiceComposite({ correct: 0, total: 1, earned: big, possible: big })!;
    expect(composite.display).toBe('50.0');
    expect(composite.numerator * 2n).toBe(composite.denominator);
    expect(shown(big - 1, big, big, big)).toBe('100.0');
  });

  it('keeps the exact fraction beside the display', () => {
    const composite = practiceComposite({ correct: 21, total: 42, earned: 10, possible: 19 })!;
    expect(composite.numerator).toBe(21n * 19n + 10n * 42n);
    expect(composite.denominator).toBe(2n * 42n * 19n);
    expect(composite.tenths).toBe(513n);
  });

  it('cannot be worked out from counts that make no sense', () => {
    for (const bad of [
      { correct: 1, total: 0, earned: 0, possible: 5 }, { correct: 0, total: 5, earned: 0, possible: 0 },
      { correct: 6, total: 5, earned: 0, possible: 5 }, { correct: 0, total: 5, earned: 6, possible: 5 },
      { correct: -1, total: 5, earned: 0, possible: 5 }, { correct: 0.5, total: 5, earned: 0, possible: 5 },
      { correct: NaN, total: 5, earned: 0, possible: 5 }, { correct: 0, total: Infinity, earned: 0, possible: 5 },
    ]) expect(practiceComposite(bad)).toBeNull();
  });
});
