import { describe, expect, it } from 'vitest';
import { annotationScope } from '../../annotations';
import { displayComposite, type OptionId, type PracticeOptions } from '../../engine';
import { practice, response } from '../../testing/session-fixtures';
import { full, harness, mini } from '../../testing/session-support';
import {
  filterChoices, filterItems, formatDuration, isFiltered, matches, NO_FILTERS, questionNotes, reviewItems, scoringModel,
  sectionTime, summaryModel, type ReviewFilters
} from './model';

/** Each six fx-full questions key B C A B C A; this script answers B, C, blank, B, D, A: 40 right, 10 wrong, 10 blank. */
const SCRIPT = 'BC-BDA'.repeat(10);

function finished(script = SCRIPT, { pack = full.pack, answers = full.answers, options = practice, marks = [] as number[], elapsed = 0 } = {}) {
  const h = harness(pack);
  h.start('I', options);
  for (const [index, option] of [...script].entries()) {
    if (option !== '-') h.send({ type: 'selectOption', question: index + 1, option: option as OptionId });
  }
  for (const question of marks) h.send({ type: 'setMarked', question, marked: true });
  h.send({ type: 'setEliminated', question: 2, option: 'A', eliminated: true });
  if (elapsed) h.advance(elapsed);
  h.end();
  h.send({ type: 'skipBreak' });
  h.send({ type: 'setResponse', part: 'A', doc: response('Our own words for part A.') });
  h.end();
  h.send({ type: 'openResults', answers });
  return h;
}

const state = (h: ReturnType<typeof harness>) => ({ attempt: h.attempt(), results: h.attempt().results! });

describe('the summary', () => {
  it('shows every figure the engine scored: C/60, W incorrect, B blank and both tables summing to C and 60', () => {
    const h = finished();
    const { attempt, results } = state(h);
    const model = summaryModel(attempt, results, full.pack);
    expect(model.mcq).toEqual({ correct: 40, incorrect: 10, blank: 10, total: 60 });
    expect(model.mcq.correct).toBe(results.mcq.correct);
    expect(model.units.map(row => [row.label, row.correct, row.total])).toEqual([
      ['Unit 1', 20, 20], ['Unit 2', 0, 10], ['Unit 3', 10, 10], ['Unit 4', 0, 10], ['Unit 5', 10, 10]]);
    expect(model.categories.map(row => [row.label, row.correct, row.total, row.skills.map(skill => [skill.id, skill.correct, skill.total])])).toEqual([
      ['1 Analyze Risk', 20, 20, [['1.A', 10, 10], ['1.B', 10, 10]]],
      ['2 Mitigate Risk', 10, 20, [['2.A', 0, 10], ['2.B', 10, 10]]],
      ['3 Detect Attacks', 10, 20, [['3.A', 0, 10], ['3.B', 10, 10]]]]);
    for (const rows of [model.units, model.categories]) {
      expect(rows.reduce((sum, row) => sum + row.correct, 0)).toBe(40);
      expect(rows.reduce((sum, row) => sum + row.total, 0)).toBe(60);
    }
    expect(model).toMatchObject({ scored: 0, criteria: 14, points: null, composite: null });
  });

  it('withholds points and the composite until all 14 are judged, and follows every change (the B3.1 check)', () => {
    const h = finished();
    const ids = Object.keys(h.attempt().results!.criteria);
    const summary = () => { const { attempt, results } = state(h); return summaryModel(attempt, results, full.pack); };
    ids.slice(0, 9).forEach(criterion => h.send({ type: 'scoreCriterion', criterion, value: 1 }));
    ids.slice(9, 13).forEach(criterion => h.send({ type: 'scoreCriterion', criterion, value: 0 }));
    expect(summary()).toMatchObject({ scored: 13, points: null, composite: null });
    h.send({ type: 'scoreCriterion', criterion: ids[13], value: 0 });
    expect(summary()).toMatchObject({ scored: 14, points: 9, composite: '65.95' });
    h.send({ type: 'scoreCriterion', criterion: ids[13], value: 1 });
    expect(summary()).toMatchObject({ scored: 14, points: 10, composite: '68.10' });
    h.send({ type: 'scoreCriterion', criterion: ids[13], value: null });
    expect(summary()).toMatchObject({ scored: 13, points: null, composite: null });
    expect(summary().composite).toBe(displayComposite(h.attempt().results!));
  });

  it('gives 0.00% and 100.00% for fully judged zero and perfect attempts', () => {
    for (const [script, value, expected] of [['DDDDDD', 0, '0.00'], ['BCABCA', 1, '100.00']] as const) {
      const h = finished(script.repeat(10));
      for (const criterion of Object.keys(h.attempt().results!.criteria)) h.send({ type: 'scoreCriterion', criterion, value });
      const { attempt, results } = state(h);
      expect(summaryModel(attempt, results, full.pack).composite).toBe(expected);
    }
  });

  it('never shows a composite on a short form, even when every criterion is judged', () => {
    const h = finished('AAAAAAAA', { pack: mini.pack, answers: mini.answers });
    for (const criterion of Object.keys(h.attempt().results!.criteria)) h.send({ type: 'scoreCriterion', criterion, value: 1 });
    const { attempt, results } = state(h);
    const model = summaryModel(attempt, results, mini.pack);
    expect(model).toMatchObject({ criteria: 4, scored: 4, points: 4, composite: null });
    expect(model.mcq.total).toBe(8);
  });

  it('reports time used per section from the locked clocks, and none for an untimed sitting', () => {
    const early = finished(SCRIPT, { elapsed: 754_000 });
    expect(sectionTime(early.attempt(), full.pack, 'I')).toEqual({ section: 'I', used: 754, allowed: full.pack.section1.minutes * 60, endedBy: 'student' });
    expect(sectionTime(early.attempt(), full.pack, 'II')).toMatchObject({ used: 0, endedBy: 'student' });

    const h = harness(full.pack);
    h.start('I', practice);
    h.advance(full.pack.section1.minutes * 60_000);
    expect(sectionTime(h.attempt(), full.pack, 'I')).toEqual({ section: 'I', used: full.pack.section1.minutes * 60, allowed: full.pack.section1.minutes * 60, endedBy: 'timeUp' });

    const untimed: PracticeOptions = { ...practice, timing: 'untimed' };
    expect(sectionTime(finished(SCRIPT, { options: untimed }).attempt(), full.pack, 'I')).toEqual({ section: 'I', used: null, allowed: null, endedBy: 'student' });
    const extended: PracticeOptions = { ...practice, timing: 'extended', extendedMinutes: { I: 135, II: 90 } };
    expect(sectionTime(finished(SCRIPT, { options: extended, elapsed: 60_000 }).attempt(), full.pack, 'I')).toMatchObject({ used: 60, allowed: 135 * 60 });
  });

  it('formats durations as m:ss or h:mm:ss', () => {
    expect([0, 59, 754, 4800, 8100].map(formatDuration)).toEqual(['0:00', '0:59', '12:34', '1:20:00', '2:15:00']);
  });
});

describe('the question review', () => {
  const h = finished(SCRIPT, { marks: [3, 4, 5] });
  const items = reviewItems(h.attempt(), full.pack, full.answers);
  const count = (filters: Partial<ReviewFilters>) => filterItems(items, { ...NO_FILTERS, ...filters }).length;

  it('lists every question in form order with the answer, key, outcome and alignment', () => {
    expect(items.map(item => item.number)).toEqual(Array.from({ length: 60 }, (_, i) => i + 1));
    expect(items[0]).toMatchObject({ number: 1, selected: 'B', key: 'B', outcome: 'correct', unit: '1', topic: '1.1', lo: '1.1.A', skill: '1.A', category: '1' });
    expect(items[1]).toMatchObject({ selected: 'C', key: 'C', eliminated: ['A'] });
    expect(items[2]).toMatchObject({ selected: null, key: 'A', outcome: 'blank', marked: true });
    expect(items[4]).toMatchObject({ selected: 'D', key: 'C', outcome: 'incorrect', marked: true });
    expect(items[0].reasons.B).toBe(full.answers.explanations[0].option_evidence.B);
  });

  it('gives each set question its shared stimulus and the numbers it serves', () => {
    for (const number of [10, 11]) expect(items[number - 1].shared).toMatchObject({ numbers: [10, 11] });
    expect(items[31].shared?.numbers).toEqual([30, 31, 32, 33]);
    expect(items[4].shared).toBeNull();
    expect(items[4].inline).not.toBeNull();
  });

  it('combines filters by intersection; Wrong is W + B; Marked reads the saved flag', () => {
    expect(count({})).toBe(60);
    expect(count({ result: 'wrong' })).toBe(20);
    expect(count({ result: 'unanswered' })).toBe(10);
    expect(count({ result: 'correct' })).toBe(40);
    expect(count({ marked: true })).toBe(3);
    // Question 3 is a marked blank, 5 a marked wrong answer, 4 a marked correct one.
    expect(filterItems(items, { ...NO_FILTERS, result: 'wrong', marked: true }).map(item => item.number)).toEqual([3, 5]);
    expect(matches(items[3], { ...NO_FILTERS, result: 'wrong', marked: true })).toBe(false);
    expect(count({ result: 'wrong', unit: '1' })).toBe(0);
    expect(count({ result: 'wrong', unit: '2' })).toBe(10);
    expect(count({ skill: '2' })).toBe(20);
    expect(count({ skill: '2.A' })).toBe(10);
    expect(count({ result: 'wrong', unit: '4', skill: '2.A' })).toBe(filterItems(items, { ...NO_FILTERS, unit: '4', skill: '2.A' }).filter(item => item.outcome !== 'correct').length);
    expect(count({ unit: '3', skill: '1.A' })).toBe(0);
    expect(isFiltered(NO_FILTERS)).toBe(false);
    expect(isFiltered({ ...NO_FILTERS, marked: true })).toBe(true);
  });

  it('offers every unit and each skill category with its codes', () => {
    const choices = filterChoices(items);
    expect(choices.units).toEqual(['1', '2', '3', '4', '5']);
    expect(choices.categories.map(group => [group.category, group.title, group.skills])).toEqual([
      ['1', 'Analyze Risk', ['1.A', '1.B']], ['2', 'Mitigate Risk', ['2.A', '2.B']], ['3', 'Detect Attacks', ['3.A', '3.B']]]);
  });

  it('quotes each saved highlight with its note, in annotation order', () => {
    const marked = finished();
    const item = reviewItems(marked.attempt(), full.pack, full.answers)[0];
    const stem = annotationScope.stem(1);
    const payload = { v: 1, items: [
      { order: 2, anchor: { scope: stem, start: 0, end: 11, startBlock: '0', endBlock: '0' }, style: { colour: 'blue', underline: false }, note: 'Second' },
      { order: 1, anchor: { scope: stem, start: 12, end: 16, startBlock: '0', endBlock: '0' }, style: { colour: 'yellow', underline: true }, note: '' },
    ] };
    const notes = questionNotes({ [stem]: payload }, item);
    expect(notes.map(note => [note.order, note.colour, note.note])).toEqual([[1, 'yellow', ''], [2, 'blue', 'Second']]);
    expect(notes[1].quote).toHaveLength(11);
  });
});

describe('Section II self-scoring', () => {
  it('groups the guidelines by lettered part beside the one response, with qualified criterion ids', () => {
    const h = finished();
    h.send({ type: 'scoreCriterion', criterion: 'B.ii.bii-r1', value: 0 });
    h.send({ type: 'scoreCriterion', criterion: 'A.a-r2', value: 1 });
    const { attempt, results } = state(h);
    const parts = scoringModel(attempt, results, full.pack, full.answers);
    expect(parts.map(part => [part.letter, part.subparts.map(sub => sub.sub), part.scored, part.criteria])).toEqual([
      ['A', [null], 1, 2], ['B', ['i', 'ii'], 1, 4], ['C', [null], 0, 3], ['D', [null], 0, 3], ['E', [null], 0, 2]]);
    expect(parts[1].subparts[1].criteria.map(criterion => [criterion.id, criterion.number, criterion.decision]))
      .toEqual([['B.ii.bii-r1', 1, 0], ['B.ii.bii-r2', 2, null]]);
    expect(parts[0].subparts[0].criteria.map(criterion => criterion.decision)).toEqual([null, 1]);
    expect(parts[0].response?.paragraphs[0].runs[0].text).toBe('Our own words for part A.');
    expect(parts[1].response).toBeNull();
    expect(parts[0].subparts[0]).toMatchObject({ points: 2, skill: '3.C', evidence: [{ source: 'S1', row: 1 }, { source: 'S1', row: 2 }] });
    expect(parts[0].subparts[0].noEarn).toHaveLength(1);
    expect(parts[0].subparts[0].earnExamples).toHaveLength(1);
    expect(parts.flatMap(part => part.subparts.flatMap(sub => sub.criteria.map(criterion => criterion.id))))
      .toEqual(Object.keys(results.criteria));
  });
});
