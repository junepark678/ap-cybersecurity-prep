// Does the app take in a package the way `apcy validate` does?
//
// For every sample in schemas/samples/verdicts.json this runs two things and compares what they
// decide: `apcy validate` (the repository's validator, in Python) and the app's ingest of the same
// package. Neither verdict is written down in this file; both are computed, and the verdicts file is
// only a cross-check on the Python side.
//
// "The app's ingest" is the whole path a package takes into the app, because no single piece of it
// can see everything. Each stage exists because something below it cannot do that stage's job:
//
//   1. duplicate keys   Text is parsed by `JSON.parse`, which keeps the last of two equal keys and says
//                       nothing. By the time the loader holds a package the repetition is gone, so the
//                       check has to run on the file's text. That is build time (strict-json.ts); the
//                       browser never sees the text.
//   2. the loader       The real createExamDataLoader: envelope, version, hash, then shape (generated
//                       standalone validators) and referential rules. This is the code that runs in the
//                       browser, driven with the data files the build would write.
//   3. figure files     A figure block names an SVG that is a separate file. The loader cannot know
//                       whether it exists; the build copies it into dist/exams/<id>/figures and fails
//                       when it is absent. Here that is a filesystem check next to the package.
//
// Record directories are the one place the app and `apcy validate` are meant to disagree, see
// KNOWN_DIVERGENCES.
import { execFile } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { promisify } from 'node:util';
import { describe, expect, it } from 'vitest';
import { createExamDataLoader, ExamDataError } from '../src/content/loader';
import { figureSources } from '../src/content/semantic';
import { findDuplicateKey } from '../src/content/strict-json';
import { entryFor, envelope, filesFor, memorySource, readRepoJson, repoRoot } from '../src/content/test-support';

const run = promisify(execFile);
// Whatever `uv` is first on PATH, or the one named by UV_BIN. No path is assumed.
const uv = process.env.UV_BIN ?? 'uv';

interface Sample {
  file: string;
  schema: 'exam-package' | 'exam-package-questions' | 'exam';
  valid: boolean;
  error_field?: string;
  check_files?: boolean;
}
const verdicts = readRepoJson('schemas/samples/verdicts.json') as { samples: Sample[] };
const samplesDir = `${repoRoot}schemas/samples`;

// ---------------------------------------------------------------------------------------------
// The two sides
// ---------------------------------------------------------------------------------------------

/** The repository validator's verdict on a file or an exam directory. */
async function apcyValidate(target: string): Promise<{ accepted: boolean; output: string }> {
  try {
    const { stdout } = await run(uv, ['run', '--locked', 'apcy', 'validate', target], { cwd: repoRoot });
    return { accepted: true, output: stdout };
  } catch (error) {
    const failure = error as { code?: unknown; stdout?: string; stderr?: string };
    // exit status 1 is "found problems"; anything else (no uv, usage error) is not a verdict
    if (failure.code !== 1) throw new Error(`could not run \`${uv} run apcy validate ${target}\` (set UV_BIN if uv is not on PATH): ${String(error)}`);
    return { accepted: false, output: `${failure.stdout ?? ''}${failure.stderr ?? ''}` };
  }
}

type Stage = 'not-json' | 'duplicate-key' | 'loader' | 'figures' | 'accepted';
interface Ingest { stage: Stage; problems: { path: string; reason: string }[] }

/** What the build and the app do with one package file. `schema` says which kind of file it is. */
async function ingest(packagePath: string, schema: Sample['schema']): Promise<Ingest> {
  const text = readFileSync(packagePath, 'utf8');
  let duplicate;
  try { duplicate = findDuplicateKey(text); } catch { return { stage: 'not-json', problems: [] }; }
  if (duplicate) return { stage: 'duplicate-key', problems: [{ path: duplicate.path, reason: duplicate.key }] };
  const pack = JSON.parse(text) as Record<string, any>;

  // A full package becomes two files, as in the build. A question-only file is already one: its
  // content goes in whole, so an answers object left inside it stays inside it and can be refused.
  const entry = entryFor(pack);
  const files = schema === 'exam-package' ? filesFor(pack)
    : { [entry.questions]: envelope('questions', entry.id, pack.exam_hash, pack.schema_version, pack) };
  const loader = createExamDataLoader(memorySource(files).source);
  try {
    await loader.questions(entry);
    if (schema === 'exam-package') await loader.answers(entry);
  } catch (error) {
    if (!(error instanceof ExamDataError)) throw error;
    return { stage: 'loader', problems: error.problems.length ? [...error.problems] : [{ path: '', reason: error.message }] };
  }

  const missing = figureSources(pack).filter((figure) => !existsSync(resolve(dirname(packagePath), figure.src)));
  if (missing.length) return { stage: 'figures', problems: missing.map((figure) => ({ path: figure.path, reason: figure.src })) };
  return { stage: 'accepted', problems: [] };
}

// ---------------------------------------------------------------------------------------------
// Parity
// ---------------------------------------------------------------------------------------------

/**
 * Samples on which the app is meant to accept what `apcy validate` rejects, and why.
 *
 * An exam directory holds YAML records and a package.json compiled from them. `apcy validate`
 * rejects smp-stale because package.json no longer matches a fresh assembly of its records: an item
 * changed after the package was built. The app has no records and, by decision, never computes a hash
 * (0001 section 4): it takes package.json as it is, and the package on its own is sound. Catching a
 * stale package is the job of `apcy validate` (and `apcy compile`), run before the app is built.
 * Listing it here keeps the disagreement explicit: if the app began to reject it, or Python to accept
 * it, this test would fail and the entry would have to be reconsidered.
 */
const KNOWN_DIVERGENCES: Record<string, { reason: string; pythonSays: RegExp }> = {
  'invalid/smp-stale': { reason: 'package.json is stale against its records; only apcy sees the records', pythonSays: /package\.json: \(file\): package\.json is stale/ }
};

describe('schema samples: app ingest against apcy validate', () => {
  for (const sample of verdicts.samples) {
    it(sample.file, async () => {
      const isDirectory = sample.schema === 'exam';
      const path = resolve(samplesDir, sample.file);
      const python = await apcyValidate(path);
      // The verdicts file is the repository's own statement of what is right; the validator must agree with it.
      expect(python.accepted, `apcy validate disagrees with verdicts.json for ${sample.file}`).toBe(sample.valid);

      // For an exam directory the app is given what it is given in a build: the compiled package.json.
      const app = await ingest(isDirectory ? resolve(path, 'package.json') : path, isDirectory ? 'exam-package' : sample.schema);

      const divergence = KNOWN_DIVERGENCES[sample.file];
      if (divergence) {
        expect(isDirectory, 'only a record directory may differ').toBe(true);
        expect(app.stage, divergence.reason).toBe('accepted');
        expect(python.accepted).toBe(false);
        expect(python.output).toMatch(divergence.pythonSays);
        return;
      }
      expect(app.stage === 'accepted', `app ingest stopped at '${app.stage}': ${JSON.stringify(app.problems.slice(0, 3))}`).toBe(python.accepted);

      // Where both refuse, they should refuse for the same reason: the field the verdicts file names
      // is the field the app reports. Load-time failures have no field, and Python files them under (file).
      if (!sample.valid && sample.error_field) {
        if (app.stage === 'not-json' || app.stage === 'duplicate-key') expect(sample.error_field).toBe('(file)');
        else expect(app.problems.map((problem) => problem.path), `where ${sample.file} should be refused`).toContainEqual(expect.stringMatching(new RegExp(`^${escape(sample.error_field)}`)));
      }
    });
  }

  it('lists exactly the divergences documented above, no more', async () => {
    const found: string[] = [];
    for (const sample of verdicts.samples) {
      const path = resolve(samplesDir, sample.file);
      const isDirectory = sample.schema === 'exam';
      const app = await ingest(isDirectory ? resolve(path, 'package.json') : path, isDirectory ? 'exam-package' : sample.schema);
      if ((app.stage === 'accepted') !== sample.valid) found.push(sample.file);
    }
    expect(found).toEqual(Object.keys(KNOWN_DIVERGENCES));
  });
});

const escape = (text: string) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

describe('the committed fixture exams, as record directories', () => {
  // Here a record directory and its compiled package agree, so the app and `apcy validate` both accept.
  for (const id of ['fx-mini', 'fx-full']) {
    it(`${id}`, async () => {
      const directory = resolve(repoRoot, 'exams/fixtures', id);
      expect((await apcyValidate(directory)).accepted).toBe(true);
      expect((await ingest(resolve(directory, 'package.json'), 'exam-package')).stage).toBe('accepted');
    });
  }
});

describe('what each stage of ingest is for', () => {
  const sample = (name: string) => resolve(samplesDir, name);

  it('duplicate keys cannot be seen once a package is parsed, so the text is checked before it is', async () => {
    // A valid package with break_minutes written twice, to the same value. Parsed, it is indistinguishable
    // from the clean package, and the loader (rightly) accepts it: there is nothing left to refuse.
    const clean = readFileSync(sample('valid/full.json'), 'utf8');
    const repeated = clean.replace(/^(\s*)("break_minutes": \d+,)$/m, '$1$2\n$1$2');
    expect(repeated).not.toBe(clean);
    const collapsed = JSON.parse(repeated) as Record<string, any>;
    expect(collapsed).toEqual(JSON.parse(clean));
    const loader = createExamDataLoader(memorySource(filesFor(collapsed)).source);
    await loader.questions(entryFor(collapsed));
    // `apcy validate` refuses the text, and so does the ingest check that runs on it.
    const directory = await mkdtemp(join(tmpdir(), 'apcy-dup-'));
    try {
      const file = join(directory, 'package.json'); // this name makes apcy read it as a package
      await writeFile(file, repeated);
      expect((await apcyValidate(file)).accepted).toBe(false);
      expect((await ingest(file, 'exam-package')).stage).toBe('duplicate-key');
    } finally {
      await rm(directory, { recursive: true, force: true });
    }
  });

  it('refuses the repository’s duplicate-key samples at that stage, at any depth, as apcy does', async () => {
    for (const name of ['invalid/duplicate-key.json', 'invalid/duplicate-key-nested.json']) {
      expect((await ingest(sample(name), 'exam-package')).stage, name).toBe('duplicate-key');
      expect((await apcyValidate(sample(name))).output, name).toMatch(/repeated key/);
    }
  });

  it('a figure file cannot be seen by the loader: it accepts the missing-figure package, the file check does not', async () => {
    const path = sample('invalid/missing-figure.json');
    const pack = JSON.parse(readFileSync(path, 'utf8')) as Record<string, any>;
    const entry = entryFor(pack);
    const loader = createExamDataLoader(memorySource(filesFor(pack)).source);
    await loader.questions(entry); // the shape is sound, so the loader accepts it
    expect((await ingest(path, 'exam-package')).stage).toBe('figures');
    expect((await apcyValidate(path)).accepted).toBe(false);
    // and the same package, once its figure exists beside it, is accepted by both
    expect((await ingest(sample('valid/with-figure.json'), 'exam-package')).stage).toBe('accepted');
    expect((await apcyValidate(sample('valid/with-figure.json'))).accepted).toBe(true);
  });

  it('a figure source can only be a file inside the package’s own figures folder', () => {
    // The schema fixes the form of `src` (figures/<name>.svg). Nothing a package says can point
    // outside it, so a figure can never be a remote address (the content policy would block one) or a path out of dist/exams.
    const schema = readRepoJson('schemas/blocks.schema.json');
    expect(schema.$defs.figure.properties.src.pattern).toBe('^figures/[a-z0-9][a-z0-9._-]*\\.svg$');
    const pack = JSON.parse(readFileSync(sample('valid/with-figure.json'), 'utf8')) as Record<string, any>;
    const figure = figureSources(pack);
    expect(figure.length).toBeGreaterThan(0);
    expect(figure.every(({ src }) => /^figures\/[a-z0-9][a-z0-9._-]*\.svg$/.test(src))).toBe(true);
  });

  it('a stale package is not the app’s to catch: it accepts smp-stale and says why that is fine', async () => {
    const stale = await ingest(resolve(sample('invalid/smp-stale'), 'package.json'), 'exam-package');
    expect(stale.stage).toBe('accepted');
    expect((await apcyValidate(sample('invalid/smp-stale'))).output).toMatch(KNOWN_DIVERGENCES['invalid/smp-stale'].pythonSays);
  });
});
