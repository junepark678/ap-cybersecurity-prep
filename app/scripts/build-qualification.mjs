// Local ME0.8 web evidence. Only fresh, external directories can hold this development build.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, realpath, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { isAbsolute, join, relative, sep } from 'node:path';
import { build } from 'esbuild';
import { buildApp } from './build-app.mjs';
import { desktopExams, installedExams } from './read-package.ts';
import { releasedIds } from './released.ts';
import { FIXTURE_PLANS, readCompiledPlan } from './plan-catalogue.mjs';

const mode = process.argv[2] ?? '';
const calculator = mode === '--calculator';
const bcPilot = mode === '--bc-pilot';
const satPilot = mode === '--sat-pilot';
const pilot = bcPilot || satPilot;
assert(process.argv.length === 2 || (process.argv.length === 3 && (calculator || pilot)),
  'usage: node scripts/build-qualification.mjs [--calculator|--bc-pilot|--sat-pilot]');
const extraFixturePlans = calculator ? ['fx-calc'] : [];
const app = await realpath(new URL('..', import.meta.url));
const repo = await realpath(join(app, '..'));
const temp = await realpath(tmpdir());
const outside = relative(repo, temp);
assert(outside === '..' || outside.startsWith('..' + sep) || isAbsolute(outside), 'TMPDIR must be outside the checkout');
process.chdir(app);

const pins = JSON.parse(await readFile(join(repo, 'tests/fixtures/legacy-package-hashes.json'), 'utf8'));
const ids = await releasedIds(repo);
assert.deepEqual(ids, Object.keys(pins), 'released form list differs from qualification pins');

const root = await mkdtemp(join(temp, 'apcy-qualification-only-'));
const dist = join(root, 'dist');
const compiled = join(root, 'compiled');
let pilotPlan;
if (pilot) {
  const form = bcPilot ? 'bc-1' : 'sat-1';
  const authored = join(root, `${form}-authored`);
  pilotPlan = join(root, `${form}-compiled`);
  const blueprintArgs = ['run', '--locked', '--offline', 'apcy', 'blueprint', bcPilot ? 'bc' : 'sat', 'items', 'plan', form];
  if (satPilot) blueprintArgs.push('--complete');
  blueprintArgs.push('-o', authored);
  execFileSync(process.env.UV_BIN ?? 'uv', blueprintArgs, {
    cwd: repo, stdio: 'inherit', env: { ...process.env, UV_PROJECT_ENVIRONMENT: join(root, 'venv') },
  });
  execFileSync(process.env.UV_BIN ?? 'uv', ['run', '--locked', '--offline', 'apcy', 'compile-plan', authored, '-o', pilotPlan], {
    cwd: repo, stdio: 'inherit', env: { ...process.env, UV_PROJECT_ENVIRONMENT: join(root, 'venv') },
  });
}
for (const id of ids) {
  execFileSync(process.env.UV_BIN ?? 'uv', ['run', '--locked', '--offline', 'python', '-c', [
    'from pathlib import Path',
    'from sys import argv',
    'from apcy.assemble import main',
    'from apcy.release import canonical_source',
    'raise SystemExit(main([str(canonical_source(Path.cwd(), argv[1])), "-o", argv[2]]))',
  ].join('\n'), id, join(compiled, id)], {
    cwd: repo, stdio: 'inherit', env: { ...process.env, UV_PROJECT_ENVIRONMENT: join(root, 'venv') },
  });
}
const exams = await desktopExams(repo, compiled);
assert.deepEqual(Object.fromEntries(exams.packages.map(pack => [pack.exam, pack.exam_hash])), pins, 'legacy package hash drift');

const fixtures = await installedExams(false, repo);
const legacy = {
  packages: [...exams.packages, ...fixtures.packages],
  figures: new Map([...exams.figures, ...fixtures.figures]),
  define: {
    __ATTEMPT_CRITERIA__: JSON.stringify({
      ...JSON.parse(exams.define.__ATTEMPT_CRITERIA__),
      ...JSON.parse(fixtures.define.__ATTEMPT_CRITERIA__),
    }),
  },
};
await buildApp({ release: false, loadExams: () => legacy, extraFixturePlans,
  ...(pilot ? { includeFixturePlans: false, compiledPlanDirectories: [{ form: bcPilot ? 'bc-1' : 'sat-1', directory: pilotPlan }] } : {}), output: dist });
if (calculator) {
  await build({
    entryPoints: ['e2e/support/calculator-qualification-engine.ts'], bundle: true, minify: true, format: 'iife',
    target: ['es2020', 'safari16.4', 'chrome111'], outfile: join(dist, 'calculator-qualification-engine.js'),
  });
}
const plans = [];
for (const form of (pilot ? [bcPilot ? 'bc-1' : 'sat-1'] : [...FIXTURE_PLANS, ...extraFixturePlans])) {
  const entry = await readCompiledPlan(join(dist, 'exams', form), 'exams/' + form);
  plans.push({ id: entry.id, hash: entry.hash, manifestHash: entry.manifestHash });
}
await writeFile(join(dist, 'QUALIFICATION-ONLY.json'), JSON.stringify({
  purpose: 'qualification-only', release: false,
  revision: execFileSync('git', ['rev-parse', 'HEAD'], { cwd: repo, encoding: 'utf8' }).trim(),
  ...(pilot ? { pilot: bcPilot ? 'bc-1' : 'sat-1', sourcePlanHash: plans[0].hash } : {}),
  legacy: pins, plans,
  legacyFixtures: Object.fromEntries(fixtures.packages.map(pack => [pack.exam, pack.exam_hash])),
}, null, 2) + '\n');
console.log('QUALIFICATION ONLY: ' + dist);
