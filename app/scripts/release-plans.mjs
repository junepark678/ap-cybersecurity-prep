import { createHash } from 'node:crypto';
import { lstat, readdir, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { readCompiledPlan } from './plan-catalogue.mjs';
import { runInNewContext } from 'node:vm';

const FORMS = [...Array.from({ length: 5 }, (_, i) => `bc-${i + 1}`), ...Array.from({ length: 5 }, (_, i) => `sat-${i + 1}`)];
const MODULES = {
  bc: ['mcq-a', 'mcq-b', 'frq-a', 'frq-b'],
  sat: ['r1', 'r2-lower', 'r2-upper', 'm1', 'm2-lower', 'm2-upper'],
};
const DISPLAY = {
  programs: {
    'calculus-bc': { title: 'Calculus BC', editions: { 'may-2027': 'May 2027' } },
    sat: { title: 'Reading, Writing and Math', editions: { '1': 'Edition 1' } },
  }, forms: Object.fromEntries(FORMS.map((form, i) => [form, { number: i % 5 + 1 }])),
};

export async function releasePlans(root) {
  const base = resolve(root);
  const names = (await readdir(base)).sort();
  if (names.join('\n') !== [...FORMS].sort().join('\n')) throw new Error(`release plans must contain exactly ${FORMS.join(', ')}`);
  const entries = [];
  for (const form of FORMS) {
    const directory = resolve(base, form);
    if (!(await lstat(directory)).isDirectory()) throw new Error(`release plan ${form} must be a real directory`);
    const expected = form.startsWith('bc-') ? 'calculus-bc/may-2027/' : 'sat/1/';
    const entry = await readCompiledPlan(directory, `exams/${form}`, DISPLAY);
    if (entry.id !== expected + form) throw new Error(`${form} registers unexpected id ${entry.id}`);
    const profile = form.startsWith('bc-') ? 'calculus-bc/1' : 'sat/1';
    if (entry.profile !== profile) throw new Error(`${form} has invalid release profile ${entry.profile}; expected ${profile}`);
    const files = await readdir(directory);
    if (!files.includes('plan.js')) throw new Error(`${form} is missing plan.js`);
    const registry = {};
    runInNewContext(await readFile(resolve(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
    const envelope = registry[entry.id + '/plan'];
    const moduleIds = envelope?.payload?.plan?.modules?.map(module => module.id);
    const expectedModules = form.startsWith('bc-') ? MODULES.bc : MODULES.sat;
    if (!Array.isArray(moduleIds) || moduleIds.join('\n') !== expectedModules.join('\n'))
      throw new Error(`${form} has unexpected module inventory`);
    const payload = envelope.payload;
    const expectedTop = ['answers', 'plan.js', 'questions', ...(form.startsWith('sat-') ? ['route-keys'] : []), ...(payload.figures ? ['figures'] : [])].sort();
    const actualTop = (await readdir(directory)).sort();
    if (actualTop.join('\n') !== expectedTop.join('\n')) throw new Error(`${form} has extra or missing package files`);
    const assetHashes = payload.asset_hashes;
    if (!assetHashes || typeof assetHashes !== 'object') throw new Error(`${form} has malformed asset hashes`);
    for (const kind of ['questions', 'answers', ...(form.startsWith('sat-') ? ['route-keys'] : [])]) {
      const inventory = envelope.payload.asset_hashes?.[kind];
      const expectedIds = kind === 'route-keys' ? ['m1', 'r1'] : expectedModules;
      if (!inventory || Object.keys(inventory).sort().join('\n') !== [...expectedIds].sort().join('\n'))
        throw new Error(`${form} has malformed ${kind} module inventory`);
      const folder = resolve(directory, kind);
      if (!(await lstat(folder)).isDirectory() || (await readdir(folder)).sort().join('\n') !== expectedIds.map(id => `${id}.js`).sort().join('\n'))
        throw new Error(`${form} has extra or missing ${kind} files`);
      for (const id of expectedIds) {
        const file = resolve(directory, kind, `${id}.js`);
        const stat = await lstat(file).catch(() => null);
        if (!stat?.isFile()) throw new Error(`${form} is missing regular ${kind} file ${id}.js`);
        const digest = createHash('sha256').update(await readFile(file)).digest('hex');
        if (inventory[id] !== digest) throw new Error(`${form} ${kind}/${id}.js has an unexpected SHA-256`);
      }
    }
    if (Object.keys(assetHashes).some(kind => !['questions', 'answers', ...(form.startsWith('sat-') ? ['route-keys'] : [])].includes(kind)))
      throw new Error(`${form} has unexpected asset hash category`);
    const figures = payload.figures ?? {};
    for (const name of Object.keys(figures)) if (!(await lstat(resolve(directory, name))).isFile()) throw new Error(`${form} has non-regular figure ${name}`);
    const expectedFigures = Object.keys(figures).map(name => name.split('/')[1]).sort();
    const figureFolder = await lstat(resolve(directory, 'figures')).catch(() => null);
    if (expectedFigures.length ? !figureFolder?.isDirectory() || (await readdir(resolve(directory, 'figures'))).sort().join('\n') !== expectedFigures.join('\n') : figureFolder)
      throw new Error(`${form} has extra, missing, or linked figure files`);
    entries.push({ ...entry, sourceDirectory: directory, directory: `exams/${form}` });
  }
  return entries;
}

export { FORMS as RELEASE_PLAN_FORMS };
