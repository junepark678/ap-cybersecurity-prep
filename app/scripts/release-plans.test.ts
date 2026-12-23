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
    const write = (name: string, kind: string, payload: object, examHash = 'hash') => {
      const envelope = { format: 1, schema_version: 2, exam_id: identity, exam_hash: examHash, kind, payload };
      const key = JSON.stringify(`${identity}/${name}`);
      const body = JSON.stringify(JSON.stringify(envelope));
      writeFileSync(join(directory, name + '.js'), `(function(r){r[${key}]=JSON.parse(${body});})(self.APCY_DATA=self.APCY_DATA||{});\n`);
    };
    mkdirSync(directory);
    const asset_hashes: Record<string, Record<string, string>> = {};
    const assets: Record<string, Record<string, object>> = {};
    for (const kind of ['questions', 'answers', 'route-keys']) {
      const ids = kind === 'route-keys' ? (sat ? ['m1', 'r1'] : []) : modules;
      mkdirSync(join(directory, kind));
      asset_hashes[kind] = {};
      assets[kind] = {};
      for (const id of ids) {
        const asset = { sample: `${form}:${kind}:${id}` };
        write(`${kind}/${id}`, kind, asset);
        assets[kind][id] = asset;
        asset_hashes[kind][id] = createHash('sha256').update(canonical(asset)).digest('hex');
      }
    }
    const profile = sat ? 'sat/1' : 'calculus-bc/1';
    const plan = { title: form, profile, modules: modules.map(id => ({ id })), slots: [] };
    const plan_hash = createHash('sha256').update(canonical({ plan, profile, assets })).digest('hex');
    for (const kind of ['questions', 'answers', 'route-keys'])
      for (const [id, asset] of Object.entries(assets[kind])) write(`${kind}/${id}`, kind, asset, plan_hash);
    const body = { plan_hash, profile, asset_hashes, plan };
    write('plan', 'plan', { ...body, manifest_hash: createHash('sha256').update(canonical(body)).digest('hex') }, plan_hash);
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
    ['altered manifest', (root: string) => replaceText(root, 'bc-1/plan.js', String.raw`"title\":\"bc-1`, '"title\\":\\"other'), /mismatched plan identity/],
    ['title changed with refreshed manifest digest', (root: string) => {
      const file = join(root, 'bc-1/plan.js');
      const source = readFileSync(file, 'utf8');
      const start = source.indexOf('=JSON.parse(') + '=JSON.parse('.length;
      const end = source.indexOf(');})(self.', start);
      const envelope = JSON.parse(JSON.parse(source.slice(start, end)));
      envelope.payload.plan.title = 'other';
      const { manifest_hash: _old, ...body } = envelope.payload;
      envelope.payload.manifest_hash = createHash('sha256').update(canonical(body)).digest('hex');
      const encoded = JSON.stringify(JSON.stringify(envelope));
      writeFileSync(file, `${source.slice(0, start)}${encoded}${source.slice(end)}`);
    }, /mismatched plan identity/],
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
