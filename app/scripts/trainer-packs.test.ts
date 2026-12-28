import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, relative, resolve } from 'node:path';
import { afterAll, expect, it } from 'vitest';
import { trainerScript } from '../src/content/trainer-script.ts';
import { bankSizes, FIXTURE_BANK, readBank, RELEASE_PROGRAMS } from './trainer-packs.mjs';

const app = resolve(import.meta.dirname, '..');
const repo = resolve(app, '..');
const temporary = mkdtempSync(join(tmpdir(), 'trainer build-'));
afterAll(() => rmSync(temporary, { recursive: true, force: true }));

interface Skill { id: string; program: string }
const skills: Skill[] = JSON.parse(readFileSync(join(repo, 'trainer/skills.json'), 'utf8')).skills;

const put = (file: string, text: string) => {
  mkdirSync(resolve(file, '..'), { recursive: true });
  writeFileSync(file, text);
};
const list = (root: string) => readdirSync(root, { recursive: true, withFileTypes: true })
  .filter(file => file.isFile()).map(file => relative(root, join(file.parentPath, file.name)).replace(/\\/g, '/')).sort();

const programs = [...new Set(skills.map(skill => skill.program))];

interface BankOptions { of?: string[]; without?: string; noSheet?: string; stem?: string }

/**
 * A made-up bank in the compiler's form for the programs `of`: one question and a sheet for each of their skills,
 * but none for the skill `without` and no sheet for `noSheet`.
 */
function bank(name: string, { of = programs, without = '', noSheet = '', stem = 'Type 1.' }: BankOptions = {}) {
  const root = join(temporary, name);
  const pools: Record<string, unknown[]> = {};
  const sheets: unknown[] = [];
  const packs = skills.filter(skill => of.includes(skill.program) && skill.id !== without).map(({ id, program }) => {
    pools[id] = [{ id: `${id}-s01`, rev: 1, d: 'e', s: 30 }];
    if (id !== noSheet) sheets.push({ skill: id, rev: 1, title: 'Sheet', minutes: 3 });
    const item = {
      skill: id, id: `${id}-s01`, rev: 1, difficulty: 'easy', est_seconds: 30,
      tags: program === 'cy' ? { lo: ['1.1.A'], code: '1.A' } : { lo: [], code: null }, passage: null,
      stem: [{ type: 'paragraph', text: stem }],
      answer: { kind: 'numeric', accept: ['1'], tolerance: null, entry: 'plain', unit: null, near: [] },
      explanation: [{ type: 'paragraph', text: 'It is 1.' }],
      origin: { kind: 'authored', author: 'synthetic' }, check: { kind: 'blind' },
    };
    const text = trainerScript(`trainer/pack/${id}`, { format: 1, id, sheets: [], items: [item] });
    put(join(root, 'packs', `${id}.js`), text);
    return { id, program, file: `packs/${id}.js`, hash: createHash('sha256').update(text).digest('hex'), skills: [id] };
  });
  put(join(root, 'index.js'), trainerScript('trainer/index',
    { format: 1, content_version: '00000000', skills: skills.filter(skill => of.includes(skill.program)), packs, pools, sheets, voids: [] }));
  return root;
}

// A developer's own APCY_TRAINER_BANK must not reach these builds.
const environment = (more: Record<string, string> = {}) => ({ ...process.env, APCY_TRAINER_BANK: undefined, ...more });

function node(code: string, more?: Record<string, string>) {
  return spawnSync(process.execPath, ['--input-type=module', '-e', code], { cwd: app, encoding: 'utf8', env: environment(more) });
}
/** What scripts/android/apk-licences.mjs writes, made up. */
const APK_LICENCES = join(temporary, 'apk-licences.json');
put(APK_LICENCES, JSON.stringify([{ id: 'rust', packages: [{ name: 'a-crate', version: '1.0.0', licence: 'MIT', texts: ['A text.'] }] }]));
/** The real builder. No exam is loaded for the Trainer alone, and a refusal comes before any is. */
function release(root: string | undefined, output: string,
  { of = programs, trainerOnly = true, env }: { of?: string[]; trainerOnly?: boolean; env?: Record<string, string> } = {}) {
  return node(`import { buildApp } from './scripts/build-app.mjs';
    await buildApp({ release: true, trainerOnly: ${trainerOnly}, releasePrograms: ${JSON.stringify(of)},
      releaseTrainerRoot: ${JSON.stringify(root)}, output: ${JSON.stringify(output)},
      loadExams: () => { throw new Error('exams were loaded'); } });`, { APCY_APK_LICENCES: APK_LICENCES, ...env });
}
const check = (...args: string[]) =>
  spawnSync(process.execPath, [join(app, 'scripts/check-release-content.mjs'), ...args], { encoding: 'utf8' });

/** Every question and stimulus id of every mock form, legacy and versioned. */
function mockIds() {
  const ids = new Set<string>();
  for (const root of [join(repo, 'exams'), join(repo, 'items')]) {
    for (const name of list(root).filter(name => !name.startsWith('fixtures/') && /\.(?:json|ya?ml)$/.test(name))) {
      for (const [id] of readFileSync(join(root, name), 'utf8').matchAll(/\b(?:exam|bc|sat)-[1-5](?:-[a-z0-9]+)*-[qs]\d{2}\b/g)) ids.add(id);
    }
  }
  return ids;
}

const development = (dist: string, more: Record<string, string> = {}) => spawnSync(process.execPath,
  ['scripts/build.mjs', '--trainer-only'],
  { cwd: app, encoding: 'utf8', env: environment({ APCY_BUILD_OUT: dist, UV_BIN: 'no-python-here', ...more }) });

/** A Trainer-only tree holds the page, its bank and nothing from a mock. */
function expectNoMockContent(dist: string) {
  const names = list(dist);
  expect(names.filter(name => !name.startsWith('fonts/') && !name.startsWith('trainer/')))
    .toEqual(['THIRD-PARTY-LICENSES.txt', 'app.css', 'app.js', 'index.html', 'licences/index.js', 'licences/texts.js', 'paper.css', 'paper.js']);
  const ids = mockIds();
  for (const prefix of ['exam-1-q', 'bc-1-mcq-a-q', 'sat-1-m1-q']) expect([...ids].some(id => id.startsWith(prefix))).toBe(true);
  expect(ids.size).toBeGreaterThan(1000);
  for (const name of names) {
    const text = readFileSync(join(dist, name), 'latin1');
    expect([...ids].filter(id => text.includes(id)), name).toEqual([]);
    expect(text, name).not.toMatch(/(?:exam|bc|sat)-[1-5]\/(?:plan|questions|answers)\b/);
  }
  expect(readFileSync(join(dist, 'app.js'), 'utf8')).not.toMatch(/exam_hash|section1/);
}

it('builds the Trainer alone for development from the fixture bank, with no exam code or data', () => {
  const dist = join(temporary, 'dev');
  const run = development(dist);
  expect(run.status, run.stderr).toBe(0);
  expect(list(join(dist, 'trainer'))).toEqual(list(FIXTURE_BANK));
  expectNoMockContent(dist);
}, 60_000);

it('takes the bank APCY_TRAINER_BANK names in a development build, one program being enough', () => {
  const early = bank('early', { of: ['sat-rw'] });
  const dist = join(temporary, 'early build');
  const run = development(dist, { APCY_TRAINER_BANK: early });
  expect(run.status, run.stderr).toBe(0);
  expect(list(join(dist, 'trainer'))).toEqual(list(early));
  const mock = development(dist, { APCY_TRAINER_BANK: bank('early mock', { of: ['sat-rw'], stem: 'See sat-1-m1-q01.' }) });
  expect(mock.status).not.toBe(0);
  expect(mock.stderr).toMatch(/holds the mock exam id sat-1-m1-q01/);
}, 60_000);

it('gives APCY_TRAINER_BANK no say in a release', () => {
  const complete = bank('for release', { of: ['sat-rw'] });
  const without = release(undefined, join(temporary, 'env only'), { of: ['sat-rw'], env: { APCY_TRAINER_BANK: complete } });
  expect(without.status).not.toBe(0);
  expect(without.stderr).toMatch(/needs a compiled bank/);
  const given = release(complete, join(temporary, 'env ignored'), { of: ['sat-rw'], env: { APCY_TRAINER_BANK: FIXTURE_BANK } });
  expect(given.status, given.stderr).toBe(0);
}, 60_000);

it('names the finished programs to the AppImage pipeline, each with content for all of its skills', () => {
  const run = spawnSync(process.execPath, ['scripts/trainer-packs.mjs', '--release-programs'], { cwd: app, encoding: 'utf8' });
  expect(run.stdout).toBe('cy bc sat-rw sat-math\n');
  const lacking = skills.filter(({ id, program }) => RELEASE_PROGRAMS.includes(program) && !existsSync(join(repo, 'trainer/content', program, id)));
  expect(lacking).toEqual([]);
});

it('releases one finished program alone and refuses packs of any other', () => {
  const dist = join(temporary, 'one program');
  const run = release(bank('rw', { of: ['sat-rw'] }), dist, { of: ['sat-rw'] });
  expect(run.status, run.stderr).toBe(0);
  expect(list(join(dist, 'trainer/packs'))).toEqual(skills.filter(({ program }) => program === 'sat-rw').map(({ id }) => `${id}.js`).sort());
  expect(check('--trainer-only', '--programs=sat-rw', dist).status).toBe(0);
  expect(check('--trainer-only', '--programs=sat-rw,sat-math', dist).stderr).toMatch(/20 lack something: sat-m-a-01/);
}, 60_000);

it('releases the Trainer alone only with the pack of every skill, and checks the finished tree', () => {
  const dist = join(temporary, 'release');
  const run = release(bank('complete'), dist);
  expect(run.status, run.stderr).toBe(0);
  expect(run.stdout).toContain('Trainer bank 128 packs');
  expect(readFileSync(join(dist, 'licences/index.js'), 'utf8')).toContain('{"name":"a-crate","version":"1.0.0","licence":"MIT","texts":');
  // The version in the page names the commit.
  expect(readFileSync(join(dist, 'app.js'), 'utf8')).toMatch(/0\.1\.0-\d+ \([0-9a-f]{7}\)/);
  expect(list(join(dist, 'trainer/packs'))).toHaveLength(128);
  expectNoMockContent(dist);

  const refused = (args: string[], message: RegExp) => {
    const result = check(...args);
    expect(result.status, result.stdout).toBe(1);
    expect(result.stderr).toMatch(message);
  };
  const all = `--programs=${programs}`;
  expect(check('--trainer-only', all, dist).status).toBe(0);
  put(join(dist, 'exams/catalog.js'), '');
  refused(['--trainer-only', all, dist], /not part of a Trainer-only release: exams\/catalog\.js/);
  rmSync(join(dist, 'exams'), { recursive: true });
  // The scratch paper's own bundle is part of the phone's app; nothing else beside it is.
  put(join(dist, 'paper-lab.js'), '');
  refused(['--trainer-only', all, dist], /not part of a Trainer-only release: paper-lab\.js/);
  rmSync(join(dist, 'paper-lab.js'));
  const pack = join(dist, 'trainer/packs/bc-u3-chain.js');
  const text = readFileSync(pack, 'utf8');
  put(pack, text.replace('It is 1.', 'It is 2.'));
  refused([all, dist], /bc-u3-chain\.js does not have the hash in the index/);
  put(pack, text);
  put(join(dist, 'trainer/packs/extra.js'), text);
  refused([all, dist], /packs\/extra\.js is not in the index/);
  rmSync(join(dist, 'trainer/packs/extra.js'));
  rmSync(pack);
  refused([all, dist], /packs\/bc-u3-chain\.js is missing/);
  rmSync(join(dist, 'trainer'), { recursive: true });
  refused(['--trainer-only', dist], /lacks the Trainer bank/);
}, 60_000);

it.each<[string, () => string | undefined, RegExp, string[]?]>([
  ['no compiled bank', () => undefined, /needs a compiled bank/],
  ['no finished program', () => bank('unfinished'), /needs a finished program/, []],
  ['a skill without its pack', () => bank('short', { without: 'sat-rw-s-01' }), /a pack with questions and a sheet for every skill; 1 lack something: sat-rw-s-01/],
  ['a skill without its sheet', () => bank('sheetless', { of: ['sat-rw'], noSheet: 'sat-rw-i-01' }),
    /every skill; 1 lack something: sat-rw-i-01/, ['sat-rw']],
  ['a pack of an unfinished program', () => bank('more'), /pack cy-1-1 is not part of a release of sat-rw/, ['sat-rw']],
  ['a mock question id in it', () => bank('mock', { stem: 'This is bc-1-mcq-a-q05.' }), /holds the mock exam id bc-1-mcq-a-q05/],
  ['the fixture in it', () => bank('fixture', { stem: 'Ask fx-trainer.' }), /fixture content in packs\//],
  ['the fixture bank itself', () => FIXTURE_BANK, /every skill; 116 lack something/],
])('refuses a release with %s, before writing anything', (_name, root, message, of) => {
  const dist = join(temporary, 'refused');
  const run = release(root(), dist, { of });
  expect(run.status).not.toBe(0);
  expect(run.stderr).toMatch(message);
  expect(existsSync(dist)).toBe(false);
}, 60_000);

it('asks the same of a desktop release once that carries the Trainer', () => {
  const run = release(undefined, join(temporary, 'desktop'), { trainerOnly: false });
  expect(run.status).not.toBe(0);
  expect(run.stderr).toMatch(/needs a compiled bank/);
}, 60_000);

it('refuses a bank over its size limits', () => {
  const files = new Map([['index.js', Buffer.alloc(10)], ['packs/bc-u3-chain.js', Buffer.alloc(1_500_001)]]);
  expect(() => bankSizes({ files, index: { packs: [] } })).toThrow(/pack size 1500001 bytes is over/);
  expect(() => bankSizes({ files: new Map([['index.js', Buffer.alloc(1_000_001)]]), index: { packs: [] } })).toThrow(/index size 1000001 bytes is over/);
});

it('refuses a pack that is listed for another skill than its own, or for more than one', async () => {
  const root = bank('listed', { of: ['sat-rw'] });
  const file = join(root, 'index.js');
  const text = readFileSync(file, 'utf8');
  const index = JSON.parse(text.slice(text.indexOf(']=') + 2, text.lastIndexOf(';})(')));
  await expect(readBank(root, { complete: true, programs: ['sat-rw'] })).resolves.toBeTruthy();
  for (const skills of [[index.packs[0].id, index.packs[1].id], [index.packs[1].id], []]) {
    put(file, trainerScript('trainer/index', { ...index, packs: [{ ...index.packs[0], skills }, ...index.packs.slice(1)] }));
    await expect(readBank(root)).rejects.toThrow(`pack ${index.packs[0].id} must hold the skill ${index.packs[0].id} and no other`);
  }
});
