import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { scriptSource } from './loader';
import { checkVersionedPlan, createVersionedDataLoader, type VersionedCatalogueEntry } from './versioned';
import { fakeEnvironment, readRepoJson, repoRoot } from './test-support';

/**
 * The loader refuses formulas outside the closed TeX subset at load time too (#342, ADR 0005): the compiler is
 * authoritative, and the app mirrors it so a hand-edited or stale asset never reaches a student as raw source.
 */
type Envelope = { payload: ReturnType<typeof readRepoJson> };
const FORM = 'fx-math';

describe('formulas in compiled versioned packages', () => {
  let work: string;

  beforeAll(() => {
    work = mkdtempSync(join(tmpdir(), 'apcy-math-'));
    execFileSync('uv', ['run', '--offline', '--locked', 'apcy', 'compile-plan', `exams/fixtures/${FORM}`, '-o', join(work, FORM)], {
      cwd: repoRoot, stdio: 'pipe'
    });
  }, 30_000);

  afterAll(() => {
    if (work) rmSync(work, { recursive: true, force: true });
  });

  function fixture(change?: (file: string, envelope: Envelope) => void) {
    const id = `cyber/1/${FORM}`;
    const directory = join(work, FORM);
    const metadata: Record<string, Envelope & { exam_hash: string }> = {};
    runInNewContext(readFileSync(join(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: metadata } });
    const entry: VersionedCatalogueEntry = {
      id, directory, hash: metadata[`${id}/plan`].exam_hash, manifestHash: metadata[`${id}/plan`].payload.manifest_hash
    };
    const environment = fakeEnvironment((path, registry) => {
      runInNewContext(readFileSync(path, 'utf8'), { self: { APCY_DATA: registry } });
      const file = path.slice(directory.length + 1);
      change?.(file, registry[`${id}/${file.replace(/\.js$/, '')}`] as Envelope);
    });
    return { entry, loader: createVersionedDataLoader(scriptSource(environment)) };
  }

  it('authoring plan passes the shared checks', () => {
    expect(checkVersionedPlan(readRepoJson(`exams/fixtures/${FORM}/plan.json`))).toEqual([]);
  });

  it('matches the compiled copy the formula lab and its browser tests read (e2e/fixtures/plans/fx-math)', () => {
    const committed = join(repoRoot, 'app', 'e2e', 'fixtures', 'plans', FORM);
    for (const file of ['plan.js', 'questions/m1.js', 'questions/m2.js', 'answers/m1.js', 'answers/m2.js'])
      expect(readFileSync(join(committed, file), 'utf8'), `${file}: refresh with apcy compile-plan exams/fixtures/${FORM} -o app/e2e/fixtures/plans/${FORM}`)
        .toBe(readFileSync(join(work, FORM, file), 'utf8'));
  });

  it('loads formulas in directions, stems, choices, tables, diagrams, explanations and rubrics', async () => {
    const { loader, entry } = fixture();
    const loaded = await loader.open(entry);
    expect(loaded.manifest.plan.modules[0].directions[0]).toContain('\\(\\sqrt{2}\\)');
    const items = (await loaded.questions('m1')).items;
    expect(items.map(item => item.stem.map(block => block.type).join(' '))).toContain('paragraph table math-inline paragraph');
    expect(items[0].options?.[0]).toBe('\\(\\dfrac{11}{12}\\)');
    expect((await loaded.answers('m1')).items['fx-math-m1-q01'].rationale).toContain('\\frac{11}{12}');
    expect((await loaded.answers('m2')).items['fx-math-m2-q01'].scoring?.criteria?.[2].text).toBe('Takes \\(h \\to 0\\) to reach \\(F\'(x) = f(x)\\).');
  });

  it.each([
    ['a display block', (items: Envelope['payload']) => { items[0].stem[1].tex = '\\mathcal{L}'; }, 'math.unsupported', 'modules.m1.items.fx-math-m1-q01.stem[1].tex'],
    ['a paragraph', (items: Envelope['payload']) => { items[0].stem[0].text = 'Simplify \\(x'; }, 'math.delimiter', 'modules.m1.items.fx-math-m1-q01.stem[0].text'],
    ['a choice', (items: Envelope['payload']) => { items[1].options[2] = '\\(\\frac{1}\\)'; }, 'math.syntax', 'modules.m1.items.fx-math-m1-q02.options[2]'],
    ['a table cell', (items: Envelope['payload']) => { items[7].stem[1].rows[1][0] = '\\(\\begin{align}x\\end{align}\\)'; }, 'math.unsupported', 'modules.m1.items.fx-math-m1-q08.stem[1].rows[1][0]'],
  ])('rejects unsupported notation in %s of a question asset', async (_, edit, code, path) => {
    const { loader, entry } = fixture((file, envelope) => { if (file === 'questions/m1.js') edit(envelope.payload.items); });
    await expect((await loader.open(entry)).questions('m1')).rejects.toMatchObject({ code, path });
  });

  it('rejects unsupported notation in a diagram label', async () => {
    const { loader, entry } = fixture((file, envelope) => {
      if (file === 'questions/m2.js') envelope.payload.items[0].stem[1].data.nodes[1].label = '\\(\\href{x}{y}\\)';
    });
    await expect((await loader.open(entry)).questions('m2'))
      .rejects.toMatchObject({ code: 'math.unsupported', path: 'modules.m2.items.fx-math-m2-q01.stem[1].data.nodes[1].label' });
  });

  it('rejects unsupported notation in an explanation and in a rubric criterion', async () => {
    const explanation = fixture((file, envelope) => {
      if (file === 'answers/m1.js') envelope.payload.items['fx-math-m1-q04'].rationale = 'Tends to \\(\\color{red}{1}\\).';
    });
    await expect((await explanation.loader.open(explanation.entry)).answers('m1'))
      .rejects.toMatchObject({ code: 'math.unsupported', path: 'keys.m1.fx-math-m1-q04.rationale' });
    const rubric = fixture((file, envelope) => {
      if (file === 'answers/m2.js') envelope.payload.items['fx-math-m2-q01'].scoring.criteria[1].text = 'Bounds \\(x';
    });
    await expect((await rubric.loader.open(rubric.entry)).answers('m2'))
      .rejects.toMatchObject({ code: 'math.delimiter', path: 'keys.m2.fx-math-m2-q01.criteria.bounds' });
  });

  it('checks formulas before the asset hash, so the refusal names the notation', async () => {
    const { loader, entry } = fixture((file, envelope) => {
      if (file === 'questions/m1.js') envelope.payload.items[2].stem[1].tex = 'A = \\begin{pmatrix} 2 & 1 \\end{bmatrix}';
    });
    await expect((await loader.open(entry)).questions('m1')).rejects.toMatchObject({ code: 'math.syntax' });
  });
});
