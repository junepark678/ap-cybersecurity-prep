import { appendFileSync, cpSync, mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterEach, describe, expect, it } from 'vitest';
import developmentProfiles from '../src/content/generated/profiles.development.json';
import { readPlanCatalogue } from '../src/content/plan-catalogue';
import { homeModel } from '../src/screens/home/model';
import {
  catalogueScript, FIXTURE_PLANS, planCatalogue, planDisplay, readCompiledPlan, readPlanDisplay, scriptJson,
} from './plan-catalogue.mjs';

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

  it('gives a generated numbered form the program and edition titles of the build\'s display input, which Home shows', async () => {
    const display = planDisplay({
      programs: { 'calculus-bc': { title: 'Calculus BC', editions: { 'may-2027': 'May 2027' } } },
      forms: { 'fx-bc-timed': { number: 1 } },
    });
    const generated = await readCompiledPlan(resolve(fixtures, 'fx-bc-timed'), 'exams/fx-bc-timed', display);
    expect(generated).toMatchObject({ id: 'calculus-bc/may-2027/fx-bc-timed', program_title: 'Calculus BC', edition_title: 'May 2027', number: 1 });
    // Through the catalogue script, the app's reader and Home's model, as a student meets it.
    const [entry] = readPlanCatalogue(run(catalogueScript({ schema_version: 1, exams: [] }, [generated])).planCatalogue);
    const model = homeModel({ exams: [], entries: [], packages: () => undefined, now: 0, plans: [{ ...entry, attempts: [] }] });
    expect(model.programs.map(program => [program.title, program.editions.map(edition => [edition.title, edition.exams.map(exam => exam.title)])]))
      .toEqual([['Calculus BC', [['May 2027', ['Practice Exam 1']]]]]);
  });

  it('names every development fixture\'s program and edition in words, and leaves the fixtures unnumbered', async () => {
    const display = await readPlanDisplay(resolve(fixtures, 'catalogue.json'));
    const entries = await Promise.all(FIXTURE_PLANS.map(form => readCompiledPlan(resolve(fixtures, form), `exams/${form}`, display)));
    for (const entry of entries) {
      const [program, edition] = entry.id.split('/');
      expect(entry.program_title, entry.id).toMatch(/^[A-Z][A-Za-z ,]+$/);
      expect(entry.program_title).not.toBe(program);
      expect(entry.edition_title, entry.id).toMatch(/^[A-Z][A-Za-z0-9 ]+$/);
      expect(entry.edition_title).not.toBe(edition);
      // A fixture is listed by its own plan title: Home's fallback for a form with no number.
      expect(entry.number, entry.id).toBeUndefined();
    }
  });

  it('refuses display input that does not fit, and a number used twice in one program and edition', async () => {
    for (const bad of [
      { programs: { cyber: { title: ' ' } } }, { programs: { cyber: { editions: { 1: '' } } } }, { forms: { 'fx-math': { number: 0 } } },
      { forms: { 'fx-math': { number: 1.5 } } }, { programs: { 'Not Kebab': { title: 'X' } } }, { extra: true }, [],
    ]) expect(() => planDisplay(bad), JSON.stringify(bad)).toThrow();
    const display = planDisplay({ forms: { 'fx-paper4': { number: 1 }, 'fx-branch': { number: 1 } } });
    const entries = await Promise.all(['fx-paper4', 'fx-branch'].map(form => readCompiledPlan(resolve(fixtures, form), `exams/${form}`, display)));
    expect(() => planCatalogue(entries, { release: false, developmentProfiles })).toThrow(/cyber\/1.*number 1/);
  });

  it('lists every plan in a development build and only release-allowlisted profiles in a release (#446)', () => {
    const entries = [
      { id: 'a', profile: 'cyber/1' }, { id: 'b', profile: 'calculus-bc/1' }, { id: 'c', profile: 'sat/1' },
      { id: 'd', profile: 'calculus-ab/1' }, { id: 'e', profile: 'fixture-paper/1' }, { id: 'f', profile: 'fixture-branch/1' },
    ];
    expect(planCatalogue(entries, { release: false, developmentProfiles })).toEqual({ listed: entries, dropped: [] });
    expect(planCatalogue(entries, { release: true, developmentProfiles })).toEqual({
      listed: [entries[0], entries[1], entries[2]], dropped: [entries[3], entries[4], entries[5]],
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

describe('figure files of a compiled plan (#448, ADR 0008)', () => {
  const made: string[] = [];
  afterEach(() => { for (const directory of made.splice(0)) rmSync(directory, { recursive: true, force: true }); });
  /** A copy of the compiled fx-figure plan to change. */
  const copy = () => {
    const work = mkdtempSync(join(tmpdir(), 'apcy-figures-'));
    made.push(work);
    const directory = join(work, 'fx-figure');
    cpSync(resolve(fixtures, 'fx-figure'), directory, { recursive: true });
    return directory;
  };

  it('reads a plan whose figure files match the manifest digests', async () => {
    const entry = await readCompiledPlan(resolve(fixtures, 'fx-figure'), 'exams/fx-figure');
    expect(entry).toMatchObject({ id: 'calculus-bc/may-2027/fx-figure', directory: 'exams/fx-figure', sections: 2 });
  });

  it.each([
    ['a changed byte', (directory: string) => appendFileSync(join(directory, 'figures/graph-single.svg'), ' '), /has SHA-256 [a-f0-9]{64}; the manifest names/],
    ['a missing file', (directory: string) => rmSync(join(directory, 'figures/graph-panels.svg')), /figures holds .*; the manifest lists/],
    ['a file it does not list', (directory: string) => writeFileSync(join(directory, 'figures/extra.svg'), '<svg/>'), /figures holds .*extra\.svg/],
    ['a symbolic link in place of a file', (directory: string) => {
      const target = join(directory, '..', 'graph-single.svg');
      cpSync(join(directory, 'figures/graph-single.svg'), target);
      rmSync(join(directory, 'figures/graph-single.svg'));
      symlinkSync(target, join(directory, 'figures/graph-single.svg'));
    }, /graph-single\.svg must be a regular file/],
    ['a symbolic link in place of the directory', (directory: string) => {
      const target = join(directory, '..', 'elsewhere');
      cpSync(join(directory, 'figures'), target, { recursive: true });
      rmSync(join(directory, 'figures'), { recursive: true });
      symlinkSync(target, join(directory, 'figures'));
    }, /figures must be a directory, not a link or a file/],
  ])('refuses %s', async (_name, change, message) => {
    const directory = copy();
    change(directory);
    await expect(readCompiledPlan(directory, 'exams/fx-figure')).rejects.toThrow(message);
  });

  it('refuses a figures directory beside a plan that lists none', async () => {
    const work = mkdtempSync(join(tmpdir(), 'apcy-figures-'));
    made.push(work);
    const directory = join(work, 'fx-math');
    cpSync(resolve(fixtures, 'fx-math'), directory, { recursive: true });
    await expect(readCompiledPlan(directory, 'exams/fx-math')).resolves.toMatchObject({ id: 'cyber/1/fx-math' });
    mkdirSync(join(directory, 'figures'));
    await expect(readCompiledPlan(directory, 'exams/fx-math')).rejects.toThrow(/figures must not exist/);
  });
});
