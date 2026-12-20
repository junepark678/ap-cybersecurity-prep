import { describe, expect, it } from 'vitest';
import { checkVersionedPlan } from './versioned';
import { readRepoJson } from './test-support';

const fixture = readRepoJson('exams/fixtures/fx-branch/plan.json');

describe('versioned exam plan loader checks', () => {
  it('accepts the synthetic branch plan', () => {
    expect(checkVersionedPlan(fixture)).toEqual([]);
  });

  it('rejects unsupported versions and threshold bounds defensively', () => {
    expect(checkVersionedPlan({ ...fixture, schema_version: 3 })[0]).toMatchObject({
      code: 'schema.invalid', path: '.schema_version'
    });
    const invalid = structuredClone(fixture) as typeof fixture;
    invalid.slots[1].rule.threshold = 4;
    expect(checkVersionedPlan(invalid)).toContainEqual({ code: 'route.threshold', path: 'slots[1].rule.threshold' });
  });
});
