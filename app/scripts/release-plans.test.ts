import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { releasePlans, RELEASE_PLAN_FORMS } from './release-plans.mjs';

const temporary: string[] = [];
const scratch = () => { const path = mkdtempSync(join(tmpdir(), 'release-plans-')); temporary.push(path); return path; };
afterEach(() => { for (const path of temporary.splice(0)) rmSync(path, { recursive: true, force: true }); });

function packagePlans(root: string) {
  for (const form of RELEASE_PLAN_FORMS) {
    const sat = form.startsWith('sat-');
    const modules = sat ? ['r1', 'r2-lower', 'r2-upper', 'm1', 'm2-lower', 'm2-upper'] : ['mcq-a', 'mcq-b', 'frq-a', 'frq-b'];
    const directory = join(root, form);
    mkdirSync(directory);
    const asset_hashes: Record<string, Record<string, string>> = {};
    for (const kind of ['questions', 'answers', ...(sat ? ['route-keys'] : [])]) {
      const ids = kind === 'route-keys' ? ['m1', 'r1'] : modules;
      mkdirSync(join(directory, kind));
      asset_hashes[kind] = {};
      for (const id of ids) {
        const bytes = `${form}:${kind}:${id}`;
        writeFileSync(join(directory, kind, `${id}.js`), bytes);
        asset_hashes[kind][id] = createHash('sha256').update(bytes).digest('hex');
      }
    }
    const id = `${sat ? 'sat/1' : 'calculus-bc/may-2027'}/${form}`;
    const envelope = { exam_id: id, exam_hash: 'hash', payload: { manifest_hash: 'manifest', profile: sat ? 'sat/1' : 'calculus-bc/1', asset_hashes, plan: { title: form, profile: sat ? 'sat/1' : 'calculus-bc/1', modules: modules.map(moduleId => ({ id: moduleId })), slots: [] } } };
    writeFileSync(join(directory, 'plan.js'), `self.APCY_DATA[${JSON.stringify(`${id}/plan`)}]=${JSON.stringify(envelope)};`);
  }
}

describe('release plan package validation', () => {
  it('accepts a structurally faithful set of ten compiled packages', async () => {
    const root = scratch();
    packagePlans(root);
    await expect(releasePlans(root)).resolves.toHaveLength(10);
  });

  it.each([
    ['missing answer', (root: string) => rmSync(join(root, 'bc-1/answers/mcq-a.js')), /extra or missing answers files/],
    ['wrong identity', (root: string) => { const file = join(root, 'bc-1/plan.js'); const source = requireText(file).replace('"exam_id":"calculus-bc/may-2027/bc-1"', '"exam_id":"calculus-bc/may-2027/other"'); writeFileSync(file, source); }, /registers .* for/],
    ['wrong module identity', (root: string) => { const file = join(root, 'bc-1/plan.js'); writeFileSync(file, requireText(file).replace('"id":"mcq-a"', '"id":"other"')); }, /unexpected module inventory/],
    ['altered asset', (root: string) => writeFileSync(join(root, 'sat-1/questions/m1.js'), 'changed'), /unexpected SHA-256/],
    ['leftover file', (root: string) => writeFileSync(join(root, 'sat-1/answers/extra.js'), 'extra'), /extra or missing answers files/],
    ['symlinked asset', (root: string) => { rmSync(join(root, 'bc-1/answers/mcq-a.js')); symlinkSync(join(root, 'bc-1/questions/mcq-a.js'), join(root, 'bc-1/answers/mcq-a.js')); }, /missing regular answers file/],
  ])('rejects %s', async (_label, mutate, message) => {
    const root = scratch();
    packagePlans(root);
    mutate(root);
    await expect(releasePlans(root)).rejects.toThrow(message);
  });
});

function requireText(path: string): string {
  return readFileSync(path, 'utf8');
}
