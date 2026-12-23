import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { canonical } from '../src/content/canonical';
import { releasePlans, RELEASE_PLAN_FORMS } from './release-plans.mjs';

const temporary: string[] = [];
const scratch = () => { const path = mkdtempSync(join(tmpdir(), 'release-plans-')); temporary.push(path); return path; };
afterEach(() => { for (const path of temporary.splice(0)) rmSync(path, { recursive: true, force: true }); });

function packagePlans(root: string) {
  for (const form of RELEASE_PLAN_FORMS) {
    const sat = form.startsWith('sat-');
    const modules = sat ? ['r1', 'r2-lower', 'r2-upper', 'm1', 'm2-lower', 'm2-upper'] : ['mcq-a', 'mcq-b', 'frq-a', 'frq-b'];
    const directory = join(root, form);
    const identity = `${sat ? 'sat/1' : 'calculus-bc/may-2027'}/${form}`;
    const write = (name: string, kind: string, payload: object) => {
      const envelope = { format: 1, schema_version: 2, exam_id: identity, exam_hash: 'hash', kind, payload };
      const key = JSON.stringify(`${identity}/${name}`);
      const body = JSON.stringify(JSON.stringify(envelope));
      writeFileSync(join(directory, name + '.js'), `(function(r){r[${key}]=JSON.parse(${body});})(self.APCY_DATA=self.APCY_DATA||{});\n`);
    };
    mkdirSync(directory);
    const asset_hashes: Record<string, Record<string, string>> = {};
    for (const kind of ['questions', 'answers', 'route-keys']) {
      const ids = kind === 'route-keys' ? (sat ? ['m1', 'r1'] : []) : modules;
      mkdirSync(join(directory, kind));
      asset_hashes[kind] = {};
      for (const id of ids) {
        write(`${kind}/${id}`, kind, { sample: `${form}:${kind}:${id}` });
        const bytes = `{"sample":"${form}:${kind}:${id}"}`;
        asset_hashes[kind][id] = createHash('sha256').update(bytes).digest('hex');
      }
    }
    const profile = sat ? 'sat/1' : 'calculus-bc/1';
    const body = { plan_hash: 'hash', profile, asset_hashes, plan: { title: form, profile, modules: modules.map(id => ({ id })), slots: [] } };
    write('plan', 'plan', { ...body, manifest_hash: createHash('sha256').update(canonical(body)).digest('hex') });
  }
}

function replaceText(root: string, path: string, from: string, to: string) {
  const file = join(root, path);
  const text = readFileSync(file, 'utf8');
  expect(text).toContain(from);
  writeFileSync(file, text.replace(from, to));
}

describe('release plan package validation', () => {
  it('accepts a structurally faithful set of ten compiled packages', async () => {
    const root = scratch();
    packagePlans(root);
    await expect(releasePlans(root)).resolves.toHaveLength(10);
  });

  it.each([
    ['missing answer', (root: string) => rmSync(join(root, 'bc-1/answers/mcq-a.js')), /extra or missing answers files/],
    ['wrong identity', (root: string) => replaceText(root, 'bc-1/plan.js', 'bc-1/plan', 'other/plan'), /must register/],
    ['wrong module identity', (root: string) => replaceText(root, 'bc-1/plan.js', String.raw`"id\":\"mcq-a`, '"id\\":\\"other'), /unexpected module inventory/],
    ['altered asset', (root: string) => replaceText(root, 'sat-1/questions/m1.js', 'sat-1:questions:m1', 'altered'), /unexpected SHA-256/],
    ['altered manifest', (root: string) => replaceText(root, 'bc-1/plan.js', String.raw`"title\":\"bc-1`, '"title\\":\\"other'), /manifest hash/],
    ['missing route key', (root: string) => rmSync(join(root, 'sat-1/route-keys/r1.js')), /extra or missing route-keys files/],
    ['leftover file', (root: string) => writeFileSync(join(root, 'sat-1/answers/extra.js'), 'extra'), /extra or missing answers files/],
    ['symlinked asset', (root: string) => { rmSync(join(root, 'bc-1/answers/mcq-a.js')); symlinkSync(join(root, 'bc-1/questions/mcq-a.js'), join(root, 'bc-1/answers/mcq-a.js')); }, /not a regular package file/],
  ])('rejects %s', async (_label, mutate, message) => {
    const root = scratch();
    packagePlans(root);
    mutate(root);
    await expect(releasePlans(root)).rejects.toThrow(message);
  });
});
