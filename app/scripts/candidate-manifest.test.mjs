import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import test from 'node:test';
import { makeManifest } from './candidate-manifest.mjs';

const legacy = Array.from({ length: 5 }, (_, i) => ({ id: `exam-${i + 1}`, hash: String(i) }));
const plans = [...Array.from({ length: 5 }, (_, i) => ({ id: `calculus-bc/may-2027/bc-${i + 1}`, hash: `b${i}`, manifestHash: `bc-content-${i}` })),
  ...Array.from({ length: 5 }, (_, i) => ({ id: `sat/1/sat-${i + 1}`, hash: `s${i}`, manifestHash: `sat-content-${i}` }))];
const planFiles = ['questions', 'answers'].flatMap(kind => [
  ...Array.from({ length: 5 }, (_, i) => Array.from({ length: 6 }, (_, n) => `exams/sat-${i + 1}/${kind}/module-${n}.js`)).flat(),
  ...Array.from({ length: 5 }, (_, i) => Array.from({ length: 4 }, (_, n) => `exams/bc-${i + 1}/${kind}/module-${n}.js`)).flat(),
]);
const rootFiles = ['index.html', 'app.js', 'app.css', 'THIRD-PARTY-LICENSES.txt', 'fonts/roboto/a.woff2'];
const files = Object.fromEntries([...rootFiles, ...planFiles].map(name => [name, 'a'.repeat(64)]));
const input = () => ({ files, legacy, plans, planFiles, rootFiles });

test('orders legacy and plan identities and returns a stable complete digest map', () => {
  const first = makeManifest(input());
  assert.deepEqual(makeManifest(input()), first);
  assert.deepEqual(first.exam_hashes, ['0','1','2','3','4','b0','b1','b2','b3','b4','s0','s1','s2','s3','s4']);
  assert.equal(Object.keys(first.files).length, Object.keys(files).length);
  assert.deepEqual(first.counts, { legacy_exams: 5, plans: 10, sat_module_files_per_kind: 30, bc_module_files_per_kind: 20 });
});

test('rejects malformed registration order and missing root assets', () => {
  assert.throws(() => makeManifest({ ...input(), legacy: [...legacy].reverse() }), /legacy exam order/);
  assert.throws(() => makeManifest({ ...input(), rootFiles: rootFiles.filter(file => file !== 'app.css') }), /missing expected root asset/);
});

test('CLI failure writes no partial JSON', async () => {
  const scratch = await mkdtemp(join(tmpdir(), 'candidate-manifest-'));
  try {
    const result = spawnSync(process.execPath, ['scripts/candidate-manifest.mjs', join(scratch, 'missing-dist'), join(scratch, 'plans')], {
      cwd: new URL('..', import.meta.url), encoding: 'utf8',
    });
    assert.notEqual(result.status, 0);
    assert.equal(result.stdout, '');
    assert.match(result.stderr, /candidate-manifest:/);
  } finally { await rm(scratch, { recursive: true, force: true }); }
});
