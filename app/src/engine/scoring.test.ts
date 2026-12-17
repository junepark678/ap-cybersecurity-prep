// Scoring against hand-computed totals on the 60-question fixture exam (fx-full).
//
// The fixture's alignment repeats every six questions: n ≡ 1 (mod 6) is unit 1 / skill 1.A,
// 2 is unit 1 / 1.B, 3 is unit 2 / 2.A, 4 is unit 3 / 2.B, 5 is unit 4 / 3.A and 0 is unit 5 / 3.B.
// Scripted answers: questions 1–37 get the key, 38–50 a wrong option, 51–60 stay blank.
// Among 1–37, residue 1 occurs 7 times (1, 7, …, 37) and residues 2–6 occur 6 times each.
//   correct 37, answered 50
//   units: 1 → 7 + 6 = 13 of 20; 2, 3, 4, 5 → 6 of 10 each
//   skills: 1.A 7/10; 1.B, 2.A, 2.B, 3.A, 3.B 6/10 each
//   categories: 1 → 13/20; 2 → 12/20; 3 → 12/20
// FRQ: 14 criteria; the partial case scores the first 9 as 1 and the other 5 as 0.
//   composite = 70·37/60 + 30·9/14 = (70·37·14 + 30·9·60) / 840 = (36260 + 16200) / 840 = 52460 / 840
//             = 62.452380952380952…, shown as 62.45
import { describe, expect, it } from 'vitest';
import { harness, type Harness } from '../testing/engine-harness';
import { composite, criteriaOf, formatPercent } from './scoring';
import type { OptionId } from './types';

const LETTERS: OptionId[] = ['A', 'B', 'C', 'D'];

function scripted(h: Harness, rightUpTo: number, wrongUpTo: number) {
  const key = new Map(h.answers.keys.map((entry) => [entry.number, entry.key]));
  h.toSectionOne();
  for (let n = 1; n <= wrongUpTo; n++) {
    const right = key.get(n)!;
    const option = n <= rightUpTo ? right : LETTERS[(LETTERS.indexOf(right) + 1) % 4];
    h.ok({ type: 'selectOption', question: n, option });
  }
  h.clock.advance(90 * 60_000);
  h.ok({ type: 'tick' });
  h.ok({ type: 'skipBreak' });
  h.clock.advance(60 * 60_000);
  h.ok({ type: 'tick' });
  h.ok({ type: 'openResults', answers: h.answers });
}

function scoreAll(h: Harness, earned: number) {
  for (const [index, criterion] of criteriaOf(h.answers).entries()) {
    h.ok({ type: 'scoreCriterion', criterion: criterion.id, value: index < earned ? 1 : 0 });
  }
}

describe('scoring the fixture exam', () => {
  it('the fixture has 60 questions and 14 criteria', () => {
    const h = harness();
    expect(h.answers.keys).toHaveLength(60);
    expect(criteriaOf(h.answers).map((c) => c.id)).toEqual([
      'A/a-r1', 'A/a-r2', 'B.i/bi-r1', 'B.i/bi-r2', 'B.ii/bii-r1', 'B.ii/bii-r2', 'C/c-r1', 'C/c-r2', 'C/c-r3',
      'D/d-r1', 'D/d-r2', 'D/d-r3', 'E/e-r1', 'E/e-r2'
    ]);
  });

  it('a scripted answer set equals the hand-computed totals and tallies', () => {
    const h = harness();
    scripted(h, 37, 50);
    scoreAll(h, 9);
    const r = h.engine.getState().attempt!.results!;
    expect([r.mcq.correct, r.mcq.answered, r.mcq.total]).toEqual([37, 50, 60]);
    const t = (rows: { key: string; correct: number; total: number }[]) => rows.map((row) => `${row.key} ${row.correct}/${row.total}`);
    expect(t(r.mcq.byUnit)).toEqual(['1 13/20', '2 6/10', '3 6/10', '4 6/10', '5 6/10']);
    expect(t(r.mcq.bySkill)).toEqual(['1.A 7/10', '1.B 6/10', '2.A 6/10', '2.B 6/10', '3.A 6/10', '3.B 6/10']);
    expect(t(r.mcq.bySkillCategory)).toEqual(['1 13/20', '2 12/20', '3 12/20']);
    expect(r.mcq.questions[36]).toMatchObject({ number: 37, correct: true });
    expect(r.mcq.questions[37]).toMatchObject({ number: 38, correct: false });
    expect(r.mcq.questions[59]).toEqual({ number: 60, selected: null, correct: false });
    expect([r.frq.scored, r.frq.earned, r.frq.total, r.frq.complete]).toEqual([14, 9, 14, true]);
    expect(r.composite).toEqual({ numerator: 52460, denominator: 840, percent: 52460 / 840 });
    expect(r.composite!.percent).toBeCloseTo(62.452380952380952, 12);
    expect(formatPercent(r.composite!)).toBe('62.45');
  });

  it('0 of 60 with 0 of 14 is 0', () => {
    const h = harness();
    scripted(h, 0, 60);
    scoreAll(h, 0);
    const r = h.engine.getState().attempt!.results!;
    expect([r.mcq.correct, r.frq.earned]).toEqual([0, 0]);
    expect(r.composite).toEqual({ numerator: 0, denominator: 840, percent: 0 });
    expect(formatPercent(r.composite!)).toBe('0.00');
  });

  it('60 of 60 with 14 of 14 is 100', () => {
    const h = harness();
    scripted(h, 60, 60);
    scoreAll(h, 14);
    const r = h.engine.getState().attempt!.results!;
    expect([r.mcq.correct, r.frq.earned]).toEqual([60, 14]);
    expect(r.composite).toEqual({ numerator: 84000, denominator: 840, percent: 100 });
    expect(formatPercent(r.composite!)).toBe('100.00');
  });

  it('withholds the composite while any criterion is unscored, and keeps unscored distinct from zero', () => {
    const h = harness();
    scripted(h, 37, 50);
    const ids = criteriaOf(h.answers).map((c) => c.id);
    for (const id of ids.slice(0, 13)) h.ok({ type: 'scoreCriterion', criterion: id, value: 0 });
    let r = h.engine.getState().attempt!.results!;
    expect([r.frq.scored, r.frq.complete, r.composite]).toEqual([13, false, null]);
    expect(r.frq.criteria[13].value).toBeNull();
    expect(r.frq.criteria[0].value).toBe(0);
    h.ok({ type: 'scoreCriterion', criterion: ids[13], value: 0 });
    r = h.engine.getState().attempt!.results!;
    expect(r.composite).toEqual({ numerator: 36260, denominator: 840, percent: 36260 / 840 });
    h.ok({ type: 'scoreCriterion', criterion: ids[13], value: null });
    expect(h.engine.getState().attempt!.results!.composite).toBeNull();
    expect(h.engine.snapshot()!.frqScores).not.toHaveProperty(ids[13]);
    expect(h.ok({ type: 'scoreCriterion', criterion: ids[0], value: 0 })).toEqual({ ok: true, changed: false });
    expect(h.seen('scoreChanged')).toHaveLength(15);
  });

  it('self-scores survive leaving results and reopening them', () => {
    const h = harness();
    scripted(h, 37, 50);
    scoreAll(h, 9);
    h.ok({ type: 'exitToHome' });
    const saved = h.last('flushRequired')!.snapshot;
    h.engine.restore(saved);
    expect(h.phase()).toBe('finished');
    expect(h.engine.getState().attempt!.results).toBeNull();
    h.ok({ type: 'openResults', answers: h.answers });
    expect(formatPercent(h.engine.getState().attempt!.results!.composite!)).toBe('62.45');
  });
});

describe('exact arithmetic', () => {
  it('composite keeps the exact fraction', () => {
    expect(composite(1, 3, 1, 3)).toEqual({ numerator: 300, denominator: 9, percent: 300 / 9 });
  });

  it('formatPercent rounds half up from the exact fraction, where a float would round down', () => {
    expect((1.005).toFixed(2)).toBe('1.00'); // the float trap the integer path avoids
    expect(formatPercent({ numerator: 1005, denominator: 1000, percent: 1.005 })).toBe('1.01');
    expect(formatPercent({ numerator: 1, denominator: 3, percent: 1 / 3 })).toBe('0.33');
    expect(formatPercent({ numerator: 2, denominator: 3, percent: 2 / 3 })).toBe('0.67');
    expect(formatPercent({ numerator: 2623, denominator: 42, percent: 2623 / 42 }, 0)).toBe('62');
    expect(formatPercent({ numerator: 2623, denominator: 42, percent: 2623 / 42 }, 4)).toBe('62.4524');
  });
});

describe('Section I answer rules', () => {
  it('DEC-35: selecting a struck option restores and selects it; striking the selected option clears it', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'setEliminated', question: 4, option: 'B', eliminated: true });
    h.ok({ type: 'setEliminated', question: 4, option: 'D', eliminated: true });
    h.ok({ type: 'selectOption', question: 4, option: 'B' });
    expect(h.engine.getState().attempt!.questions['4']).toEqual({ selected: 'B', eliminated: ['D'], marked: false });
    h.ok({ type: 'setEliminated', question: 4, option: 'A', eliminated: true });
    expect(h.engine.getState().attempt!.questions['4'].selected).toBe('B');
    h.ok({ type: 'setEliminated', question: 4, option: 'B', eliminated: true });
    expect(h.engine.getState().attempt!.questions['4']).toEqual({ selected: null, eliminated: ['A', 'B', 'D'], marked: false });
    h.ok({ type: 'setEliminated', question: 4, option: 'C', eliminated: true });
    expect(h.engine.getState().attempt!.questions['4'].eliminated).toEqual(['A', 'B', 'C', 'D']);
  });

  it('DEC-33: one answer at a time; clearing leaves a deliberate blank; repeats change nothing', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'selectOption', question: 1, option: 'A' });
    h.ok({ type: 'selectOption', question: 1, option: 'C' });
    expect(h.engine.getState().attempt!.questions['1'].selected).toBe('C');
    expect(h.ok({ type: 'selectOption', question: 1, option: 'C' })).toEqual({ ok: true, changed: false });
    h.ok({ type: 'clearOption', question: 1 });
    expect(h.engine.getState().attempt!.questions['1'].selected).toBeNull();
    expect(h.ok({ type: 'clearOption', question: 1 })).toEqual({ ok: true, changed: false });
  });

  it('DEC-37: a mark is independent of the answer and recorded at once', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'setMarked', question: 9, marked: true });
    expect(h.engine.getState().attempt!.questions['9']).toEqual({ selected: null, eliminated: [], marked: true });
    expect(h.seen('markChanged')).toEqual([{ type: 'markChanged', question: 9 }]);
    expect(h.last('changed')).toEqual({ type: 'changed', durable: true });
  });

  it('DEC-36 and DEC-40: Section I end turns the eliminator off and resets the divider', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'setPref', key: 'eliminatorMode', value: true });
    h.ok({ type: 'setPref', key: 'dividerRatio', value: 0.6 });
    h.ok({ type: 'setPref', key: 'lineReader', value: true });
    h.clock.advance(90 * 60_000);
    h.ok({ type: 'tick' });
    expect(h.engine.getState().attempt!.prefs).toEqual({ eliminatorMode: false, dividerRatio: null, lineReader: true });
  });

  it('annotations: a null payload deletes the scope; payloads are copied', () => {
    const h = harness().toSectionOne();
    const payload = { items: [{ start: 0, end: 3 }] };
    h.ok({ type: 'setAnnotations', scope: 'q:1:stem', payload });
    payload.items[0].end = 99;
    expect(h.engine.getState().attempt!.annotations['q:1:stem']).toEqual({ items: [{ start: 0, end: 3 }] });
    expect(h.ok({ type: 'setAnnotations', scope: 'q:1:stem', payload: { items: [{ start: 0, end: 3 }] } })).toEqual({ ok: true, changed: false });
    h.ok({ type: 'setAnnotations', scope: 'q:1:stem', payload: null });
    expect(h.engine.getState().attempt!.annotations).toEqual({});
    expect(h.ok({ type: 'setAnnotations', scope: 'q:1:stem', payload: null })).toEqual({ ok: true, changed: false });
  });
});
