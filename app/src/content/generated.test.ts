import { readFileSync } from 'node:fs';
import { runInContext, createContext } from 'node:vm';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';
import { describe, expect, it } from 'vitest';
// @ts-expect-error The generator is plain Node JavaScript shared with `pnpm gen`.
import { schemaDigest } from '../../scripts/gen.mjs';
import { SCHEMA_SHA256, SCHEMA_VERSION } from './generated/info';
import { entryFor, filesFor, readRepoJson } from './test-support';

const appRoot = fileURLToPath(new URL('../../', import.meta.url));
const generated = (name: string) => readFileSync(new URL(`./generated/${name}`, import.meta.url), 'utf8');

describe('generated folder', () => {
  it('was made from the schemas as they are now (run `pnpm gen` after changing schemas/)', async () => {
    expect(SCHEMA_SHA256).toBe(await schemaDigest());
  });

  it('expects the schema_version the schemas define', () => {
    expect(SCHEMA_VERSION).toBe(readRepoJson('schemas/common.schema.json').$defs.schema_version.const);
  });

  it('keeps the validators free of imports, so the one bundle holds everything they need', () => {
    expect(generated('validators.js')).not.toMatch(/^\s*import\s/m);
    // (The helpers keep a `.code` string that mentions require; only a call outside a string counts.)
    expect(generated('validators.js')).not.toMatch(/(?<![\w$'".])require\(/);
  });
});

// The shipped policy refuses string evaluation (script-src 'self', no 'unsafe-eval'). V8 can refuse
// it too: a context created with codeGeneration.strings = false throws EvalError from `eval` and from
// the Function constructor, which is what a browser does under that policy.
const CODE_GENERATION_OFF = { codeGeneration: { strings: false, wasm: false } };
const EVAL_IN_CODE = /\bnew\s+Function\b|\beval\s*\(|(?<![.\w$])Function\s*\(/;

async function bundle(contents: string, globalName: string): Promise<string> {
  const result = await build({
    stdin: { contents, resolveDir: appRoot, loader: 'ts' },
    bundle: true, format: 'iife', globalName, target: ['es2020', 'safari16.4', 'chrome111'], write: false, logLevel: 'silent'
  });
  return result.outputFiles[0].text;
}

describe('no run-time code evaluation (content security policy)', () => {
  it('has no eval or Function constructor anywhere in the generated validators', () => {
    expect(generated('validators.js')).not.toMatch(EVAL_IN_CODE);
  });

  it('has none in the whole loader bundle either, helpers and catalogue included', async () => {
    const code = await bundle("export * from './src/content/loader';", 'Loader');
    expect(code).not.toMatch(EVAL_IN_CODE);
  });

  it('can tell the difference: a compiled Ajv validator does fail where the standalone ones do not', async () => {
    // Control for the tests below. This is what the loader did before: build a validator at run time.
    const code = await bundle("import Ajv from 'ajv/dist/2020.js'; export const compileAtRunTime = () => new Ajv().compile({ type: 'string' });", 'Old');
    const context = createContext({}, CODE_GENERATION_OFF);
    // The error is the context's own EvalError, so it is recognised by name, not by `instanceof`.
    const refused = (source: string) => {
      try { runInContext(source, context); } catch (error) { return `${(error as Error).name}: ${(error as Error).message}`; }
      return 'not refused';
    };
    const policy = 'EvalError: Code generation from strings disallowed for this context';
    expect(refused('eval("1")')).toBe(policy);
    expect(refused('new Function("return 1")')).toBe(policy);
    runInContext(code, context);
    expect(refused('Old.compileAtRunTime()')).toBe(policy);
    // Without the restriction the same call works, so the failure above is the restriction's doing.
    const unrestricted = createContext({});
    runInContext(code, unrestricted);
    expect(typeof runInContext('Old.compileAtRunTime()', unrestricted)).toBe('function');
  });

  it('runs the real loader bundle under that restriction and gives the repository validator’s verdicts', async () => {
    const code = await bundle("export * from './src/content/loader';", 'Loader');
    const context = createContext({}, CODE_GENERATION_OFF);
    runInContext(code, context);
    const run = (source: string, input: unknown) => {
      context.input = JSON.stringify(input);
      return JSON.parse(runInContext(`JSON.stringify(${source}(JSON.parse(input)))`, context) as string) as { path: string; reason: string }[];
    };
    expect(run('Loader.checkExamPackage', readRepoJson('schemas/samples/valid/full.json'))).toEqual([]);
    expect(run('Loader.checkExamPackage', readRepoJson('exams/fixtures/fx-full/package.json'))).toEqual([]);
    const missing = run('Loader.checkExamPackage', readRepoJson('schemas/samples/invalid/missing-option.json'));
    expect(missing.map((problem) => problem.path)).toContain('section1.questions[0].options');
    const leak = run('Loader.checkExamQuestions', readRepoJson('schemas/samples/invalid/questions-only-leak-key.json'));
    expect(leak.map((problem) => problem.path)).toContain('section1.questions[0]');
  });

  it('loads an exam end to end under that restriction', async () => {
    const code = await bundle("export * from './src/content/loader';", 'Loader');
    const context = createContext({}, CODE_GENERATION_OFF);
    runInContext(code, context);
    const pack = readRepoJson('exams/fixtures/fx-mini/package.json');
    context.filesJson = JSON.stringify(filesFor(pack));
    context.entryJson = JSON.stringify(entryFor(pack));
    const outcome = await (runInContext(`
      (async () => {
        const files = JSON.parse(filesJson), entry = JSON.parse(entryJson);
        const loader = Loader.createExamDataLoader({ load: async (path) => files[path], forget() {} });
        const questions = await loader.questions(entry);
        const answers = await loader.answers(entry);
        return JSON.stringify({ questions: questions.section1.questions.length, keys: answers.keys.length });
      })()`, context) as Promise<string>);
    expect(JSON.parse(outcome)).toEqual({ questions: 8, keys: 8 });
  });
});
