import { describe, expect, it } from 'vitest';
import { legacySubject, pathParts, type SubjectItem } from '../../content/subject';
import { modulePolicy, type Module } from '../../engine/plan';
import { fixturePlan, fixtureSubject } from '../../testing/plan-fixtures';
import { full } from '../../testing/session-support';
import { t } from '../../text/catalogue';
import { cellLabel, partGrid, visibleGrid } from './model';

const branch = fixtureSubject('fx-branch');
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

describe('the grid of what a plan part\'s policy makes visible (#339\'s modulePolicy, R2)', () => {
  const untimed = { timing: 'untimed', allowEarlyEnd: true } as const;
  function policy(review: 'none' | 'module' | 'all') {
    const authored = fixturePlan('fx-paper4');
    authored.modules[3].review = review;
    authored.modules[0].items[0].number = 17;
    const subject = fixtureSubject(authored);
    const modules = new Map((authored.modules as Module[]).map(module => [module.id, module]));
    return { subject, part: subject.parts.get('m4')!, access: modulePolicy(modules.get('m4')!, modules, untimed, { kind: 'review' }) };
  }

  it('lists an "all" scope\'s included prompts as read-only grids titled by their parts, with their authored numbers', () => {
    const { subject, part, access } = policy('all');
    const grid = visibleGrid(subject, part, access.review!, work(['fx-paper4-m1-q01'], []), null);
    expect(grid.title).toBe('Section 4 Questions');
    expect(grid.cells.map(cell => [cell.id, cell.number, cell.index, cell.readOnly])).toEqual([['fx-paper4-m4-q01', 1, 0, undefined]]);
    expect(grid.groups!.map(group => [group.title, group.cells.map(cell => [cell.id, cell.number, cell.index, cell.readOnly, cell.answered])])).toEqual([
      [t('includedFrom', { section: 'Section 1' }), [['fx-paper4-m1-q01', 17, 0, true, true]]],
      [t('includedFrom', { section: 'Section 2' }), [['fx-paper4-m2-q01', 1, 0, true, false]]]]);
    expect(cellLabel(grid.groups![0].cells[0], false)).toBe('Question 17, answered, read only');
  });

  it('lists only the part\'s own prompts under "module", and has no review list under "none"', () => {
    const { subject, part, access } = policy('module');
    const grid = visibleGrid(subject, part, access.review!, work([], []), null);
    expect(grid.cells.map(cell => cell.id)).toEqual(['fx-paper4-m4-q01']);
    expect(grid.groups).toEqual([]);
    expect(policy('none').access.review).toBeNull();
  });

  it('marks the open prompt current in the navigator, whichever grid holds it', () => {
    const { subject, part, access } = policy('module');
    const grid = visibleGrid(subject, part, access.items, work([], []), 'fx-paper4-m2-q01');
    expect(grid.currentIndex).toBeNull();
    expect(grid.groups![1].cells[0].current).toBe(true);
  });
});
