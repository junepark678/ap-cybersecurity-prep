import { describe, expect, it } from 'vitest';
import {
  ExamDataError, browserScriptEnvironment, checkExamPackage, checkExamQuestions, createExamDataLoader, loadScript, scriptSource
} from './loader';
import { entryFor, envelope, fakeDocument, fakeEnvironment, filesFor, flush, gatedEnvironment, keysFor, memorySource, readRepoJson } from './test-support';
import type { CatalogueEntry } from './types';

type Json = Record<string, any>;

const sample = readRepoJson('schemas/samples/valid/full.json');
const fixtures = { 'fx-mini': readRepoJson('exams/fixtures/fx-mini/package.json'), 'fx-full': readRepoJson('exams/fixtures/fx-full/package.json') };

/** The error a promise rejects with; fails the test if it resolves. */
async function refusal(promise: Promise<unknown>): Promise<ExamDataError> {
  try { await promise; } catch (error) { expect(error).toBeInstanceOf(ExamDataError); return error as ExamDataError; }
  throw new Error('expected the load to be refused');
}

describe('schema version', () => {
  it.each(['format', 'schema_version', 'kind', 'exam_id', 'exam_hash'])('refuses malformed %s without coercing JSON objects', async field => {
    const files = filesFor(sample);
    const entry = entryFor(sample);
    const malformed = { ...files[entry.questions], [field]: { toString: null } };
    const loader = createExamDataLoader(memorySource({ ...files, [entry.questions]: malformed }).source);
    const error = await refusal(loader.questions(entry));
    expect(error.message).toContain('invalid value');
    expect(error.message).toContain('expected');
  });

  it('reports a malformed version consistently in packages and question payloads', async () => {
    const schema_version = [{ toString: null }];
    const problems = [{ path: 'schema_version', reason: 'Unsupported schema version (invalid value); expected 1.' }];
    expect(checkExamPackage({ schema_version })).toEqual(problems);
    expect(checkExamQuestions({ schema_version })).toEqual(problems);
    const files = filesFor(sample);
    const entry = entryFor(sample);
    const file = files[entry.questions];
    const malformed = { ...file, payload: { ...file.payload, schema_version } };
    const loader = createExamDataLoader(memorySource({ ...files, [entry.questions]: malformed }).source);
    const error = await refusal(loader.questions(entry));
    expect(error.code).toBe('unsupported-version');
    expect(error.message).toBe(problems[0].reason);
  });

  it('names the expected version when a package carries an unknown one', () => {
    const unsupported = [{ path: 'schema_version', reason: 'Unsupported schema version 99; expected 1.' }];
    expect(checkExamPackage({ schema_version: 99 })).toEqual(unsupported);
    expect(checkExamQuestions({ schema_version: 99 })).toEqual(unsupported);
  });

  it('refuses an envelope and a payload that each carry the wrong version, with the same message', async () => {
    const files = filesFor(sample);
    const entry = entryFor(sample);
    const wrongEnvelope = { ...files[entry.questions], schema_version: 2 };
    const fromEnvelope = await refusal(createExamDataLoader(memorySource({ ...files, [entry.questions]: wrongEnvelope }).source).questions(entry));
    expect(fromEnvelope.code).toBe('unsupported-version');
    expect(fromEnvelope.message).toBe('Unsupported schema version 2; expected 1.');

    const wrongPayload = { ...files[entry.questions], payload: { ...files[entry.questions].payload, schema_version: 3 } };
    const fromPayload = await refusal(createExamDataLoader(memorySource({ ...files, [entry.questions]: wrongPayload }).source).questions(entry));
    expect(fromPayload.code).toBe('unsupported-version');
    expect(fromPayload.message).toBe('Unsupported schema version 3; expected 1.');
  });
});

describe('loadScript: how a data script can fail', () => {
  it('returns what the script registered', async () => {
    const env = fakeEnvironment((_path, registry) => { registry.k = { ok: true }; });
    await expect(loadScript('exams/a.js', 'k', env)).resolves.toEqual({ ok: true });
    expect(env.injected).toEqual(['exams/a.js']);
  });

  it('refuses a script that loads but does not register its key', async () => {
    // The desktop host answers a missing file with index.html, which fires `load`, so the load
    // event proves nothing: only the key does.
    const env = fakeEnvironment(() => undefined);
    const error = await refusal(loadScript('exams/a.js', 'a/questions', env));
    expect(error.code).toBe('not-registered');
    expect(error.message).toBe('The exam data file exams/a.js loaded but did not register a/questions.');
  });

  it('refuses a script that fires error', async () => {
    const env = fakeEnvironment(() => { throw new Error('network'); });
    const error = await refusal(loadScript('exams/a.js', 'a/questions', env));
    expect(error.code).toBe('script-failed');
    expect(error.message).toBe('The exam data file exams/a.js could not be loaded.');
  });

  it('refuses a key that is already registered, without injecting a second script', async () => {
    const env = fakeEnvironment(() => undefined, { 'a/questions': { old: true } });
    const error = await refusal(loadScript('exams/a.js', 'a/questions', env));
    expect(error.code).toBe('duplicate');
    expect(error.message).toBe('Exam data a/questions was registered more than once.');
    expect(env.injected).toEqual([]);
  });

  it('is not fooled by an inherited property', async () => {
    const env = fakeEnvironment(() => undefined);
    const error = await refusal(loadScript('exams/a.js', 'toString', env));
    expect(error.code).toBe('not-registered');
  });
});

describe('browserScriptEnvironment', () => {
  it('resolves on load and removes the script element', async () => {
    const { doc, appended } = fakeDocument(() => 'load');
    const win = { APCY_DATA: undefined as Record<string, unknown> | undefined };
    const env = browserScriptEnvironment(doc, win);
    await env.inject('exams/a.js');
    expect(appended).toMatchObject([{ src: 'exams/a.js', removed: true }]);
    expect(win.APCY_DATA).toBe(env.registry); // the page-wide global is created on first use
  });

  it('rejects on error and removes the script element', async () => {
    const { doc, appended } = fakeDocument(() => 'error');
    await expect(browserScriptEnvironment(doc, {}).inject('exams/a.js')).rejects.toThrow('exams/a.js');
    expect(appended[0].removed).toBe(true);
  });

  it('makes the desktop missing-file case a catalogue error: load fires, nothing is registered', async () => {
    const { doc } = fakeDocument(() => 'load');
    const error = await refusal(loadScript('exams/a.js', 'a/questions', browserScriptEnvironment(doc, {})));
    expect(error.code).toBe('not-registered');
  });
});

describe('loading real exams', () => {
  for (const [id, pack] of Object.entries(fixtures)) {
    it(`accepts the ${id} fixture, questions then answers, and never asks for answers early`, async () => {
      const entry = entryFor(pack);
      const { source, requested } = memorySource(filesFor(pack));
      const loader = createExamDataLoader(source);
      const questions = await loader.questions(entry);
      expect(questions.section1.questions).toHaveLength(entry.question_count);
      expect('answers' in questions).toBe(false);
      expect(requested).toEqual([entry.questions]);
      const answers = await loader.answers(entry);
      expect(answers.keys).toHaveLength(entry.question_count);
      expect(requested).toEqual([entry.questions, entry.answers]);
    });
  }

  it('accepts the sample package through the shared loader and the plain check functions alike', async () => {
    expect(checkExamPackage(sample)).toEqual([]);
    const { answers: _answers, ...questionPart } = sample;
    expect(checkExamQuestions(questionPart)).toEqual([]);
    const entry = entryFor(sample);
    const loader = createExamDataLoader(memorySource(filesFor(sample)).source);
    expect((await loader.questions(entry)).exam).toBe('smp-min');
  });

  it('serves a second request from memory instead of loading the file again', async () => {
    const entry = entryFor(sample);
    const { source, requested } = memorySource(filesFor(sample));
    const loader = createExamDataLoader(source);
    const [first, second] = await Promise.all([loader.questions(entry), loader.questions(entry)]);
    expect(await loader.questions(entry)).toBe(first);
    expect(second).toBe(first);
    expect(requested).toEqual([entry.questions]);
  });

  it('does not report a duplicate for a second load that goes through the real registry', async () => {
    const entry = entryFor(sample);
    const files = filesFor(sample);
    const env = fakeEnvironment((path, registry) => { registry[path === entry.questions ? `${entry.id}/questions` : `${entry.id}/answers`] = files[path]; });
    const loader = createExamDataLoader(scriptSource(env));
    await loader.questions(entry);
    await loader.questions(entry);
    expect(env.injected).toEqual([entry.questions]);
  });
});

describe('envelope checks', () => {
  const entry = entryFor(sample);
  const files = filesFor(sample);
  const questionsFile = files[entry.questions];
  const attempt = (changed: Json, wanted: CatalogueEntry = entry) =>
    refusal(createExamDataLoader(memorySource({ ...files, [entry.questions]: changed }).source).questions(wanted));

  it('refuses a registration that is not an envelope', async () => {
    expect((await attempt(null as unknown as Json)).code).toBe('envelope-shape');
    expect((await attempt([] as unknown as Json)).code).toBe('envelope-shape');
  });

  it('refuses an unknown envelope format', async () => {
    const error = await attempt({ ...questionsFile, format: 2 });
    expect(error.code).toBe('envelope-format');
    expect(error.message).toBe('Exam data smp-min/questions uses data format 2; expected 1.');
  });

  it('refuses an answers file served where questions were asked for', async () => {
    const error = await attempt(files[entry.answers]);
    expect(error.code).toBe('envelope-kind');
    expect(error.message).toBe('Exam data smp-min/questions is a answers file; expected questions.');
  });

  it('refuses another exam’s data', async () => {
    const error = await attempt({ ...questionsFile, exam_id: 'other-exam' });
    expect(error.code).toBe('envelope-exam');
    expect(error.message).toContain('belongs to exam other-exam; expected smp-min');
  });

  it('refuses data whose hash is not the catalogue’s', async () => {
    const error = await attempt(questionsFile, { ...entry, hash: 'f'.repeat(64) });
    expect(error.code).toBe('envelope-hash');
    expect(error.message).toContain(`carries hash ${sample.exam_hash}; expected ${'f'.repeat(64)}`);
  });

  it('refuses a payload that disagrees with its own envelope about the exam id or hash', async () => {
    const otherHash = 'e'.repeat(64);
    const hash = await attempt({ ...questionsFile, payload: { ...questionsFile.payload, exam_hash: otherHash } });
    expect(hash.code).toBe('envelope-disagrees');
    expect(hash.message).toBe('Exam data smp-min/questions disagrees with its own envelope about the exam hash.');
    const id = await attempt({ ...questionsFile, payload: { ...questionsFile.payload, exam: 'smp-other' } });
    // ids in questions are derived from the exam id, so this payload is refused for them first.
    expect(id.code).toBe('payload-invalid');
    expect(id.problems.map((problem) => problem.path)).toContain('section1.questions[0].id');
  });

  it('refuses a catalogue that miscounts the questions', async () => {
    const error = await attempt(questionsFile, { ...entry, question_count: 99 });
    expect(error.code).toBe('catalogue-count');
    expect(error.message).toBe('The catalogue lists 99 questions for smp-min, but the exam holds 3.');
  });

  it('forgets a registration it refused, so a retry reports the real fault and not a duplicate', async () => {
    const bad = { ...questionsFile, payload: { ...questionsFile.payload, title: 7 } };
    const env = fakeEnvironment((_path, registry) => { registry['smp-min/questions'] = bad; });
    const loader = createExamDataLoader(scriptSource(env));
    const first = await refusal(loader.questions(entry));
    const second = await refusal(loader.questions(entry));
    expect(first.code).toBe('payload-invalid');
    expect(second.code).toBe('payload-invalid');
    expect(env.injected).toHaveLength(2);
    expect(env.registry).not.toHaveProperty('smp-min/questions'); // refused data does not stay registered
  });
});

describe('payload messages', () => {
  const entry = entryFor(sample);
  const refuse = (files: Record<string, unknown>) => refusal(createExamDataLoader(memorySource(files).source).questions(entry));

  it('names the field and what is wrong in catalogue wording, not the validator’s', async () => {
    const files = filesFor(sample);
    const payload = JSON.parse(JSON.stringify(files[entry.questions].payload));
    delete payload.section1.questions[0].options.B;
    const error = await refuse({ ...files, [entry.questions]: { ...files[entry.questions], payload } });
    expect(error.code).toBe('payload-invalid');
    expect(error.message).toBe('Exam data smp-min/questions is invalid at section1.questions[0].options: the field B is missing.');
    expect(error.message).not.toContain('must have required');
  });

  it('reports a referential fault with its own path', async () => {
    const files = filesFor(sample);
    const payload = JSON.parse(JSON.stringify(files[entry.questions].payload));
    payload.section1.questions[0].number = 2;
    const error = await refuse({ ...files, [entry.questions]: { ...files[entry.questions], payload } });
    expect(error.problems).toContainEqual({ path: 'section1.questions[0].number', reason: 'Expected question number 1, found 2.' });
  });
});

describe('questions never carry answers', () => {
  // Each of these is a question file with one answer-side field left in. The question-only schema
  // closes every object, so the field is refused wherever it sits.
  const leaks: [string, string][] = [
    ['key', 'questions-only-leak-key.json'],
    ['explanation', 'questions-only-leak-explanation.json'],
    ['option evidence', 'questions-only-leak-option-evidence.json'],
    ['skill', 'questions-only-leak-skill.json'],
    ['learning objective', 'questions-only-leak-lo.json'],
    ['review note', 'questions-only-leak-review-note.json'],
    ['difficulty', 'questions-only-leak-difficulty.json']
  ];
  for (const [name, file] of leaks) {
    it(`refuses a question file that leaks a ${name}`, async () => {
      const leaky = readRepoJson(`schemas/samples/invalid/${file}`);
      const entry = entryFor(leaky);
      const error = await refusal(createExamDataLoader(memorySource(filesFor(leaky)).source).questions(entry));
      expect(error.code).toBe('payload-invalid');
      expect(error.problems.some((problem) => problem.reason.includes('is not allowed here'))).toBe(true);
    });
  }

  it('refuses a question file that carries a whole answers object', async () => {
    const entry = entryFor(sample);
    const files = filesFor(sample);
    const withAnswers = { ...files[entry.questions], payload: { ...files[entry.questions].payload, answers: sample.answers } };
    const error = await refusal(createExamDataLoader(memorySource({ ...files, [entry.questions]: withAnswers }).source).questions(entry));
    expect(error.problems).toContainEqual({ path: '(whole file)', reason: 'the field answers is not allowed here' });
  });
});

describe('answer checks', () => {
  const pack = fixtures['fx-mini'];
  const entry = entryFor(pack);

  it('will not read answers before the questions are loaded, and does not request the file', async () => {
    const { source, requested } = memorySource(filesFor(pack));
    const error = await refusal(createExamDataLoader(source).answers(entry));
    expect(error.code).toBe('answers-before-questions');
    expect(error.message).toBe('The answers for fx-mini cannot be checked until its questions are loaded.');
    expect(requested).toEqual([]);
  });

  it('refuses a questions file served as the answers', async () => {
    const files = filesFor(pack);
    const loader = createExamDataLoader(memorySource({ ...files, [entry.answers]: files[entry.questions] }).source);
    await loader.questions(entry);
    expect((await refusal(loader.answers(entry))).code).toBe('envelope-kind');
  });

  it('refuses answers from a different build of the exam than the loaded questions', async () => {
    const files = filesFor(pack);
    const otherBuild = 'd'.repeat(64);
    const loader = createExamDataLoader(memorySource({ ...files, [entry.answers]: { ...files[entry.answers], exam_hash: otherBuild } }).source);
    await loader.questions(entry);
    // the catalogue is updated to the other build between the two loads
    const error = await refusal(loader.answers({ ...entry, hash: otherBuild }));
    expect(error.code).toBe('answers-other-build');
    expect(error.message).toBe('The answers for fx-mini come from a different build of the exam than its questions.');
  });

  it('refuses answers whose hash is not the catalogue’s', async () => {
    const files = filesFor(pack);
    const loader = createExamDataLoader(memorySource({ ...files, [entry.answers]: { ...files[entry.answers], exam_hash: 'c'.repeat(64) } }).source);
    await loader.questions(entry);
    expect((await refusal(loader.answers(entry))).code).toBe('envelope-hash');
  });

  it('checks answers against the questions they belong to: a missing key is refused', async () => {
    const files = filesFor(pack);
    const answers = JSON.parse(JSON.stringify(files[entry.answers].payload));
    answers.keys.pop();
    const loader = createExamDataLoader(memorySource({ ...files, [entry.answers]: { ...files[entry.answers], payload: answers } }).source);
    await loader.questions(entry);
    const error = await refusal(loader.answers(entry));
    expect(error.code).toBe('payload-invalid');
    expect(error.problems.map((problem) => problem.path)).toContain('answers.keys');
    expect(error.problems[0].reason).toMatch(/^The question numbers 1, 2/);
  });

  it('checks answers against the questions: a cited row that does not exist is refused', async () => {
    const files = filesFor(pack);
    const answers = JSON.parse(JSON.stringify(files[entry.answers].payload));
    answers.scoring.parts[0].evidence_rows[0].row = 9999;
    const loader = createExamDataLoader(memorySource({ ...files, [entry.answers]: { ...files[entry.answers], payload: answers } }).source);
    await loader.questions(entry);
    const error = await refusal(loader.answers(entry));
    expect(error.problems).toContainEqual({ path: 'answers.scoring.parts[0].evidence_rows[0]', reason: expect.stringContaining('9999') });
  });

  it('drops loaded answers on release and loads them again afterwards', async () => {
    const files = filesFor(pack);
    const env = fakeEnvironment((path, registry) => { registry[path === entry.questions ? `${entry.id}/questions` : `${entry.id}/answers`] = files[path]; });
    const loader = createExamDataLoader(scriptSource(env));
    await loader.questions(entry);
    const first = await loader.answers(entry);
    expect(await loader.answers(entry)).toBe(first);
    loader.releaseAnswers(entry);
    expect(env.registry).not.toHaveProperty('fx-mini/answers');
    const again = await loader.answers(entry);
    expect(again).toEqual(first);
    expect(env.injected.filter((path) => path === entry.answers)).toHaveLength(2);
  });
});

// ---------------------------------------------------------------------------------------------
// Lifecycle: requests that overlap, fail, are retried, or outlive the thing they were for. These run
// the real fx-mini and fx-full packages through the real script source on a page whose scripts finish
// only when the test lets them, so the order of events is the test's and not the scheduler's.
// ---------------------------------------------------------------------------------------------

describe('request lifecycle', () => {
  const pack = fixtures['fx-mini'];
  const entry = entryFor(pack);
  /** The same exam as another build: only its hash differs, which is all the catalogue names a build by. */
  const rebuilt: Json = { ...pack, exam_hash: 'b'.repeat(64) };
  const rebuiltEntry = entryFor(rebuilt);
  const setup = (served: Record<string, unknown> = filesFor(pack)) => {
    const env = gatedEnvironment(served, keysFor(entry));
    return { env, served, loader: createExamDataLoader(scriptSource(env)) };
  };
  /** Questions loaded and answers still to ask for. */
  async function withQuestions() {
    const page = setup();
    const loading = page.loader.questions(entry);
    await flush();
    page.env.settle(entry.questions);
    await loading;
    return page;
  }
  const answerScripts = (env: { injected: string[] }) => env.injected.filter((path) => path === entry.answers).length;

  describe('a changed catalogue hash', () => {
    it('checks questions against the original request even if the caller mutates it', async () => {
      const { env, served, loader } = setup();
      const request = { ...entry };
      const pending = refusal(loader.questions(request));
      request.hash = rebuiltEntry.hash;
      Object.assign(served, filesFor(rebuilt));
      await flush();
      env.settle(entry.questions);
      expect((await pending).code).toBe('envelope-hash');
    });

    it('rejects a different answer build even when the request changes in flight', async () => {
      const { env, served, loader } = await withQuestions();
      const request = { ...entry };
      const pending = refusal(loader.answers(request));
      await flush();
      request.hash = rebuiltEntry.hash;
      Object.assign(served, filesFor(rebuilt));
      env.settle(entry.answers);
      expect((await pending).code).toBe('envelope-hash');
      const retry = refusal(loader.answers(entry));
      await flush();
      env.settle(entry.answers);
      expect((await retry).code).toBe('envelope-hash');
    });

    it('never serves cached answers for a build the loaded questions are not', async () => {
      const { env, loader } = await withQuestions();
      const first = loader.answers(entry);
      await flush();
      env.settle(entry.answers);
      await first;
      const before = env.injected.length;
      const error = await refusal(loader.answers(rebuiltEntry));
      expect(error.code).toBe('answers-other-build');
      expect(env.injected).toHaveLength(before); // refused from what is held; no file was asked for
      expect(await loader.answers(entry)).toBe(await first); // the build that is loaded is still served
    });

    it('starts the exam again from nothing when its questions are asked for under the new hash', async () => {
      const { env, served, loader } = await withQuestions();
      const old = loader.answers(entry);
      await flush();
      env.settle(entry.answers);
      await old;

      Object.assign(served, filesFor(rebuilt));
      const reloading = loader.questions(rebuiltEntry);
      expect(env.registry).not.toHaveProperty('fx-mini/answers'); // the old build's answers are gone at once
      await flush();
      env.settle(entry.questions);
      expect((await reloading).exam_hash).toBe(rebuilt.exam_hash);

      expect((await refusal(loader.answers(entry))).code).toBe('answers-other-build'); // the old hash no longer matches
      const fresh = loader.answers(rebuiltEntry);
      await flush();
      env.settle(entry.answers);
      expect(await fresh).toEqual(rebuilt.answers);
      expect((env.registry['fx-mini/answers'] as Json).exam_hash).toBe(rebuilt.exam_hash);
      expect(answerScripts(env)).toBe(2);
    });

    it('loads once for several callers that ask under the new hash at the same time', async () => {
      const { env, served, loader } = await withQuestions();
      Object.assign(served, filesFor(rebuilt));
      const calls = Promise.all([loader.questions(rebuiltEntry), loader.questions(rebuiltEntry), loader.questions(rebuiltEntry)]);
      await flush();
      expect(env.waiting(entry.questions)).toBe(1);
      env.settle(entry.questions);
      const [a, b, c] = await calls;
      expect(a).toBe(b);
      expect(b).toBe(c);
      expect(env.injected.filter((path) => path === entry.questions)).toHaveLength(2); // the old build, then the new one
    });

    it('replaces a request still in flight for the old build, and leaves only the new build registered', async () => {
      const { env, served, loader } = setup();
      const old = refusal(loader.questions(entry));
      await flush();
      const current = loader.questions(rebuiltEntry);
      await flush();
      expect(env.waiting(entry.questions)).toBe(1); // the new request waits for the old script to finish

      env.settle(entry.questions); // the old script arrives late, with the old build
      const replaced = await old;
      expect(replaced.code).toBe('superseded');
      expect(replaced.message).toBe('The request for exam data fx-mini/questions was replaced or released before it finished.');
      expect(env.registry).not.toHaveProperty('fx-mini/questions'); // the stale arrival was forgotten

      await flush();
      Object.assign(served, filesFor(rebuilt));
      env.settle(entry.questions);
      expect((await current).exam_hash).toBe(rebuilt.exam_hash);
      expect((env.registry['fx-mini/questions'] as Json).exam_hash).toBe(rebuilt.exam_hash);
    });

    it('tells a replaced request it was replaced even when its own script failed', async () => {
      const { env, loader } = setup();
      const old = refusal(loader.questions(entry));
      await flush();
      const current = loader.questions(rebuiltEntry);
      await flush();
      env.fail(entry.questions);
      expect((await old).code).toBe('superseded');
      await flush();
      env.fail(entry.questions);
      await expect(current).rejects.toMatchObject({ code: 'script-failed' });
    });

    it('replaces answers still in flight when their questions are loaded again for a new build', async () => {
      const { env, served, loader } = await withQuestions();
      const pending = refusal(loader.answers(entry));
      await flush();
      Object.assign(served, filesFor(rebuilt));
      const reloading = loader.questions(rebuiltEntry);
      env.settle(entry.answers); // the old build's answers arrive after the questions moved on
      expect((await pending).code).toBe('superseded');
      expect(env.registry).not.toHaveProperty('fx-mini/answers');
      await flush();
      env.settle(entry.questions);
      await reloading;
    });
  });

  describe('releasing answers', () => {
    it('does not leave a registration behind when answers are released while they load', async () => {
      const { env, loader } = await withQuestions();
      const pending = refusal(loader.answers(entry));
      await flush();
      expect(env.waiting(entry.answers)).toBe(1);
      loader.releaseAnswers(entry);
      env.settle(entry.answers); // the script lands after the release
      expect((await pending).code).toBe('superseded');
      expect(env.registry).not.toHaveProperty('fx-mini/answers');
    });

    it('serves the next request after such a release, without a duplicate and without a second script racing the first', async () => {
      const { env, loader } = await withQuestions();
      const pending = refusal(loader.answers(entry));
      await flush();
      loader.releaseAnswers(entry);
      const again = loader.answers(entry); // asked while the released script is still on its way
      await flush();
      expect(answerScripts(env)).toBe(1); // nothing new is injected until the old script is out of the way
      env.settle(entry.answers);
      expect((await pending).code).toBe('superseded');
      await flush();
      expect(answerScripts(env)).toBe(2);
      env.settle(entry.answers);
      const answers = await again;
      expect(answers.keys).toHaveLength(entry.question_count);
      expect(await loader.answers(entry)).toBe(answers);
      expect(answerScripts(env)).toBe(2);
    });

    it('lets a released request that fails report that it was released', async () => {
      const { env, loader } = await withQuestions();
      const pending = refusal(loader.answers(entry));
      await flush();
      loader.releaseAnswers(entry);
      env.fail(entry.answers);
      expect((await pending).code).toBe('superseded');
    });
  });

  describe('failure and retry', () => {
    it('does not remember a failed load: asking again loads the file again', async () => {
      const { env, loader } = setup();
      const failing = refusal(loader.questions(entry));
      await flush();
      env.fail(entry.questions);
      expect((await failing).code).toBe('script-failed');
      const retry = loader.questions(entry);
      await flush();
      expect(env.injected).toEqual([entry.questions, entry.questions]);
      env.settle(entry.questions);
      expect((await retry).section1.questions).toHaveLength(entry.question_count);
    });

    it('gives callers that ask while a load is failing the one failure, and the next caller a fresh load', async () => {
      const { env, loader } = setup();
      const both = [refusal(loader.questions(entry)), refusal(loader.questions(entry))];
      await flush();
      expect(env.injected).toEqual([entry.questions]);
      env.fail(entry.questions);
      expect((await Promise.all(both)).map((error) => error.code)).toEqual(['script-failed', 'script-failed']);
      const retry = loader.questions(entry);
      await flush();
      env.settle(entry.questions);
      await retry;
      expect(env.injected).toHaveLength(2);
    });

    it('retries answers after a failure while the questions stay loaded', async () => {
      const { env, loader } = await withQuestions();
      const failing = refusal(loader.answers(entry));
      await flush();
      env.fail(entry.answers);
      expect((await failing).code).toBe('script-failed');
      const retry = loader.answers(entry);
      await flush();
      env.settle(entry.answers);
      expect((await retry).keys).toHaveLength(entry.question_count);
      expect(env.injected.filter((path) => path === entry.questions)).toHaveLength(1);
    });

    it('forgets answers it refused, so the retry reports the real fault or loads the repaired file, not a duplicate', async () => {
      const { env, served, loader } = await withQuestions();
      const files = filesFor(pack);
      const broken = JSON.parse(JSON.stringify(files[entry.answers]));
      broken.payload.keys.pop();
      served[entry.answers] = broken;
      const first = refusal(loader.answers(entry));
      await flush();
      env.settle(entry.answers);
      expect((await first).code).toBe('payload-invalid');
      expect(env.registry).not.toHaveProperty('fx-mini/answers');

      const second = refusal(loader.answers(entry));
      await flush();
      env.settle(entry.answers);
      expect((await second).code).toBe('payload-invalid'); // the fault again, not 'duplicate'

      served[entry.answers] = files[entry.answers]; // the file is repaired
      const third = loader.answers(entry);
      await flush();
      env.settle(entry.answers);
      expect((await third).keys).toHaveLength(entry.question_count);
    });

    it('does not request answers whose questions failed to load', async () => {
      const { env, loader } = setup();
      const questions = refusal(loader.questions(entry));
      const answers = refusal(loader.answers(entry)); // asked while the questions are still loading
      await flush();
      env.fail(entry.questions);
      expect((await questions).code).toBe('script-failed');
      expect((await answers).code).toBe('answers-before-questions');
      expect(answerScripts(env)).toBe(0);
    });
  });

  it('keeps two exams apart: fx-mini and fx-full load, release and fail independently', async () => {
    const mini = entryFor(fixtures['fx-mini']);
    const full = entryFor(fixtures['fx-full']);
    const served = { ...filesFor(fixtures['fx-mini']), ...filesFor(fixtures['fx-full']) };
    const env = gatedEnvironment(served, { ...keysFor(mini), ...keysFor(full) });
    const loader = createExamDataLoader(scriptSource(env));
    const both = Promise.all([loader.questions(mini), loader.questions(full)]);
    await flush();
    env.settle(mini.questions);
    env.settle(full.questions);
    const [a, b] = await both;
    expect([a.section1.questions.length, b.section1.questions.length]).toEqual([mini.question_count, full.question_count]);

    const miniAnswers = loader.answers(mini);
    const fullAnswers = loader.answers(full);
    await flush();
    loader.releaseAnswers(mini);
    env.settle(mini.answers);
    env.settle(full.answers);
    expect((await refusal(miniAnswers)).code).toBe('superseded');
    expect((await fullAnswers).keys).toHaveLength(full.question_count);
    expect(env.registry).not.toHaveProperty('fx-mini/answers');
    expect(env.registry).toHaveProperty('fx-full/answers');
  });
});
