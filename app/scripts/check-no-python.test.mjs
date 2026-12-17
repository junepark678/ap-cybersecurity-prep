import assert from 'node:assert/strict';
import { mkdtemp, mkdir, rm, symlink, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const script = fileURLToPath(new URL('./check-no-python.mjs', import.meta.url));
let temp;
let dist;

test.beforeEach(async () => {
  temp = await mkdtemp(path.join(os.tmpdir(), 'no-python-'));
  dist = path.join(temp, 'dist');
  await mkdir(dist);
});

test.afterEach(async () => rm(temp, { recursive: true, force: true }));

function run(root = dist) {
  return spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
}

async function put(name, contents = 'fixture') {
  const file = path.join(dist, name);
  await mkdir(path.dirname(file), { recursive: true });
  await writeFile(file, contents);
}

test('accepts ordinary app assets and text that discusses Python', async () => {
  await writeFile(path.join(temp, 'validator.py'), '#!/usr/bin/env python3\n');
  await put('index.html', '<p>Python is a programming language.</p>');
  await put('assets/app.js', 'console.log("The Python topic is discussed here");');
  await put('notes.txt', 'A discussion of Python tools; no runtime is bundled.');
  const result = run();
  assert.equal(result.status, 0, result.stderr);
});

test('rejects interpreter prefixes, frameworks, and unreadable binary sidecars', async () => {
  for (const name of ['PyThOn3.14t', 'Python.framework', 'libPython3.so', 'pip3']) {
    await put(name);
    assert.match(run().stderr, /forbidden path/);
    await rm(path.join(dist, name));
  }
  await put('resource.bin', Buffer.from([0, 1, 2]));
  assert.match(run().stderr, /opaque file/);
});

test('rejects forbidden names at any depth, case insensitively', async () => {
  await put('assets/cache.PYC');
  const result = run();
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /assets\/cache\.PYC: forbidden path/);
});

test('rejects nested Python launchers by shebang', async () => {
  await put('assets/runner', '#!/usr/bin/env python3\nprint(1)\n');
  const result = run();
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /Python shebang/);
});

test('rejects package metadata that declares Python as a runtime', async () => {
  await put('package.json', '{"dependencies":{"python":"^3.12"}}');
  const result = run();
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /runtime\/dependency metadata/);
});

test('rejects missing roots and symlink inputs/entries', async () => {
  assert.notEqual(run(path.join(temp, 'missing')).status, 0);
  const linked = path.join(temp, 'linked');
  await symlink(dist, linked, 'dir');
  assert.match(run(linked).stderr, /real directory/);
  await symlink(path.join(temp, 'target'), path.join(dist, 'alias'));
  assert.match(run().stderr, /symlink is not allowed/);
});

test('rejects runtime dependency metadata but does not scan unrelated binary text', async () => {
  await put('runtime.yaml', 'requires-python: ">=3.12"\n');
  const result = run();
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /runtime\/dependency metadata/);
});

for (const name of ['python3.12', 'Python.EXE', 'pythonw.exe', 'Python.framework', 'PYTHON-tools', 'libPython3.so', 'PIP-run']) {
  test(`rejects nested paths beginning with an interpreter or tool name: ${name}`, async () => {
    await put(`assets/${name}${name === 'Python.framework' ? '/Resources/file' : ''}`);
    const result = run();
    assert.equal(result.status, 1);
    assert.ok(result.stderr.includes(`assets/${name}: forbidden path`), result.stderr);
  });
}
