#!/usr/bin/env node
import { readFile, readdir } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { installedExams } from './read-package.ts';
import { releasedIds } from './released.ts';
import { releasePlans } from './release-plans.mjs';
import { planCatalogue } from './plan-catalogue.mjs';
import { checkCatalogue } from './desktop-ci/release.mjs';
import { sha256, walk } from './check-no-python-files.mjs';
import { checkFonts, readManifest } from './fonts.mjs';
import { readBank, RELEASE_PROGRAMS } from './trainer-packs.mjs';

const FORMS = ['bc-1','bc-2','bc-3','bc-4','bc-5','sat-1','sat-2','sat-3','sat-4','sat-5'];
const LEGACY = ['exam-1','exam-2','exam-3','exam-4','exam-5'];
const TOP = ['THIRD-PARTY-LICENSES.txt','app.css','app.js','exams','fonts','index.html','licences'];

function same(actual, expected, where) {
  if (actual.length !== expected.length || [...actual].sort().join('\n') !== [...expected].sort().join('\n'))
    throw new Error(`${where}: expected exactly ${expected.join(', ')}`);
}

export function makeManifest({ files, legacy, plans, planFiles, rootFiles }) {
  if (legacy.map(item => item.id).join('\n') !== LEGACY.join('\n')) throw new Error('legacy exam order');
  const orderedPlans = FORMS.map(form => form.startsWith('bc-') ? `calculus-bc/may-2027/${form}` : `sat/1/${form}`);
  if (plans.map(item => item.id).join('\n') !== orderedPlans.join('\n')) throw new Error('release plan order');
  if (!rootFiles.includes('index.html') || !rootFiles.includes('app.js') || !rootFiles.includes('app.css') ||
      !rootFiles.includes('THIRD-PARTY-LICENSES.txt') || !rootFiles.some(name => name.startsWith('fonts/')))
    throw new Error('missing expected root asset');
  const satModules = planFiles.filter(name => /^exams\/sat-[1-5]\/(?:questions|answers)\//.test(name)).length;
  const bcModules = planFiles.filter(name => /^exams\/bc-[1-5]\/(?:questions|answers)\//.test(name)).length;
  if (satModules !== 60 || bcModules !== 40) throw new Error(`unexpected compiled module file counts: SAT ${satModules}, BC ${bcModules}`);
  return {
    schema_version: 1,
    files: Object.fromEntries(Object.keys(files).sort().map(key => [key, files[key]])),
    legacy: legacy.map(({ id, hash }) => ({ id, exam_hash: hash })),
    plans: plans.map(({ id, hash, manifestHash }) => ({ id, exam_hash: hash, content_id: manifestHash })),
    exam_hashes: [...legacy.map(item => item.hash), ...plans.map(item => item.hash)],
    counts: { legacy_exams: legacy.length, plans: plans.length, sat_module_files_per_kind: 30, bc_module_files_per_kind: 20 },
  };
}

export async function createCandidateManifest(dist, compiledPlans, appRoot) {
  const root = resolve(appRoot);
  const output = resolve(dist);
  const compiled = resolve(compiledPlans);
  const trainer = RELEASE_PROGRAMS.length > 0;
  same(await readdir(output), trainer ? [...TOP, 'trainer'] : TOP, 'release root assets');
  if (trainer) await readBank(resolve(output, 'trainer'), { complete: true });
  const fontCheck = checkFonts(readManifest().manifest, { release: true });
  const expectedFonts = fontCheck.copies.map(copy => copy.to).sort();
  const actualFonts = (await walk(resolve(output, 'fonts'), () => {}));
  same(Object.keys(actualFonts).map(name => `fonts/${name}`).sort(), expectedFonts, 'release font assets');
  const ids = await releasedIds(resolve(root, '..'));
  same(ids, LEGACY, 'released exam registrations');
  const { packages, figures } = await installedExams(true, resolve(root, '..'));
  const stagedPlans = await releasePlans(compiled);
  const development = JSON.parse(await readFile(resolve(root, 'src/content/generated/profiles.development.json'), 'utf8'));
  const expectedPlans = planCatalogue(stagedPlans, { release: true, developmentProfiles: development }).listed
    .map(({ sourceDirectory, ...entry }) => entry);
  if (expectedPlans.length !== stagedPlans.length) throw new Error('unexpected non-release plan registration');
  await checkCatalogue(output, ids, { packages, figures, releasePlans: stagedPlans, planCatalogue: expectedPlans });
  const files = await walk(output, () => {});
  for (const { from, to } of fontCheck.copies) {
    if (files[to] !== sha256(await readFile(from))) throw new Error(`vendored font file differs: ${to}`);
  }
  const notices = await readFile(resolve(output, 'THIRD-PARTY-LICENSES.txt'), 'utf8');
  if (!notices.trim()) throw new Error('missing third-party notices');
  const css = await readFile(resolve(output, 'app.css'), 'utf8');
  for (const match of css.matchAll(/url\(\s*["']?([^"')]+)["']?\s*\)/gi)) {
    if (match[1].startsWith('data:')) continue;
    const local = match[1].replace(/^\.\//, '');
    if (!files[local]) throw new Error(`missing or external CSS resource: ${local}`);
  }
  // Keep these derived from the checked compiler inputs, not the release tree under examination.
  const legacy = packages.map(pack => ({ id: pack.exam, hash: pack.exam_hash }));
  const rootFiles = Object.keys(files).filter(name => !name.startsWith('exams/'));
  return makeManifest({ files, legacy, plans: expectedPlans, planFiles: Object.keys(files), rootFiles });
}

export async function main(args) {
  if (args.length !== 2) throw new Error('usage: node scripts/candidate-manifest.mjs DIST COMPILED_PLANS');
  const appRoot = fileURLToPath(new URL('..', import.meta.url));
  const manifest = await createCandidateManifest(args[0], args[1], appRoot);
  return JSON.stringify(manifest, null, 2) + '\n';
}

if (import.meta.main) {
  try { process.stdout.write(await main(process.argv.slice(2))); }
  catch (error) { process.stderr.write(`candidate-manifest: ${error.message}\n`); process.exitCode = 1; }
}
