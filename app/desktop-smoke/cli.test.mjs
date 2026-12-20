// The command line of smoke.mjs: what it refuses before it starts anything.
// Run with `node --test desktop-smoke/`.

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const script = fileURLToPath(new URL('./smoke.mjs', import.meta.url));

function scratch(t) {
  const dir = mkdtempSync(join(tmpdir(), 'apcy-smoke-cli-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return dir;
}

function executable(path, text = '#!/bin/sh\nexit 0\n') {
  mkdirSync(join(path, '..'), { recursive: true });
  writeFileSync(path, text);
  chmodSync(path, 0o755);
  return path;
}

function smoke(args, env = {}) {
  return spawnSync(process.execPath, [script, ...args], {
    encoding: 'utf8',
    env: { PATH: '/nonexistent', ...env },
    timeout: 20_000,
  });
}

test('--help prints usage and exits 0; --list prints every check id', () => {
  const help = smoke(['--help']);
  assert.equal(help.status, 0);
  assert.match(help.stdout, /usage: node desktop-smoke\/smoke\.mjs/);
  const list = smoke(['--list']);
  assert.equal(list.status, 0);
  const ids = list.stdout.trim().split('\n').map((line) => line.split('\t')[0]);
  assert.ok(ids.includes('blob.own-marked') && ids.includes('kill.sigkill-tree') && ids.includes('csp.violations'));
  assert.equal(new Set(ids).size, ids.length);
});

test('an unknown option is a usage error', () => {
  const result = smoke(['--bogus']);
  assert.equal(result.status, 2);
  assert.match(result.stderr, /desktop-smoke: /);
});

test('selector overrides cannot substitute other controls for the Home roundtrip', () => {
  for (const flag of ['--app-export-selector', '--app-import-selector']) {
    const result = smoke([flag, '#other', '--list']);
    assert.equal(result.status, 2);
    assert.ok(result.stderr.includes(flag));
  }
});

test('the release identifier is refused', { skip: process.platform !== 'linux' }, () => {
  const result = smoke(['--identifier', 'dev.apcyprep.practice']);
  assert.equal(result.status, 2);
  assert.match(result.stderr, /development build/);
});

test('a missing binary, a release build, and a missing environment stop the run with status 2', { skip: process.platform !== 'linux' }, (t) => {
  const dir = scratch(t);
  assert.match(smoke(['--app', join(dir, 'nope')]).stderr, /missing or not executable/);

  const release = executable(join(dir, 'release-app'), '#!/bin/sh\n# dev.apcyprep.practice\n');
  const releaseRun = smoke(['--app', release]);
  assert.equal(releaseRun.status, 2);
  assert.match(releaseRun.stderr, /not the development build/);

  const dev = executable(join(dir, 'dev-app'), '#!/bin/sh\n# dev.apcyprep.practice.dev\n');
  const bin = join(dir, 'bin');
  mkdirSync(bin);
  // which() needs sh, but no driver installed on the host should be visible.
  symlinkSync('/bin/sh', join(bin, 'sh'));
  const env = { PATH: bin };
  assert.match(smoke(['--app', dev], env).stderr, /tauri-driver is not on PATH/);
  executable(join(bin, 'tauri-driver'));
  const noNative = smoke(['--app', dev], env);
  assert.equal(noNative.status, 2);
  assert.match(noNative.stderr, /WebKitWebDriver is not on PATH/);

  executable(join(bin, 'WebKitWebDriver'));
  const noDisplay = smoke(['--app', dev], env);
  assert.equal(noDisplay.status, 2);
  assert.match(noDisplay.stderr, /DISPLAY is not set/);

  const noBus = smoke(['--app', dev], { ...env, DISPLAY: ':99' });
  assert.equal(noBus.status, 2);
  assert.match(noBus.stderr, /session bus/);
});
