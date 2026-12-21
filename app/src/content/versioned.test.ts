import { createHash } from 'node:crypto';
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

  it('refuses two handwritten questions of one module with one number, and allows it across modules (#360)', () => {
    const repeated = readRepoJson('exams/fixtures/fx-bc-frq/plan.json');
    repeated.modules[0].items[1].number = 1;
    expect(checkVersionedPlan(repeated).map(problem => [problem.code, problem.path]))
      .toContainEqual(['item.number', 'modules.frq-a.items.fx-bc-frq-frq-a-q02.number']);
    const across = readRepoJson('exams/fixtures/fx-bc-frq/plan.json');
    across.modules[1].items[0].number = 1;
    expect(checkVersionedPlan(across)).toEqual([]);
  });

  it('compares branch tool values independently of object member order', () => {
    const plan = readRepoJson('exams/fixtures/fx-branch/plan.json');
    const { reference, calculator: { mode, onEnter } } = plan.modules[1].tools;
    plan.modules[1].tools = { reference, calculator: { onEnter, mode } };
    expect(checkVersionedPlan(plan)).toEqual([]);
  });

  it('checks SAT item domains and skills against the profile, and leaves unclassified items valid (#373)', () => {
    const plan = readRepoJson('exams/fixtures/fx-sat-routing/plan.json');
    expect(checkVersionedPlan(plan)).toEqual([]);
    const [first, second, third, fourth] = plan.modules[0].items;
    first.domain = 'RW-X';
    second.skill = 'M-A-01';
    delete third.domain;
    delete fourth.domain;
    delete fourth.skill;
    expect(checkVersionedPlan(plan).map(({ code, path }) => [code, path])).toEqual([
      ['profile.domain', 'modules.r1.items.fx-sat-routing-r1-q01.domain'],
      ['profile.skill', 'modules.r1.items.fx-sat-routing-r1-q02.skill'],
      ['profile.skill', 'modules.r1.items.fx-sat-routing-r1-q03.skill']
    ]);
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
    for (const form of ['fx-branch', 'fx-paper4', 'fx-sat-routing', 'fx-bc-frq', 'fx-figure', 'fx-ab-score']) {
      execFileSync('uv', ['run', '--offline', '--locked', 'apcy', 'compile-plan', `exams/fixtures/${form}`, '-o', join(work, form)], {
        cwd: repoRoot, stdio: 'pipe'
      });
    }
  }, 30_000);

  afterAll(() => {
    if (work) rmSync(work, { recursive: true, force: true });
  });

  function fixture(form = 'fx-branch', change?: (file: string, envelope: Envelope) => void,
    reseal?: (manifest: Envelope['payload']) => void) {
    const id = form === 'fx-ab-score' ? `calculus-ab/may-2027/${form}`
      : form === 'fx-bc-frq' || form === 'fx-figure' ? `calculus-bc/may-2027/${form}`
      : `${form === 'fx-sat-routing' ? 'sat' : 'cyber'}/1/${form}`;
    const directory = join(work, form);
    const metadata: Record<string, Envelope> = {};
    runInNewContext(readFileSync(join(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: metadata } });
    const manifest = metadata[`${id}/plan`].payload;
    if (reseal) {
      reseal(manifest);
      const { manifest_hash: _, ...body } = manifest;
      const canonical = JSON.stringify(body, (_key, value: unknown) =>
        value && typeof value === 'object' && !Array.isArray(value)
          ? Object.fromEntries(Object.entries(value).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0)) : value);
      manifest.manifest_hash = createHash('sha256').update(canonical).digest('hex');
    }
    const entry: VersionedCatalogueEntry = {
      id, directory,
      hash: form === 'fx-branch' ? BRANCH_HASH : metadata[`${id}/plan`].exam_hash,
      manifestHash: metadata[`${id}/plan`].payload.manifest_hash
    };
    const environment = fakeEnvironment((path, registry) => {
      runInNewContext(readFileSync(path, 'utf8'), { self: { APCY_DATA: registry } });
      const file = path.slice(directory.length + 1);
      const key = `${id}/${file.replace(/\.js$/, '')}`;
      if (reseal && file === 'plan.js') (registry[key] as Envelope).payload = structuredClone(manifest);
      change?.(file, registry[key] as Envelope);
    });
    return { entry, environment, loader: createVersionedDataLoader(scriptSource(environment)) };
  }

  it('loads versioned rubric feedback from answers beside an older rubric and a worked rationale', async () => {
    const { loader, entry } = fixture('fx-bc-frq');
    const form = await loader.open(entry);
    const { items } = await form.answers('frq-a');
    const scored = items['fx-bc-frq-frq-a-q01'];
    expect(scored.scoring?.feedback).toMatchObject({ version: 1, parts: [
      { part: 'a', unit: 6, skill_groups: ['1.E-1.F'] }, { part: 'b', unit: 6 }, { part: 'c', unit: 8 }, { part: 'd', unit: 5 },
    ] });
    expect(scored.scoring?.feedback?.parts[0].criteria[0].examples.earning.response).toContain('\\frac');
    expect(scored.rationale).toMatch(/^Worked answer for synthetic prompt 1/);
    expect(items['fx-bc-frq-frq-a-q02'].scoring?.feedback).toBeUndefined();
    const prompts = await form.questions('frq-a');
    expect(JSON.stringify([form.manifest.plan, prompts])).not.toMatch(/"feedback"|"skill_groups"|both endpoint rates/);
  });

  it.each([
    ['version', scoring => { scoring.feedback.version = 2; }, 'schema.invalid'],
    ['unit', scoring => { scoring.feedback.parts[0].unit = 0; }, 'schema.invalid'],
    ['part', scoring => { scoring.feedback.parts[0].part = 'b'; }, 'rubric.feedback-parts'],
    ['skill groups', scoring => { scoring.feedback.parts[0].skill_groups = ['4.A-4.E']; }, 'rubric.feedback-skills'],
    ['criterion', scoring => { scoring.feedback.parts[0].criteria[0].id = 'b1'; }, 'rubric.feedback-criteria'],
    ['points', scoring => { scoring.points++; }, 'rubric.feedback-points'],
    ['missing example', scoring => { delete scoring.feedback.parts[0].criteria[0].examples.not_earning; }, 'schema.invalid'],
    ['blank example', scoring => { scoring.feedback.parts[0].criteria[0].examples.earning.response = ' \ufeff'; }, 'rubric.feedback-examples'],
    ['identical responses', scoring => {
      const { earning, not_earning: nonEarning } = scoring.feedback.parts[0].criteria[0].examples;
      nonEarning.response = ` ${earning.response} `;
    }, 'rubric.feedback-examples'],
    ['verdict', scoring => { scoring.feedback.parts[0].criteria[0].examples.earning.verdict = 'Not earned: wrong label.'; }, 'rubric.feedback-verdict'],
    ['response math', scoring => { scoring.feedback.parts[0].criteria[0].examples.earning.response = '\\(x'; }, 'math.delimiter'],
    ['verdict math', scoring => { scoring.feedback.parts[0].criteria[0].examples.earning.verdict = 'Earned: \\(\\frac{2}\\)'; }, 'math.syntax'],
  ] as [string, (scoring: Envelope['payload']) => void, string][])('rejects invalid feedback %s before checking the asset hash', async (_, edit, code) => {
    const { loader, entry } = fixture('fx-bc-frq', (file, envelope) => {
      if (file === 'answers/frq-a.js') edit(envelope.payload.items['fx-bc-frq-frq-a-q01'].scoring);
    });
    await expect((await loader.open(entry)).answers('frq-a')).rejects.toMatchObject({ code });
  });

  it('accepts AB strands but rejects BC-only feedback before displaying a written score', async () => {
    expect(checkVersionedPlan(readRepoJson('exams/fixtures/fx-ab-score/plan.json'))).toEqual([]);
    const original = readRepoJson('exams/fixtures/fx-bc-frq/keys/frq-a.json')['fx-bc-frq-frq-a-q01'];
    original.scoring.feedback.parts[0].unit = 10;
    const { loader, entry } = fixture('fx-ab-score', (file, envelope) => {
      if (file === 'answers/frq-a.js') envelope.payload.items['fx-ab-score-frq-a-q01'] = original;
    }, manifest => {
      manifest.plan.modules[2].items[0].parts = ['a', 'b', 'c', 'd'];
    });
    await expect((await loader.open(entry)).answers('frq-a')).rejects.toMatchObject({
      code: 'profile.unit', path: 'keys.frq-a.fx-ab-score-frq-a-q01.scoring.feedback.parts.a.unit',
    });
  });

  it('rejects feedback on an item without written parts using the manifest alone', async () => {
    const { loader, entry } = fixture('fx-bc-frq', undefined, manifest => { delete manifest.plan.modules[0].items[0].parts; });
    await expect((await loader.open(entry)).answers('frq-a')).rejects.toMatchObject({
      code: 'rubric.feedback-parts', path: 'keys.frq-a.fx-bc-frq-frq-a-q01.scoring.feedback.parts',
    });
  });

  it('rejects numeric keys that are not exact values, white space of every kind included (#372)', async () => {
    const cases: { character: string }[] =
      JSON.parse(readFileSync(join(repoRoot, 'tests/fixtures/plans/route-key-whitespace.json'), 'utf8'));
    const rejected = [
      ...cases.flatMap(({ character }) => [character, `${character}1/2`, `1/2${character}`]),
      '5.', '1/0', '1.5/2', '1 1/2', '+1', '1,000', '50%', '$5', '\u0663', '100000', '-100000'
    ];
    const accepted = ['.5', '2/4', '-12.34', '2/3', '4.37682', '99999.99', '-99999', '0', '007'];
    for (const [forms, valid] of [...rejected.map(form => [[form], false] as const), [accepted, true] as const]) {
      const { loader, entry } = fixture('fx-sat-routing', (file, envelope) => {
        if (file === 'route-keys/m1.js') envelope.payload.keys['fx-sat-routing-m1-q01'] = [...forms];
      });
      const exam = await loader.open(entry);
      // The fixture digest still covers the original bytes. Valid keys reach the digest check.
      await expect(exam.routeKeys('m1'), JSON.stringify(forms)).rejects.toMatchObject({
        code: valid ? 'asset.hash' : 'route.keys-mismatch'
      });
    }
  });

  it.each([['r1', 25], ['m1', 20]] as const)('rejects reduced scorable count for %s in a rehashed SAT manifest', async (mid, number) => {
    const { loader, entry } = fixture('fx-sat-routing', undefined, manifest => {
      manifest.plan.modules.find((module: { id: string }) => module.id === mid).items[number - 1].pretest = true;
    });
    await expect(loader.open(entry)).rejects.toMatchObject({ code: 'route.scorable' });
  });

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

  it('summarises SAT domains and skills, carries passages, and rejects a question file whose category differs (#373)', async () => {
    const { loader, entry } = fixture('fx-sat-routing');
    const loaded = await loader.open(entry);
    expect(loaded.manifest.plan.modules[0].items[0]).toEqual({
      id: 'fx-sat-routing-r1-q01', kind: 'choice', subject: 'reading-writing', domain: 'RW-C', skill: 'RW-C-01', passage: true
    });
    expect((await loaded.questions('r1')).items[0].passage?.[0])
      .toEqual({ type: 'paragraph', text: 'Synthetic passage r1, item 1.' });
    const changed = fixture('fx-sat-routing', (file, envelope) => {
      if (file === 'questions/r1.js') envelope.payload.items[0].skill = 'RW-C-02';
    });
    await expect((await changed.loader.open(changed.entry)).questions('r1'))
      .rejects.toMatchObject({ code: 'questions.mismatch' });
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

  it('loads written parts by letter, and rejects question parts that disagree with the manifest (#360)', async () => {
    const good = fixture('fx-bc-frq');
    const open = await good.loader.open(good.entry);
    expect(open.manifest.plan.modules.map(module => module.items.map(item => item.parts)))
      .toEqual([[['a', 'b', 'c', 'd'], ['a', 'b', 'c']], [['a', 'b', 'c'], ['a', 'b', 'c'], ['a', 'b', 'c', 'd'], ['a', 'b', 'c']]]);
    const questions = await open.questions('frq-a');
    expect(questions.items[0].parts!.map(part => [part.part, part.stem.length])).toEqual([['a', 1], ['b', 1], ['c', 1], ['d', 1]]);
    const dropped = fixture('fx-bc-frq', (file, envelope) => {
      if (file === 'questions/frq-a.js') envelope.payload.items[0].parts.pop();
    });
    await expect((await dropped.loader.open(dropped.entry)).questions('frq-a')).rejects.toMatchObject({ code: 'questions.mismatch' });
    const relettered = fixture('fx-bc-frq', undefined, manifest => { manifest.plan.modules[0].items[0].parts = ['a', 'c', 'b', 'd']; });
    await expect(relettered.loader.open(relettered.entry)).rejects.toMatchObject({ code: 'item.parts' });
  });

  it('marks each item with a passage in the manifest, and rejects questions that disagree with it (#373, ADR 0007)', async () => {
    // Restore and import check passage highlights against the manifest, before any question loads.
    const good = fixture('fx-sat-routing');
    const open = await good.loader.open(good.entry);
    const marked = Object.fromEntries(open.manifest.plan.modules.map(module =>
      [module.id, [...new Set(module.items.map(item => (item as { passage?: unknown }).passage))]]));
    expect(marked).toEqual({ r1: [true], 'r2-lower': [true], 'r2-upper': [true], m1: [undefined], 'm2-lower': [undefined], 'm2-upper': [undefined] });
    expect((await open.questions('r1')).items.every(item => item.passage?.length)).toBe(true);
    const dropped = fixture('fx-sat-routing', (file, envelope) => {
      if (file === 'questions/r1.js') delete envelope.payload.items[0].passage;
    });
    await expect((await dropped.loader.open(dropped.entry)).questions('r1')).rejects.toMatchObject({ code: 'questions.mismatch' });
    const unmarked = fixture('fx-sat-routing', undefined, manifest => { delete manifest.plan.modules[0].items[0].passage; });
    await expect((await unmarked.loader.open(unmarked.entry)).questions('r1'))
      .rejects.toMatchObject({ code: 'questions.mismatch' });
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

  it('opens figure blocks that the manifest inventory lists by digest (ADR 0008)', async () => {
    const { loader, entry } = fixture('fx-figure');
    const loaded = await loader.open(entry);
    const inventory = loaded.manifest.figures!;
    expect(Object.keys(inventory)).toEqual(
      ['figures/data-two-panel.svg', 'figures/graph-panels.svg', 'figures/graph-single.svg', 'figures/part-velocity.svg',
        'figures/sign-chart.svg']);
    const [first] = (await loaded.questions('m1')).items;
    expect(first.stem[1]).toMatchObject({ type: 'figure', src: 'figures/graph-single.svg', sha256: inventory['figures/graph-single.svg'] });
    const [paper] = (await loaded.questions('m2')).items;
    expect(paper.parts![0].stem.map(block => block.type)).toEqual(['paragraph', 'figure']);
    // A written question's passage (#373) carries a figure too.
    expect(paper.passage![1]).toMatchObject({ type: 'figure', src: 'figures/sign-chart.svg', sha256: inventory['figures/sign-chart.svg'] });
  });

  it.each([
    ['a digest the inventory does not hold', (block: Record<string, string>) => { block.sha256 = 'f'.repeat(64); }],
    ['a file the inventory does not list', (block: Record<string, string>) => { block.src = 'figures/absent.svg'; }],
  ])('rejects a figure block naming %s', async (_name, edit) => {
    const { loader, entry } = fixture('fx-figure', (file, envelope) => {
      if (file === 'questions/m1.js') edit(envelope.payload.items[0].stem[1]);
    });
    await expect((await loader.open(entry)).questions('m1'))
      .rejects.toMatchObject({ code: 'figure.inventory', path: 'modules.m1.items.fx-figure-m1-q01.stem[1].src' });
  });

  it('rejects a figure in a written part that a resealed manifest no longer lists', async () => {
    const { loader, entry } = fixture('fx-figure', undefined, manifest => { delete manifest.figures['figures/part-velocity.svg']; });
    const loaded = await loader.open(entry);
    await expect(loaded.questions('m1')).resolves.toBeDefined();
    await expect(loaded.questions('m2'))
      .rejects.toMatchObject({ code: 'figure.inventory', path: 'modules.m2.items.fx-figure-m2-q01.parts.a.stem[1].src' });
  });

  it.each([
    ['figure.inventory', 'src', 'figures/absent.svg'],
    ['figure.text', 'alt', 'Graph of \\(f\\)'],
  ])('checks a figure in a passage (#373) as in a stem: %s', async (code, field, value) => {
    const { loader, entry } = fixture('fx-figure', (file, envelope) => {
      if (file !== 'questions/m1.js') return;
      const [item] = envelope.payload.items;
      item.passage = [{ ...item.stem.splice(1, 1)[0], [field]: value }];
    }, manifest => { manifest.plan.modules[0].items[0].passage = true; });
    await expect((await loader.open(entry)).questions('m1'))
      .rejects.toMatchObject({ code, path: `modules.m1.items.fx-figure-m1-q01.passage[0].${field}` });
  });

  it.each([
    ['alt', 'Graph of \\(f\\)'], ['caption', 'Figure 1.\nThe graph'], ['long_description', 'One.\n\nTwo.'],
  ])('rejects figure %s that is not plain text in a question asset', async (field, value) => {
    const { loader, entry } = fixture('fx-figure', (file, envelope) => {
      if (file === 'questions/m1.js') envelope.payload.items[0].stem[1][field] = value;
    });
    await expect((await loader.open(entry)).questions('m1'))
      .rejects.toMatchObject({ code: 'figure.text', path: `modules.m1.items.fx-figure-m1-q01.stem[1].${field}` });
  });

  it('rejects a route-key asset with a different build hash', async () => {
    const { loader, entry } = fixture('fx-branch', (file, envelope) => {
      if (file === 'route-keys/r1.js') envelope.exam_hash = '0'.repeat(64);
    });
    await expect((await loader.open(entry)).routeKeys('r1'))
      .rejects.toMatchObject({ code: 'hash.mismatch', path: 'route-keys/r1' });
  });
});
