import { describe, expect, it } from 'vitest';
import { displayComposite, type OptionId } from '../../engine';
import { legacySubject, type SubjectItem } from '../../content/subject';
import { t, text } from '../../text/catalogue';
import { practice, response } from '../../testing/session-fixtures';
import { full, harness, mini } from '../../testing/session-support';
import { cyberBreakdown, planBreakdown, PLAN_PROVIDERS, rawTallies, weightedRubric, type PlanItemResult } from './breakdown';
import { summaryModel } from './model';

/** Each six fx-full questions key B C A B C A; this script answers B, C, blank, B, D, A: 40 right, 10 wrong, 10 blank. */
const SCRIPT = 'BC-BDA'.repeat(10);

function finished(pack = full.pack, answers = full.answers, script = SCRIPT) {
  const h = harness(pack);
  h.start('I', practice);
  for (const [index, option] of [...script].entries())
    if (option !== '-' && index < pack.section1.questions.length) h.send({ type: 'selectOption', question: index + 1, option: option as OptionId });
  h.end();
  h.send({ type: 'skipBreak' });
  h.send({ type: 'setResponse', part: 'A', doc: response('Our own words for part A.') });
  h.end();
  h.send({ type: 'openResults', answers });
  return h;
}
const breakdownOf = (h: ReturnType<typeof harness>, pack = full.pack) =>
  cyberBreakdown(summaryModel(h.attempt(), h.attempt().results!, pack));
const figures = (breakdown: ReturnType<typeof cyberBreakdown>) => Object.fromEntries(breakdown.cards.flatMap(card =>
  [card.figure, ...card.facts, ...card.notes].flatMap(entry => entry.name === null ? [] : [[entry.name, entry.text] as const])));

describe('the cyber-70-30 provider (the legacy lens)', () => {
  it('shows the engine\'s figures unchanged: C/60, W and B, then D/14 scored while the rubric is incomplete', () => {
    const h = finished();
    const breakdown = breakdownOf(h);
    expect(breakdown.scoring).toBe('cyber-70-30');
    expect(breakdown.cards.map(card => card.id)).toEqual(['section-1', 'section-2']);
    expect(figures(breakdown)).toEqual({
      'mcq-correct': t('summaryCorrect', { correct: 40, total: 60 }),
      'mcq-incorrect': t('summaryIncorrect', { count: 10 }),
      'mcq-blank': t('summaryBlank', { count: 10 }),
      'frq-scored': t('summaryScored', { scored: 0, total: 14 }),
    });
    const pending = breakdown.cards[1];
    expect(pending).toMatchObject({ figure: { pending: true }, action: text.summaryOpenScoring });
    expect(pending.notes.map(note => note.text)).toEqual([text.summaryFinishScoring]);
    expect(breakdown.tables.map(table => [table.id, table.headingId, table.total])).toEqual([
      ['units', 'summary-units', { correct: 40, total: 60 }], ['categories', 'summary-skills', { correct: 40, total: 60 }]]);
    expect(breakdown.tables[0].rows.map(row => [row.label, row.correct, row.total])).toEqual([
      ['Unit 1', 20, 20], ['Unit 2', 0, 10], ['Unit 3', 10, 10], ['Unit 4', 0, 10], ['Unit 5', 10, 10]]);
    expect(breakdown.tables[1].rows.map(row => [row.label, row.children.map(child => child.id)])).toEqual([
      ['1 Analyze Risk', ['1.A', '1.B']], ['2 Mitigate Risk', ['2.A', '2.B']], ['3 Detect Attacks', ['3.A', '3.B']]]);
    expect(breakdown.times.map(time => time.id)).toEqual(['I', 'II']);
  });

  it('shows points and the composite, with the 70/30 formula, only once all 14 criteria are judged', () => {
    const h = finished();
    const ids = Object.keys(h.attempt().results!.criteria);
    ids.slice(0, 13).forEach(criterion => h.send({ type: 'scoreCriterion', criterion, value: 1 }));
    expect(breakdownOf(h).cards.map(card => card.id)).toEqual(['section-1', 'section-2']);
    h.send({ type: 'scoreCriterion', criterion: ids[13], value: 0 });
    const breakdown = breakdownOf(h);
    expect(breakdown.cards.map(card => card.id)).toEqual(['section-1', 'section-2', 'composite']);
    expect(figures(breakdown)).toMatchObject({
      'frq-points': t('summaryPoints', { points: 13, total: 14 }),
      'frq-scored': t('summaryScored', { scored: 14, total: 14 }),
      composite: t('summaryCompositeValue', { value: displayComposite(h.attempt().results!)! }),
      formula: t('summaryFormula', { correct: 40, mcq: 60, points: 13, criteria: 14 }),
    });
    expect(breakdown.cards[2].emphasis).toBe(true);
  });

  it('takes its denominators from the form, not from fixed numbers', () => {
    const h = finished(mini.pack, mini.answers);
    const breakdown = breakdownOf(h, mini.pack);
    const results = h.attempt().results!;
    expect(figures(breakdown)['mcq-correct']).toBe(t('summaryCorrect', { correct: results.mcq.correct, total: mini.pack.section1.questions.length }));
    expect(figures(breakdown)['frq-scored']).toBe(t('summaryScored', { scored: 0, total: Object.keys(results.criteria).length }));
    expect(breakdown.tables[0].total.total).toBe(mini.pack.section1.questions.length);
  });
});

describe('the plan providers', () => {
  const subject = legacySubject(full.pack);
  const item = (id: string, kind: SubjectItem['kind'], pretest = false, subjectId: string | null = 'synthetic'): SubjectItem =>
    ({ id, kind, number: 1, pretest, subject: subjectId });
  const input = (results: PlanItemResult[]) => {
    const part = { ...subject.parts.get('I')!, id: 'p', label: '1', items: results.map(result => result.item) };
    const view = { ...subject, scoring: 'raw-tallies' as const, subjects: ['synthetic'], parts: new Map([['p', part]]),
      steps: [{ kind: 'part' as const, label: '1', parts: [part] }] };
    return { subject: view, path: ['p'], results: new Map(results.map(result => [result.item.id, result])) };
  };

  it('raw-tallies counts keyed, non-pretest items by part and by subject', () => {
    const breakdown = rawTallies(input([
      { item: item('a', 'choice'), outcome: 'correct', rubric: null },
      { item: item('b', 'numeric'), outcome: 'blank', rubric: null },
      { item: item('c', 'choice', true), outcome: 'correct', rubric: null },
      { item: item('d', 'paper'), outcome: null, rubric: null },
    ]));
    expect(breakdown.notes).toEqual([text.summaryPretest]);
    expect(breakdown.cards[0].figure.text).toBe(t('summaryCorrect', { correct: 1, total: 2 }));
    expect(breakdown.tables.map(table => [table.id, table.rows.map(row => [row.id, row.correct, row.total])])).toEqual([
      ['sections', [['1', 1, 2]]], ['subjects', [['synthetic', 1, 2]]]]);
  });

  it('weighted-rubric withholds points until each criterion is judged and names work with no rubric', () => {
    const rubric = (decided: number) => ({ criteria: 2, decided, points: decided, possible: 3 });
    const pending = weightedRubric(input([
      { item: item('a', 'paper'), outcome: null, rubric: rubric(1) },
      { item: item('b', 'typed'), outcome: null, rubric: null },
    ]));
    const card = pending.cards.find(entry => entry.id === 'rubric')!;
    expect(card.figure).toMatchObject({ name: 'rubric-scored', pending: true, text: t('summaryScored', { scored: 1, total: 2 }) });
    expect(card.notes.map(note => note.text)).toEqual([text.summaryFinishRubric, text.summaryRubricMissingOne]);
    expect(pending.tables).toEqual([]);
    const judged = weightedRubric(input([{ item: item('a', 'paper'), outcome: null, rubric: rubric(2) }]));
    expect(judged.cards[0].figure).toMatchObject({ name: 'rubric-points', pending: false, text: t('summaryPoints', { points: 2, total: 3 }) });
  });

  it('has a provider for each plan scoring, and none names a scale', () => {
    expect(Object.keys(PLAN_PROVIDERS).sort()).toEqual(['raw-tallies', 'weighted-rubric']);
    const breakdown = planBreakdown(input([{ item: item('a', 'choice'), outcome: 'incorrect', rubric: null }]));
    expect(JSON.stringify(breakdown)).not.toMatch(/%|scale|grade/i);
  });
});
