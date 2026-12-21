// Opt-in Form 1 browser proof. The desktop sitting uses the same external route ledger.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { basename, dirname, isAbsolute, join, relative, resolve } from 'node:path';
import { stripVTControlCharacters } from 'node:util';
import { readCompiledPlan } from './plan-catalogue.mjs';
import { pilotRoutes } from '../e2e/support/sat-pilot-ledger.ts';

const root = realpathSync(new URL('../..', import.meta.url));
assert.equal(process.argv.length, 5, 'Usage: node scripts/qualify-sat-pilot.mjs DIST NEW_DIRECTORY BUILD_REVISION');
const revision = process.argv[4];
assert.match(revision, /^[0-9a-f]{40}$/);
const dist = realpathSync(process.argv[2]);
const output = resolve(process.argv[3]);
const parent = realpathSync(dirname(output));
const relativePath = relative(root, join(parent, basename(output)));
assert(relativePath === '..' || relativePath.startsWith('../') || isAbsolute(relativePath), 'Use external output');
const read = path => JSON.parse(readFileSync(path, 'utf8'));
const manifest = read(join(dist, 'QUALIFICATION-ONLY.json'));
assert.equal(manifest.purpose, 'qualification-only');
assert.equal(manifest.release, false);
assert.equal(manifest.pilot, 'sat-1');
assert.equal(manifest.revision, revision, 'Unexpected SAT pilot build revision');
// Independent pins for the accepted Form 1 package. Re-read the actual distribution too.
const plan = {
  id: 'sat/1/sat-1',
  hash: '7c67d7d0d17bb3b2d99a1c4f9c2ca78c50e065c84133cac32be1fff35b9900e6',
  manifestHash: '7373943bfb471669c4003cce083fefd72a1f862b80063ce559f0f5463649855a',
};
assert.deepEqual(manifest.plans, [plan]);
assert.equal(manifest.sourcePlanHash, plan.hash);
const { id, hash, manifestHash } = await readCompiledPlan(join(dist, 'exams', 'sat-1'), 'exams/sat-1');
assert.deepEqual({ id, hash, manifestHash }, plan);
mkdirSync(output);
writeFileSync(join(output, 'build.json'), JSON.stringify(manifest, null, 2) + '\n');
const routes = pilotRoutes();
writeFileSync(join(output, 'routes.json'), JSON.stringify(routes) + '\n');
const dependencies = realpathSync(join(root, 'app/node_modules'));

function run(stage, seed, args) {
  const result = spawnSync('podman', [
    'run', '--rm', '--pull=never', '--network=none', '--userns=keep-id', '--ipc=host',
    '-v', root + ':/src:ro', '-v', dependencies + ':/src/app/node_modules:ro',
    '-v', dist + ':/dist:ro', '-v', output + ':/out', '-w', '/src/app',
    '-e', 'APCY_E2E_DIST=/dist', '-e', 'APCY_E2E_OUT=/out/' + stage,
    '-e', 'APCY_SAT_REVISION=' + revision, '-e', 'APCY_SAT_PLAN_HASH=' + plan.hash,
    '-e', 'APCY_SAT_NEGATIVE_SEED=' + seed, 'localhost/apcy-rc1-e2e:1',
    'node_modules/.bin/playwright', 'test', '-c', 'playwright.sat-pilot.config.ts', ...args,
  ], { encoding: 'utf8' });
  if (result.error) throw result.error;
  writeFileSync(join(output, stage + '.log'), result.stdout + result.stderr);
  writeFileSync(join(output, stage + '.exit'), result.status + '\n');
  console.log(stage, 'exit', result.status, output);
  return { status: result.status, report: read(join(output, stage, 'results.json')) };
}

const seed = process.env.APCY_SAT_NEGATIVE_SEED || '';
assert(!seed || routes.some(route => route.name === seed), 'Unknown negative seed');
const positive = run('routes', seed, ['--workers=3']);
assert.equal(positive.status, 0, 'SAT pilot failed');
assert(!seed, 'A seeded positive run must never qualify');
const { expected, skipped, unexpected, flaky } = positive.report.stats;
assert.deepEqual([expected, skipped, unexpected, flaky], [15, 0, 0, 0]);
const negative = run('negative', 'lower-lower', ['--project=chromium-sat-pilot', '-g', 'lower-lower']);
assert.equal(negative.status, 1);
const stats = negative.report.stats;
assert.deepEqual([stats.expected, stats.skipped, stats.unexpected, stats.flaky], [0, 0, 1, 0]);
const [spec] = negative.report.suites[0].specs;
assert(spec.title.startsWith('SAT-1 pilot lower-lower:'));
const [result] = spec.tests[0].results;
assert.equal(result.status, 'failed');
assert.equal(result.errors.length, 1);
const message = stripVTControlCharacters(result.errors[0].message);
assert(message.startsWith('Error: independent SAT route score\n'));
assert(message.includes('Expected: "35/90"\nReceived: "36/90"'));
console.log('PASS SAT-1 browser pilot and negative control');
