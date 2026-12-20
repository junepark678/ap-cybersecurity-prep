import { readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { readRepoJson, repoRoot } from '../content/test-support';
import { planBreakdown } from '../screens/results';
import { t, text } from '../text/catalogue';
import { emptyWork, labAccess, labForm, labScoreInput, type LabForm, type LabSource } from './plan-lab-model';

/** The sources the development build writes to gallery-plan-data.js, read the same way from the committed fixtures. */
function sources(): Record<string, LabSource> {
  return Object.fromEntries(['fx-paper4', 'fx-branch'].map(form => {
    const directory = join(repoRoot, 'exams/fixtures', form, 'keys');
    const keys = Object.assign({}, ...readdirSync(directory).sort().map(file => readRepoJson(`exams/fixtures/${form}/keys/${file}`)));
    return [form, { plan: readRepoJson(`exams/fixtures/${form}/plan.json`), keys }];
  }));
}
const form = (id: string) => labForm(id, sources()) as LabForm;

describe('the plan lab\'s forms', () => {
  it('reads both v2 fixtures through the plan checks, and refuses an unknown or broken one', () => {
    expect(form('fx-paper4').subject.scoring).toBe('weighted-rubric');
    expect(form('fx-branch').subject.scoring).toBe('raw-tallies');
    expect(labForm('fx-none', sources())).toBeNull();
    const broken = sources();
    (broken['fx-branch'].plan as { form: string }).form = 'exam-9';
    expect(labForm('fx-branch', broken)).toEqual({ problems: expect.arrayContaining(['form.reserved']) });
  });

  it('scores fx-branch as raw tallies over the default path, keys compared, pretest left out', () => {
    const branch = form('fx-branch');
    const work = { ...emptyWork(branch.subject), choices: { 'fx-branch-r1-q01': 'A', 'fx-branch-r1-q02': 'C', 'fx-branch-r1-q04': 'A' } };
    const breakdown = planBreakdown(labScoreInput(branch, work, false));
    expect(breakdown.cards.map(card => [card.id, card.figure.text])).toEqual([
      ['section-1', '1/3 correct'], ['section-2', '0/2 correct'], ['section-3', '0/3 correct'], ['section-4', '0/1 correct']]);
    expect(breakdown.tables.find(table => table.id === 'subjects')!.total).toEqual({ correct: 1, total: 9 });
  });

  it('scores fx-paper4 by weighted rubric: the numeric key by the shared grader, the rubric withheld until judged', () => {
    const paper = form('fx-paper4');
    const work = { ...emptyWork(paper.subject), numeric: { 'fx-paper4-m3-q01': '1/8' } };
    const open = planBreakdown(labScoreInput(paper, work, false));
    expect(open.cards.map(card => [card.id, card.figure.text, card.figure.pending])).toEqual([
      ['keyed', '1/1 correct', false], ['rubric', '0/2 criteria scored', true]]);
    // The response is graded as typed: spaces make it an entry the field rejects, so it is not correct.
    const spaced = planBreakdown(labScoreInput(paper, { ...work, numeric: { 'fx-paper4-m3-q01': ' 0.125 ' } }, false));
    expect(spaced.cards[0].figure.text).toBe('0/1 correct');
    // m4's paper item has no rubric, so the judged criteria give a named subtotal and the total stays withheld (R6).
    const judged = planBreakdown(labScoreInput(paper, work, true));
    expect(judged.cards[1].figure).toMatchObject({ name: 'rubric-subtotal', pending: true, text: t('summaryRubricSubtotal', { points: 3, total: 3 }) });
    expect(judged.cards[1].notes.map(note => note.text)).toContain(text.summaryRubricWithheld);
  });
});

describe('the lab\'s movement through #339\'s modulePolicy (R2)', () => {
  const paper = form('fx-paper4');
  const at = (part: string, index: number, review = false) => labAccess(paper, part, { index, review });

  it('offers a review page only where the part\'s review scope allows one', () => {
    const none = sources();
    (none['fx-paper4'].plan as { modules: { review: string }[] }).modules[0].review = 'none';
    const closed = labForm('fx-paper4', none) as LabForm;
    const first = labAccess(closed, 'm1', { index: 0, review: false });
    expect(first.review).toBeNull();
    expect(first.nextReview).toBe(false);
    // A review position saved before the scope changed opens the prompt, never a review page the part does not have.
    expect(labAccess(closed, 'm1', { index: 0, review: true }).onReview).toBe(false);
    expect(at('m1', 0).nextReview).toBe(true);
  });

  it('lists the included prompts, read only, when the review scope is "all"', () => {
    const all = sources();
    (all['fx-paper4'].plan as { modules: { review: string }[] }).modules[3].review = 'all';
    const wide = labForm('fx-paper4', all) as LabForm;
    const review = labAccess(wide, 'm4', { index: 0, review: true });
    expect(review.onReview).toBe(true);
    expect(review.review!.map(entry => [entry.id, entry.writable])).toEqual([
      ['fx-paper4-m4-q01', true], ['fx-paper4-m1-q01', false], ['fx-paper4-m2-q01', false]]);
    // "module" lists the part's own prompts alone, as before.
    expect(at('m4', 0, true).review!.map(entry => entry.id)).toEqual(['fx-paper4-m4-q01']);
  });

  it('opens an included prompt read only, in the order the policy gives', () => {
    expect(at('m4', 0).next).toMatchObject({ id: 'fx-paper4-m1-q01', writable: false });
    expect(at('m4', 1).current).toMatchObject({ id: 'fx-paper4-m1-q01', module: 'm1', writable: false });
    expect(at('m4', 1).previous).toMatchObject({ id: 'fx-paper4-m4-q01', writable: true });
  });
});
