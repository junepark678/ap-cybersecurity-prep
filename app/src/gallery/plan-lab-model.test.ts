import { readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { readRepoJson, repoRoot } from '../content/test-support';
import { planBreakdown } from '../screens/results';
import { emptyWork, labForm, labScoreInput, type LabForm, type LabSource } from './plan-lab-model';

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

  it('scores fx-paper4 by weighted rubric: the numeric key as typed, the rubric withheld until judged', () => {
    const paper = form('fx-paper4');
    const work = { ...emptyWork(paper.subject), numeric: { 'fx-paper4-m3-q01': ' 0.125 ' } };
    const open = planBreakdown(labScoreInput(paper, work, false));
    expect(open.cards.map(card => [card.id, card.figure.text, card.figure.pending])).toEqual([
      ['keyed', '1/1 correct', false], ['rubric', '0/2 criteria scored', true]]);
    const judged = planBreakdown(labScoreInput(paper, work, true));
    expect(judged.cards[1].figure).toMatchObject({ name: 'rubric-points', text: '3/3 points' });
  });
});
