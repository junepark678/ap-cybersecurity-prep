import { createHash } from 'node:crypto';
import { lstat, readdir, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { readCompiledPlan } from './plan-catalogue.mjs';
import { canonical } from '../src/content/canonical.ts';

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

// Decode the compiler's JSON registration without evaluating the asset as a script.
async function registration(file, key) {
  if (!(await lstat(file)).isFile()) throw new Error(`${file} is not a regular package file`);
  const text = await readFile(file, 'utf8');
  const head = `(function(r){r[${JSON.stringify(key)}]=JSON.parse(`;
  const tail = ');})(self.APCY_DATA=self.APCY_DATA||{});\n';
  if (!text.startsWith(head) || !text.endsWith(tail)) throw new Error(`${file} must register ${key}`);
  const value = JSON.parse(JSON.parse(text.slice(head.length, -tail.length)));
  if (value.format !== 1 || value.schema_version !== 2 || !value.payload)
    throw new Error(`${file} has an invalid v2 envelope`);
  return value;
}

function matches(actual, expected) {
  const sorted = [...expected].sort();
  return actual.length === expected.length && [...actual].sort().every((id, i) => id === sorted[i]);
}

export async function releasePlans(root) {
  const base = resolve(root);
  const names = (await readdir(base)).sort();
  if (!matches(names, FORMS)) throw new Error(`release plans must contain exactly ${FORMS.join(', ')}`);
  const entries = [];
  for (const form of FORMS) {
    const directory = resolve(base, form);
    if (!(await lstat(directory)).isDirectory()) throw new Error(`release plan ${form} must be a real directory`);
    const expected = form.startsWith('bc-') ? 'calculus-bc/may-2027/' : 'sat/1/';
    const envelope = await registration(resolve(directory, 'plan.js'), expected + form + '/plan');
    const entry = await readCompiledPlan(directory, `exams/${form}`, DISPLAY);
    if (entry.id !== expected + form) throw new Error(`${form} registers unexpected id ${entry.id}`);
    const profile = form.startsWith('bc-') ? 'calculus-bc/1' : 'sat/1';
    if (entry.profile !== profile) throw new Error(`${form} has invalid release profile ${entry.profile}; expected ${profile}`);
    if (envelope.kind !== 'plan' || envelope.exam_hash !== envelope.payload.plan_hash)
      throw new Error(`${form} has a mismatched plan identity`);
    const moduleIds = envelope?.payload?.plan?.modules?.map(module => module.id);
    const expectedModules = form.startsWith('bc-') ? MODULES.bc : MODULES.sat;
    if (!Array.isArray(moduleIds) || moduleIds.join('\n') !== expectedModules.join('\n'))
      throw new Error(`${form} has unexpected module inventory`);
    const payload = envelope.payload;
    const assets = {};
    const kinds = ['questions', 'answers', 'route-keys'];
    const expectedTop = [...kinds, 'plan.js', ...(payload.figures ? ['figures'] : [])];
    if (!matches(await readdir(directory), expectedTop)) throw new Error(`${form} has extra or missing package files`);
    if (!matches(Object.keys(payload.asset_hashes ?? {}), kinds)) throw new Error(`${form} has malformed asset hashes`);
    for (const kind of kinds) {
      assets[kind] = {};
      const inventory = payload.asset_hashes[kind];
      const routes = form.startsWith('sat-') ? ['m1', 'r1'] : [];
      const expectedIds = kind === 'route-keys' ? routes : expectedModules;
      if (!inventory || !matches(Object.keys(inventory), expectedIds))
        throw new Error(`${form} has malformed ${kind} module inventory`);
      const folder = resolve(directory, kind);
      if (!(await lstat(folder)).isDirectory() || !matches(await readdir(folder), expectedIds.map(id => `${id}.js`)))
        throw new Error(`${form} has extra or missing ${kind} files`);
      for (const id of expectedIds) {
        const file = resolve(folder, `${id}.js`);
        const asset = await registration(file, `${entry.id}/${kind}/${id}`);
        if (asset.kind !== kind || asset.exam_hash !== entry.hash || asset.exam_id !== entry.id)
          throw new Error(`${file} does not belong to ${entry.id}/${kind}`);
        const digest = createHash('sha256').update(canonical(asset.payload)).digest('hex');
        if (inventory[id] !== digest) throw new Error(`${form} ${kind}/${id}.js has an unexpected SHA-256`);
        assets[kind][id] = asset.payload;
      }
    }
    const planHash = createHash('sha256').update(canonical({ plan: payload.plan, profile: payload.profile, assets })).digest('hex');
    if (envelope.exam_hash !== planHash) throw new Error(`${form} has a mismatched plan identity`);
    const { manifest_hash: manifestHash, ...body } = payload;
    if (createHash('sha256').update(canonical(body)).digest('hex') !== manifestHash)
      throw new Error(`${form} has a mismatched manifest hash`);
    entries.push({ ...entry, sourceDirectory: directory, directory: `exams/${form}` });
  }
  return entries;
}

export { FORMS as RELEASE_PLAN_FORMS };
