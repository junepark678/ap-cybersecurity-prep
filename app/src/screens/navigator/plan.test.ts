import { describe, expect, it } from 'vitest';
import { EXAM_PROFILES } from '../../content/generated/profiles';
import { legacySubject, pathParts, planSubject, type SubjectItem } from '../../content/subject';
import { readRepoJson } from '../../content/test-support';
import { full } from '../../testing/session-support';
import { partGrid } from './model';

type PlanOf = Parameters<typeof planSubject>[0]['plan'];

const authored = readRepoJson('exams/fixtures/fx-branch/plan.json');
const branch = planSubject({ plan: authored as PlanOf, profile: EXAM_PROFILES[authored.profile] });
const work = (answered: string[], marked: string[]) => ({
  answered: (item: SubjectItem) => answered.includes(item.id), marked: (item: SubjectItem) => marked.includes(item.id),
});

describe('the review grid of a part (#341)', () => {
  it('numbers a plan part\'s items from 1 and titles it by its label', () => {
    const grid = partGrid(pathParts(branch)[1], work(['fx-branch-r2-lower-q02'], ['fx-branch-r2-lower-q01']), 0);
    expect(grid.title).toBe('Section 2 Questions');
    expect(grid.parts).toBe(false);
    expect(grid.cells.map(cell => [cell.number, cell.answered, cell.marked, cell.current])).toEqual([
      [1, false, true, true], [2, true, false, false], [3, false, false, false]]);
  });

  it('letters the legacy typed section and never marks it', () => {
    const two = pathParts(legacySubject(full.pack))[1];
    const grid = partGrid(two, work([], two.items.map(item => item.id)), null);
    expect(grid).toMatchObject({ title: 'Section II Parts', parts: true, currentIndex: null });
    expect(grid.cells.every(cell => cell.letter && !cell.marked)).toBe(true);
  });
});
