import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { scriptSource } from './loader';
import { checkVersionedPlan, createVersionedDataLoader, type VersionedCatalogueEntry } from './versioned';
import { fakeEnvironment, readRepoJson, repoRoot } from './test-support';

const BRANCH_HASH = '7b622df12d950e07d1ce0fbe721a8634bdd622b78b3fc6596232703da73fd798';
const cases = JSON.parse(readFileSync(join(repoRoot, 'tests/fixtures/plans/validation-cases.json'), 'utf8')) as {
  name: string;
  fixture: string;
  code: string | null;
  path?: (string | number)[];
  value?: unknown;
}[];

describe('shared authoring plan validation cases', () => {
  it.each(cases)('$name', ({ fixture, code, path, ...edit }) => {
    const plan = readRepoJson(fixture);
    if (path) {
      const container = path.slice(0, -1).reduce((value, key) => value[key], plan);
      const key = path[path.length - 1];
      if ('value' in edit) container[key] = edit.value;
      else delete container[key];
    }
    const problems = checkVersionedPlan(plan);
    if (code === null) expect(problems).toEqual([]);
    else expect(problems.map(problem => problem.code)).toContain(code);
  });

  it('compares branch tool values independently of object member order', () => {
    const plan = readRepoJson('exams/fixtures/fx-branch/plan.json');
    const { reference, calculator: { mode, onEnter } } = plan.modules[1].tools;
    plan.modules[1].tools = { reference, calculator: { onEnter, mode } };
    expect(checkVersionedPlan(plan)).toEqual([]);
  });
});

type Envelope = {
  exam_hash: string;
  payload: ReturnType<typeof readRepoJson>;
};

describe('compiled classic-script versioned packages', () => {
  let work: string;

  beforeAll(() => {
    work = mkdtempSync(join(tmpdir(), 'apcy-versioned-'));
    for (const form of ['fx-branch', 'fx-paper4']) {
      execFileSync('uv', ['run', '--offline', '--locked', 'apcy', 'compile-plan', `exams/fixtures/${form}`, '-o', join(work, form)], {
        cwd: repoRoot, stdio: 'pipe'
      });
    }
  }, 30_000);

  afterAll(() => {
    if (work) rmSync(work, { recursive: true, force: true });
  });

  function fixture(form = 'fx-branch', change?: (file: string, envelope: Envelope) => void) {
    const id = `cyber/1/${form}`;
    const directory = join(work, form);
    const metadata: Record<string, Envelope> = {};
    runInNewContext(readFileSync(join(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: metadata } });
    const entry: VersionedCatalogueEntry = {
      id, directory,
      hash: form === 'fx-branch' ? BRANCH_HASH : metadata[`${id}/plan`].exam_hash,
      manifestHash: metadata[`${id}/plan`].payload.manifest_hash
    };
    const environment = fakeEnvironment((path, registry) => {
      runInNewContext(readFileSync(path, 'utf8'), { self: { APCY_DATA: registry } });
      const file = path.slice(directory.length + 1);
      const key = `${id}/${file.replace(/\.js$/, '')}`;
      change?.(file, registry[key] as Envelope);
    });
    return { entry, environment, loader: createVersionedDataLoader(scriptSource(environment)) };
  }

  it('opens metadata and loads only the requested route, question and answer files', async () => {
    const { loader, entry, environment } = fixture();
    const loaded = await loader.open(entry);
    expect(loaded.manifest.plan_hash).toBe(BRANCH_HASH);
    expect(loaded.manifest.plan.modules[0].items[0]).toEqual({
      id: 'fx-branch-r1-q01', kind: 'choice', pretest: false, subject: 'synthetic'
    });
    expect(environment.injected).toEqual([join(entry.directory, 'plan.js')]);

    expect((await loaded.questions('r1')).items[0].stem).toBeDefined();
    expect(await loaded.routeKeys('r1')).toEqual({
      rule: { kind: 'min-correct', v: 1, threshold: 2 },
      keys: { 'fx-branch-r1-q01': 'A', 'fx-branch-r1-q02': 'B', 'fx-branch-r1-q03': 'B' }
    });
    expect((await loaded.questions('r2-upper')).items).toHaveLength(3);
    expect((await loaded.answers('r1')).items['fx-branch-r1-q01'].rationale).toBeDefined();
    expect(environment.injected).toEqual(
      ['plan.js', 'questions/r1.js', 'route-keys/r1.js', 'questions/r2-upper.js', 'answers/r1.js']
        .map(path => join(entry.directory, path))
    );
    expect(environment.registry).toEqual({});
  });

  it('round-trips paper rubric, structured response, and numeric key', async () => {
    const { loader, entry } = fixture('fx-paper4');
    const loaded = await loader.open(entry);
    expect((await loaded.questions('m1')).items[0].stem.map(block => block.type)).toEqual(
      ['paragraph', 'math-inline', 'math-display', 'table', 'diagram']
    );
    expect((await loaded.answers('m1')).items['fx-paper4-m1-q01'].scoring?.criteria).toEqual([
      { id: 'endpoints', text: 'Labels both endpoints.', points: 2 }
    ]);
    expect((await loaded.questions('m2')).items[0].response).toBe('structured');
    expect((await loaded.answers('m3')).items['fx-paper4-m3-q01'].key).toBe('0.125');
  });

  it('rejects plan envelope and plan payload hashes that disagree with the catalogue', async () => {
    const original = fixture();
    await expect(original.loader.open({ ...original.entry, hash: '0'.repeat(64) }))
      .rejects.toMatchObject({ code: 'hash.mismatch', path: 'plan' });
    const changed = fixture('fx-branch', (file, envelope) => {
      if (file === 'plan.js') envelope.payload.plan_hash = '0'.repeat(64);
    });
    await expect(changed.loader.open(changed.entry)).rejects.toMatchObject({ code: 'hash.mismatch', path: 'plan' });
  });

  it('rejects altered metadata with unchanged hashes', async () => {
    const { loader, entry } = fixture('fx-branch', (file, envelope) => {
      if (file === 'plan.js') envelope.payload.plan.title += ' changed';
    });
    await expect(loader.open(entry)).rejects.toMatchObject({ code: 'hash.mismatch', path: 'plan' });
  });

  it('rejects a mismatched question identity and a valid-shaped change to question content', async () => {
    const mismatch = fixture('fx-branch', (file, envelope) => {
      if (file === 'questions/r1.js') envelope.payload.items[0].id = 'fx-branch-r1-q99';
    });
    await expect((await mismatch.loader.open(mismatch.entry)).questions('r1'))
      .rejects.toMatchObject({ code: 'questions.mismatch' });
    const changed = fixture('fx-branch', (file, envelope) => {
      if (file === 'questions/r1.js') envelope.payload.items[0].stem[0].text = 'Changed prompt';
    });
    await expect((await changed.loader.open(changed.entry)).questions('r1'))
      .rejects.toMatchObject({ code: 'asset.hash' });
  });

  it('rejects a key inside a question asset', async () => {
    const { loader, entry } = fixture('fx-branch', (file, envelope) => {
      if (file === 'questions/r1.js') envelope.payload.items[0].key = 'A';
    });
    await expect((await loader.open(entry)).questions('r1')).rejects.toMatchObject({ code: 'schema.invalid' });
  });

  it('rejects missing answer keys and disagreement with the pinned route keys', async () => {
    const missing = fixture('fx-branch', (file, envelope) => {
      if (file === 'answers/r1.js') delete envelope.payload.items['fx-branch-r1-q01'];
    });
    await expect((await missing.loader.open(missing.entry)).answers('r1'))
      .rejects.toMatchObject({ code: 'keys.mismatch' });
    const changed = fixture('fx-branch', (file, envelope) => {
      if (file === 'answers/r1.js') envelope.payload.items['fx-branch-r1-q01'].key = 'B';
    });
    await expect((await changed.loader.open(changed.entry)).answers('r1'))
      .rejects.toMatchObject({ code: 'route.keys-mismatch' });
  });

  it('rejects a missing route key and a changed route rule', async () => {
    const missing = fixture('fx-branch', (file, envelope) => {
      if (file === 'route-keys/m1.js') delete envelope.payload.keys['fx-branch-m1-q01'];
    });
    await expect((await missing.loader.open(missing.entry)).routeKeys('m1'))
      .rejects.toMatchObject({ code: 'route.keys-mismatch' });
    const changed = fixture('fx-branch', (file, envelope) => {
      if (file === 'route-keys/m1.js') envelope.payload.rule.threshold = 1;
    });
    await expect((await changed.loader.open(changed.entry)).routeKeys('m1'))
      .rejects.toMatchObject({ code: 'route.keys-mismatch' });
  });

  it('rejects duplicate criterion IDs within an item rubric', async () => {
    const { loader, entry } = fixture('fx-paper4', (file, envelope) => {
      if (file === 'answers/m1.js') {
        envelope.payload.items['fx-paper4-m1-q01'].scoring.criteria.push({
          id: 'endpoints', text: 'Labels the client.', points: 1
        });
      }
    });
    await expect((await loader.open(entry)).answers('m1'))
      .rejects.toMatchObject({ code: 'rubric.duplicate-criterion', path: 'keys.m1.fx-paper4-m1-q01' });
  });

  it('rejects unresolved flow diagram endpoints in question assets', async () => {
    const { loader, entry } = fixture('fx-paper4', (file, envelope) => {
      if (file === 'questions/m1.js') envelope.payload.items[0].stem[4].data.edges[0].to = 'absent';
    });
    await expect((await loader.open(entry)).questions('m1'))
      .rejects.toMatchObject({ code: 'diagram.unknown-node' });
  });

  it('rejects a route-key asset with a different build hash', async () => {
    const { loader, entry } = fixture('fx-branch', (file, envelope) => {
      if (file === 'route-keys/r1.js') envelope.exam_hash = '0'.repeat(64);
    });
    await expect((await loader.open(entry)).routeKeys('r1'))
      .rejects.toMatchObject({ code: 'hash.mismatch', path: 'route-keys/r1' });
  });
});
