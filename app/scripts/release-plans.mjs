import { lstat, readdir, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { readCompiledPlan } from './plan-catalogue.mjs';
import { runInNewContext } from 'node:vm';

const FORMS = [...Array.from({ length: 5 }, (_, i) => `bc-${i + 1}`), ...Array.from({ length: 5 }, (_, i) => `sat-${i + 1}`)];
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
    if (!entry.profile || entry.profile.startsWith('development')) throw new Error(`${form} has invalid release profile ${entry.profile}`);
    const files = await readdir(directory);
    if (!files.includes('plan.js')) throw new Error(`${form} is missing plan.js`);
    const registry = {};
    runInNewContext(await readFile(resolve(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
    const envelope = registry[entry.id + '/plan'];
    const modules = envelope?.payload?.plan?.modules;
    if (!Array.isArray(modules) || modules.length !== (form.startsWith('bc-') ? 4 : 6))
      throw new Error(`${form} must have ${form.startsWith('bc-') ? 4 : 6} modules`);
    const moduleIds = modules.map(module => module.id);
    if (new Set(moduleIds).size !== moduleIds.length || moduleIds.some(id => typeof id !== 'string'))
      throw new Error(`${form} has malformed module inventory`);
    for (const kind of ['questions', 'answers']) {
      const inventory = envelope.payload.asset_hashes?.[kind];
      if (!inventory || Object.keys(inventory).sort().join('\n') !== [...moduleIds].sort().join('\n'))
        throw new Error(`${form} has malformed ${kind} module inventory`);
      for (const id of moduleIds) {
        const file = resolve(directory, kind, `${id}.js`);
        if (!(await lstat(file).catch(() => null))?.isFile()) throw new Error(`${form} is missing separate ${kind} file ${id}.js`);
      }
    }
    entries.push({ ...entry, sourceDirectory: directory, directory: `exams/${form}` });
  }
  return entries;
}

export { FORMS as RELEASE_PLAN_FORMS };
