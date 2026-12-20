import { describe, expect, it } from 'vitest';
import { full, mini } from '../testing/session-support';
import { fixturePlan, fixtureSubject } from '../testing/plan-fixtures';
import { EXAM_PROFILES } from './generated/profiles';
import { kindCounts, LEGACY_LETTERS, legacySubject, optionLetters, pathParts, planSubject } from './subject';

type PlanOf = Parameters<typeof planSubject>[0]['plan'];

const plan = (form: string) => fixtureSubject(form);

describe('the legacy lens (ADR 0003 sections 1 and 2)', () => {
  it('reads a legacy package as cyber/1: Section I of choices, the break, Section II of lettered parts', () => {
    const subject = legacySubject(full.pack);
    expect(subject).toMatchObject({ profile: 'cyber/1', scoring: 'cyber-70-30', letters: ['A', 'B', 'C', 'D'] });
    expect(subject.steps.map(step => step.kind === 'part' ? step.label : `break ${step.minutes}`))
      .toEqual(['I', `break ${full.pack.break_minutes}`, 'II']);
    const [one, two] = pathParts(subject);
    expect(one).toMatchObject({ id: 'I', minutes: full.pack.section1.minutes, kinds: ['choice'], cells: 'number', marks: true,
      review: 'module', calculator: 'off', reference: false, includes: [], directions: null });
    expect(one.items).toHaveLength(full.pack.section1.questions.length);
    expect(two).toMatchObject({ id: 'II', minutes: full.pack.section2.minutes, kinds: ['typed'], cells: 'letter', marks: false });
    expect(two.items.map(item => item.letter)).toEqual([...new Set(full.pack.section2.parts.map(part => part.part))]);
  });

  it('is read once per package and differs per package', () => {
    expect(legacySubject(full.pack)).toBe(legacySubject(full.pack));
    expect(pathParts(legacySubject(mini.pack))[0].items).toHaveLength(mini.pack.section1.questions.length);
  });

  it('takes the option letters from the profile count', () => {
    expect(optionLetters(5)).toEqual(['A', 'B', 'C', 'D', 'E']);
    expect(LEGACY_LETTERS).toEqual(optionLetters(EXAM_PROFILES['cyber/1'].option_count));
  });
});

describe('a v2 plan through its profile', () => {
  it('numbers parts by path position, keeps the break, and carries each module\'s policy', () => {
    const subject = plan('fx-paper4');
    expect(subject).toMatchObject({ profile: 'fixture-paper/1', scoring: 'weighted-rubric', subjects: ['synthetic'] });
    expect(subject.steps.map(step => step.kind === 'part' ? step.label : 'break')).toEqual(['1', '2', 'break', '3', '4']);
    const parts = pathParts(subject);
    expect(parts.map(part => [part.id, part.kinds, part.calculator, part.includes])).toEqual([
      ['m1', ['paper'], 'off', []], ['m2', ['typed'], 'graphing', []], ['m3', ['numeric'], 'graphing', []], ['m4', ['paper'], 'off', ['m1', 'm2']],
    ]);
    expect(parts[0].directions).toEqual(['Read each prompt carefully.']);
    expect(kindCounts(parts[2])).toEqual([{ kind: 'numeric', count: 1 }]);
  });

  it('gives both route alternatives one label and restarts item numbers in each module', () => {
    const subject = plan('fx-branch');
    expect(subject.scoring).toBe('raw-tallies');
    const routes = subject.steps.filter(step => step.kind === 'part' && step.parts.length === 2);
    expect(routes.map(step => step.kind === 'part' && step.parts.map(part => `${step.label}:${part.id}`))).toEqual([
      ['2:r2-lower', '2:r2-upper'], ['4:m2-lower', '4:m2-upper'],
    ]);
    expect(pathParts(subject).map(part => part.id)).toEqual(['r1', 'r2-lower', 'm1', 'm2-lower']);
    expect(subject.parts.get('r2-upper')!.items.map(item => [item.number, item.pretest])).toEqual([[1, false], [2, false], [3, true]]);
  });

  it('shows each item\'s authored number from its question asset, never its position, and keeps its semantic id (R7)', () => {
    const authored = fixturePlan('fx-branch');
    authored.modules[0].items[0].number = 17;
    const [first] = pathParts(fixtureSubject(authored));
    expect(first.items.map(item => [item.id, item.number])).toEqual([
      ['fx-branch-r1-q01', 17], ['fx-branch-r1-q02', 2], ['fx-branch-r1-q03', 3], ['fx-branch-r1-q04', 4]]);
  });

  it('refuses a plan item whose question asset gives no number, rather than inventing one', () => {
    const authored = fixturePlan('fx-branch');
    const questions = (authored.modules as { items: { id: string; number: number }[] }[]).flatMap(module => module.items).slice(1);
    expect(() => planSubject({ plan: authored as PlanOf, profile: EXAM_PROFILES[authored.profile] }, questions))
      .toThrow(/fx-branch-r1-q01/);
  });
});
