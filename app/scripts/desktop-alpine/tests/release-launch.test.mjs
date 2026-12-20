import assert from 'node:assert/strict';
import { test } from 'node:test';
import { checkReleaseLaunch } from '../release-launch.mjs';

const bundle = { name: 'Practice_Exam-release-x86_64.AppImage', sha256: 'a'.repeat(64) };
const page = 'page: the packaged release catalogue and rendered content match';
const launch = {
  appimage: { file: bundle.name, bytes: 123, sha256: bundle.sha256 },
  distro: 'fedora45',
  session: 'x11',
  passed: true,
  checks: {
    [page]: { pass: true },
    'processes: program and both WebKit helpers run through the bundled loader': { pass: true },
    'processes: no host library or executable code is mapped': { pass: true },
    'close: exits 0': { pass: true, detail: { code: 0 } },
  },
};

test('accepts a successful Fedora release launch', () => checkReleaseLaunch(launch, bundle));

test('rejects a failed close despite a successful verdict', () => {
  const result = structuredClone(launch);
  result.checks['close: exits 0'] = { pass: false, detail: { code: 1 } };
  assert.throws(() => checkReleaseLaunch(result, bundle), /failed matrix check: close/);
});

test('requires an explicit success verdict', () => {
  for (const passed of [false, undefined, 'true']) {
    assert.throws(() => checkReleaseLaunch({ ...launch, passed }, bundle), /did not report success/);
  }
});

test('rejects a probe error', () => {
  assert.throws(() => checkReleaseLaunch({ ...launch, error: 'probe failed' }, bundle), /probe error/);
});

test('requires every mandatory check', () => {
  const result = structuredClone(launch);
  delete result.checks[page];
  assert.throws(() => checkReleaseLaunch(result, bundle), /missing mandatory matrix check/);
});
