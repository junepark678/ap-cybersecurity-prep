import { describe, expect, it } from 'vitest';
import { openablePlans, readPlanCatalogue } from './plan-catalogue';

const row = (extra: Record<string, unknown> = {}) => ({
  id: 'cyber/1/fx-branch', directory: 'exams/fx-branch', hash: 'a'.repeat(64), manifestHash: 'b'.repeat(64),
  title: 'Synthetic Branching Plan', ...extra,
});

describe('the build\'s plan catalogue (#435)', () => {
  it('keeps a well-formed entry with its tuple identity and its optional display fields', () => {
    expect(readPlanCatalogue([row({
      program_title: 'Cybersecurity', edition_title: 'Edition 1', number: 2, sections: 4, profile: 'fixture-branch/1', extra: 'dropped',
    })])).toEqual([{
      ...row(), program: 'cyber', edition: '1', form: 'fx-branch',
      program_title: 'Cybersecurity', edition_title: 'Edition 1', number: 2, sections: 4, profile: 'fixture-branch/1',
    }]);
  });

  it('leaves out an entry whose identity, directory, digests or title do not fit, and a repeated id', () => {
    expect(readPlanCatalogue('not a list')).toEqual([]);
    expect(readPlanCatalogue([
      null, [], 'row',
      row({ id: 'cyber/fx-branch' }), row({ id: 'Cyber/1/fx-branch' }), row({ directory: '../fx-branch' }),
      row({ directory: 'exams/fx-branch/../x' }), row({ hash: 'A'.repeat(64) }), row({ manifestHash: 'b'.repeat(63) }),
      row({ title: '  ' }), row({ title: 7 }),
      row(), row({ title: 'Second copy' }),
    ]).map(entry => entry.title)).toEqual(['Synthetic Branching Plan']);
  });

  it('drops an optional field that does not fit and keeps the entry', () => {
    const [entry] = readPlanCatalogue([row({ program_title: ' ', edition_title: 3, number: 0, sections: 1.5, profile: 'sat' })]);
    expect(entry).toEqual({ ...row(), program: 'cyber', edition: '1', form: 'fx-branch' });
  });

  it('lists only the profiles the build carries, and an entry naming none (#446)', () => {
    const entries = readPlanCatalogue([
      row(), row({ id: 'sat/1/fx-sat-routing', directory: 'exams/fx-sat-routing', profile: 'sat/1' }),
      row({ id: 'cyber/1/fx-paper4', directory: 'exams/fx-paper4', profile: 'fixture-paper/1' }),
    ]);
    expect(openablePlans(entries, { 'fixture-paper/1': {} }).map(entry => entry.id)).toEqual(['cyber/1/fx-branch', 'cyber/1/fx-paper4']);
    expect(openablePlans(entries, {}).map(entry => entry.id)).toEqual(['cyber/1/fx-branch']);
  });
});
