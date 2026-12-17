// Exercise the real package manager and both Tauri runners in a disposable
// project. An unrelated build error is not evidence that --locked arrived.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const cwd = mkdtempSync(join(tmpdir(), 'desktop locks-'));
function drift(file, pattern, replacement) {
  const path = join(cwd, file);
  const original = readFileSync(path, 'utf8');
  const edited = original.replace(pattern, replacement);
  assert.notEqual(edited, original, 'failed to seed ' + file);
  writeFileSync(path, edited);
  return () => assert.equal(readFileSync(path, 'utf8'), edited, file + ' was rewritten');
}

function expectFailure(command, args, diagnostic) {
  const result = spawnSync(command, args, { cwd, encoding: 'utf8', timeout: 120_000 });
  if (result.error) throw result.error;
  assert.ok(result.status > 0, 'drift did not fail the build');
  assert.match(result.stdout + result.stderr, diagnostic);
}

try {
  for (const file of ['package.json', 'pnpm-workspace.yaml', 'pnpm-lock.yaml', 'src-tauri']) {
    cpSync(file, join(cwd, file), {
      recursive: true, filter: path => !/^src-tauri[\\/](?:icons|target|gen)$/.test(path),
    });
  }
  const checkPnpm = drift('pnpm-lock.yaml', /(?<='@tauri-apps\/cli':\s+specifier: )2\.13\.1/, '0.0.0');
  for (const script of ['desktop:dev-build', 'desktop:build']) {
    expectFailure(process.env.npm_execpath ?? 'pnpm', [script], /ERR_PNPM_OUTDATED_LOCKFILE/);
    checkPnpm();
    console.log(script + ' rejected pnpm-lock.yaml drift');
  }
  cpSync('pnpm-lock.yaml', join(cwd, 'pnpm-lock.yaml'));

  mkdirSync(join(cwd, 'dist'));
  cpSync('index.html', join(cwd, 'dist/index.html'));
  const checkCargo = drift('src-tauri/Cargo.lock', /(?<=name = "practice-exam"\s+version = ")[^"]+/, '0.0.0');
  for (const mode of ['dev', 'release']) {
    expectFailure(process.execPath, [resolve('scripts/build-desktop.mjs'), mode], /Cargo\.lock[^\n]*--locked/);
    checkCargo();
    console.log(mode + ': Tauri forwarded --locked and Cargo rejected Cargo.lock drift');
  }
} finally {
  rmSync(cwd, { recursive: true, force: true });
}
