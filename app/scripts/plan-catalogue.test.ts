import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import developmentProfiles from '../src/content/generated/profiles.development.json';
import { catalogueScript, FIXTURE_PLANS, planCatalogue, readCompiledPlan, scriptJson } from './plan-catalogue.mjs';

const fixtures = resolve(import.meta.dirname, '../e2e/fixtures/plans');
const run = (script: string) => {
  const self: { APCY_DATA?: Record<string, unknown> } = {};
  runInNewContext(script, { self });
  return self.APCY_DATA!;
};

describe('the build-generated plan catalogue (#435)', () => {
  it('reads each compiled fixture plan as a catalogue entry', async () => {
    const entries = await Promise.all(FIXTURE_PLANS.map(form => readCompiledPlan(resolve(fixtures, form), `exams/${form}`)));
    expect(entries.map(entry => [entry.id, entry.directory, entry.profile, entry.sections])).toEqual([
      ['cyber/1/fx-paper4', 'exams/fx-paper4', 'fixture-paper/1', 4],
      ['cyber/1/fx-branch', 'exams/fx-branch', 'fixture-branch/1', 4],
      ['cyber/1/fx-math', 'exams/fx-math', 'fixture-paper/1', 2],
      ['calculus-bc/may-2027/fx-bc-timed', 'exams/fx-bc-timed', 'calculus-bc/1', 4],
      ['calculus-bc/may-2027/fx-bc-score', 'exams/fx-bc-score', 'calculus-bc/1', 4],
      ['sat/1/fx-sat-routing', 'exams/fx-sat-routing', 'sat/1', 4],
    ]);
    for (const entry of entries) {
      expect(entry.hash).toMatch(/^[a-f0-9]{64}$/);
      expect(entry.manifestHash).toMatch(/^[a-f0-9]{64}$/);
      expect(entry.title.trim()).not.toBe('');
    }
  });

  it('lists every plan in a development build and only release-allowlisted profiles in a release (#446)', () => {
    const entries = [{ id: 'a', profile: 'calculus-bc/1' }, { id: 'b', profile: 'sat/1' }, { id: 'c', profile: 'fixture-paper/1' }];
    expect(planCatalogue(entries, { release: false, developmentProfiles })).toEqual({ listed: entries, dropped: [] });
    expect(planCatalogue(entries, { release: true, developmentProfiles })).toEqual({
      listed: [entries[0]], dropped: [entries[1], entries[2]],
    });
  });

  it('writes the legacy catalogue byte for byte as before when no plan is listed', () => {
    const catalogue = { schema_version: 1, exams: [{ id: 'exam-1', title: 'Practice <Exam> 1 – é' }] };
    // The script the build wrote before plans were listed.
    const json = JSON.stringify(catalogue).replace(/</g, '\\u003c')
      .replace(/[\u007f-￿]/g, char => `\\u${char.charCodeAt(0).toString(16).padStart(4, '0')}`);
    const before = `(function(r){r.catalog=JSON.parse(${JSON.stringify(json)});})(self.APCY_DATA=self.APCY_DATA||{});\n`;
    expect(catalogueScript(catalogue, [])).toBe(before);
    expect(run(before)).toEqual({ catalog: catalogue });
  });

  it('adds the plan catalogue after the legacy one, escaped so it is inert in a script', () => {
    const plans = [{ id: 'cyber/1/fx-math', title: '</script><b>Math – √2</b>' }];
    const script = catalogueScript({ schema_version: 1, exams: [] }, plans);
    expect(script).not.toContain('<');
    expect(script).toMatch(/^[\x00-\x7f]*$/);
    expect(scriptJson(plans)).not.toContain('<');
    expect(run(script)).toEqual({ catalog: { schema_version: 1, exams: [] }, planCatalogue: plans });
  });
});
