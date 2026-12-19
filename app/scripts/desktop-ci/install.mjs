import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { globSync, lstatSync, mkdirSync, readFileSync } from 'node:fs';
import { join, resolve, sep } from 'node:path';

export function checksums(root, pattern) {
  const names = globSync(pattern, { cwd: root }).filter(name => lstatSync(join(root, name)).isFile()).sort();
  assert.ok(names.length, 'no files to hash in ' + root);
  return names.map(name => {
    const digest = createHash('sha256').update(readFileSync(join(root, name))).digest('hex');
    return digest + '  ' + name.split(sep).join('/') + '\n';
  }).join('');
}

export function run(command, args, options = {}) {
  return execFileSync(command, args, { stdio: 'inherit', timeout: 300_000, ...options });
}

export function one(root, pattern) {
  const matches = globSync(pattern, { cwd: root });
  assert.equal(matches.length, 1, 'expected exactly one ' + pattern + ' under ' + root + ', got ' + matches.length);
  return resolve(root, matches[0]);
}

export function install(bundle, work) {
  const root = join(work, 'installed');
  mkdirSync(root);
  // Materialize the runtime's own tree separately from the scanner's extraction.
  run(bundle, ['--appimage-extract'], { cwd: root, stdio: ['ignore', 'ignore', 'inherit'] });
  const installed = join(root, 'squashfs-root');
  return { installed, native: join(installed, 'usr/bin/practice-exam'), application: join(installed, 'AppRun') };
}
