import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, relative, resolve } from 'node:path';
import { afterAll, expect, it } from 'vitest';
import { trainerScript } from '../src/content/trainer-script.ts';
import { bankSizes, FIXTURE_BANK } from './trainer-packs.mjs';

const app = resolve(import.meta.dirname, '..');
const repo = resolve(app, '..');
const temporary = mkdtempSync(join(tmpdir(), 'trainer build-'));
afterAll(() => rmSync(temporary, { recursive: true, force: true }));

interface Skill { id: string; program: string; group: string }
const skills: Skill[] = JSON.parse(readFileSync(join(repo, 'trainer/skills.json'), 'utf8')).skills;
const groups = [...new Set(skills.map(skill => skill.group))];

const put = (file: string, text: string) => {
  mkdirSync(resolve(file, '..'), { recursive: true });
  writeFileSync(file, text);
};
const list = (root: string) => readdirSync(root, { recursive: true, withFileTypes: true })
  .filter(file => file.isFile()).map(file => relative(root, join(file.parentPath, file.name)).replace(/\\/g, '/')).sort();

/** A made-up bank in the compiler's form: one question for each group. */
function bank(name: string, { without = '', stem = 'Type 1.' } = {}) {
  const root = join(temporary, name);
  const packs = groups.filter(group => group !== without).map(group => {
    const members = skills.filter(skill => skill.group === group);
    const skill = members[0];
    const text = trainerScript(`trainer/pack/${group}`, { format: 1, id: group, sheets: [], items: [{
      skill: skill.id, id: `${skill.id}-s01`, rev: 1, difficulty: 'easy', est_seconds: 30,
      tags: skill.program === 'cy' ? { lo: ['1.1.A'], code: '1.A' } : { lo: [], code: null }, passage: null,
      stem: [{ type: 'paragraph', text: stem }],
      answer: { kind: 'numeric', accept: ['1'], tolerance: null, entry: 'plain', unit: null, near: [] },
      explanation: [{ type: 'paragraph', text: 'It is 1.' }],
      origin: { kind: 'authored', author: 'synthetic' }, check: { kind: 'blind' },
    }] });
    put(join(root, 'packs', `${group}.js`), text);
    return { id: group, program: skill.program, file: `packs/${group}.js`,
      hash: createHash('sha256').update(text).digest('hex'), skills: members.map(member => member.id) };
  });
  put(join(root, 'index.js'), trainerScript('trainer/index',
    { format: 1, content_version: '00000000', skills, packs, pools: {}, sheets: [], voids: [] }));
  return root;
}

function node(code: string) {
  return spawnSync(process.execPath, ['--input-type=module', '-e', code], { cwd: app, encoding: 'utf8' });
}
/** The real builder. No exam is loaded for the Trainer alone, and a refusal comes before any is. */
function release(root: string | undefined, output: string, options = 'trainerOnly: true') {
  return node(`import { buildApp } from './scripts/build-app.mjs';
    await buildApp({ release: true, ${options}, releaseTrainerRoot: ${JSON.stringify(root)}, output: ${JSON.stringify(output)},
      loadExams: () => { throw new Error('exams were loaded'); } });`);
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

/** A Trainer-only tree holds the page, its bank and nothing from a mock. */
function expectNoMockContent(dist: string) {
  const names = list(dist);
  expect(names.filter(name => !name.startsWith('fonts/') && !name.startsWith('trainer/')))
    .toEqual(['THIRD-PARTY-LICENSES.txt', 'app.css', 'app.js', 'index.html']);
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
  const run = spawnSync(process.execPath, ['scripts/build.mjs', '--trainer-only'],
    { cwd: app, encoding: 'utf8', env: { ...process.env, APCY_BUILD_OUT: dist, UV_BIN: 'no-python-here' } });
  expect(run.status, run.stderr).toBe(0);
  expect(list(join(dist, 'trainer'))).toEqual(list(FIXTURE_BANK));
  expectNoMockContent(dist);
}, 60_000);

it('releases the Trainer alone only with all the group packs, and checks the finished tree', () => {
  expect(groups).toHaveLength(23);
  const dist = join(temporary, 'release');
  const run = release(bank('complete'), dist);
  expect(run.status, run.stderr).toBe(0);
  expect(run.stdout).toContain('Trainer bank 23 packs');
  expect(list(join(dist, 'trainer/packs'))).toHaveLength(23);
  expectNoMockContent(dist);

  const refused = (args: string[], message: RegExp) => {
    const result = check(...args);
    expect(result.status, result.stdout).toBe(1);
    expect(result.stderr).toMatch(message);
  };
  expect(check('--trainer-only', dist).status).toBe(0);
  put(join(dist, 'exams/catalog.js'), '');
  refused(['--trainer-only', dist], /not part of a Trainer-only release: exams\/catalog\.js/);
  rmSync(join(dist, 'exams'), { recursive: true });
  const pack = join(dist, 'trainer/packs/bc-u3.js');
  const text = readFileSync(pack, 'utf8');
  put(pack, text.replace('It is 1.', 'It is 2.'));
  refused([dist], /bc-u3\.js does not have the hash in the index/);
  put(pack, text);
  put(join(dist, 'trainer/packs/extra.js'), text);
  refused([dist], /packs\/extra\.js is not in the index/);
  rmSync(join(dist, 'trainer/packs/extra.js'));
  rmSync(pack);
  refused([dist], /packs\/bc-u3\.js is missing/);
  rmSync(join(dist, 'trainer'), { recursive: true });
  refused(['--trainer', dist], /lacks the Trainer bank/);
}, 60_000);

it.each([
  ['no compiled bank', () => undefined, /needs a compiled bank/],
  ['a group without its pack', () => bank('short', { without: 'sat-rw-s' }), /all 23 group packs; missing sat-rw-s/],
  ['the fixture in it', () => bank('fixture', { stem: 'Ask fx-trainer.' }), /fixture content in packs\//],
  ['the fixture bank itself', () => FIXTURE_BANK, /all 23 group packs/],
])('refuses a release with %s, before writing anything', (_name, root, message) => {
  const dist = join(temporary, 'refused');
  const run = release(root(), dist);
  expect(run.status).not.toBe(0);
  expect(run.stderr).toMatch(message);
  expect(existsSync(dist)).toBe(false);
}, 60_000);

it('asks the same of a desktop release once that carries the Trainer', () => {
  const run = release(undefined, join(temporary, 'desktop'), 'shipTrainer: true');
  expect(run.status).not.toBe(0);
  expect(run.stderr).toMatch(/needs a compiled bank/);
}, 60_000);

it('refuses a bank over its size limits', () => {
  const files = new Map([['index.js', Buffer.alloc(10)], ['packs/bc-u3.js', Buffer.alloc(3_000_001)]]);
  expect(() => bankSizes({ files, index: { packs: [] } })).toThrow(/pack size 3000001 bytes is over/);
});
