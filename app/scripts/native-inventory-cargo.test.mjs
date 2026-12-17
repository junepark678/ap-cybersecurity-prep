// Runs the real `cargo metadata --locked` against a small offline workspace: crates are served from a
// directory source standing in for crates.io, so no network or registry state is needed.

import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { buildInventory } from './native-inventory.mjs';
import { cargoMetadata } from './native-inventory-cargo.mjs';
import { parsePolicy } from './native-inventory-policy.mjs';

const cli = fileURLToPath(new URL('./native-inventory.mjs', import.meta.url));
const REGISTRY = 'registry+https://github.com/rust-lang/crates.io-index';
const hash = value => createHash('sha256').update(value).digest('hex');
const cargo = !spawnSync('cargo', ['--version']).error;
const MPL_TEXT = 'Mozilla Public License Version 2.0 (fixture text)\n';

async function fixture(t) {
  const dir = await mkdtemp(path.join(os.tmpdir(), 'native inventory cargo-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const put = async (name, content) => {
    await mkdir(path.dirname(path.join(dir, name)), { recursive: true });
    await writeFile(path.join(dir, name), content);
  };
  await put('.cargo/config.toml', '[source.crates-io]\nreplace-with = "vendored"\n[source.vendored]\ndirectory = "vendor"\n');
  const crates = {
    'leaf-mit': { license: 'MIT', text: 'MIT fixture text\n' },
    'leaf-mpl': { license: 'MPL-2.0', text: MPL_TEXT },
    'macro-dep': { license: 'GPL-3.0-only', lib: '[lib]\nproc-macro = true\n' },
    'build-helper': { license: 'GPL-3.0-only' },
    'dev-only': { license: 'GPL-3.0-only' },
  };
  for (const [name, spec] of Object.entries(crates)) {
    await put(`vendor/${name}/Cargo.toml`, `[package]\nname = "${name}"\nversion = "1.2.3"\nedition = "2021"\nlicense = "${spec.license}"\n${spec.lib ?? ''}`);
    await put(`vendor/${name}/src/lib.rs`, '');
    await put(`vendor/${name}/.cargo-checksum.json`, JSON.stringify({ files: {}, package: hash(name) }));
    if (spec.text) await put(`vendor/${name}/LICENSE`, spec.text);
  }
  await put('Cargo.toml', '[package]\nname = "fixture-shell"\nversion = "0.3.0"\nedition = "2021"\n[dependencies]\n' +
    'leaf-mit = "1"\nleaf-mpl = "1"\nmacro-dep = "1"\n[build-dependencies]\nbuild-helper = "1"\n[dev-dependencies]\ndev-only = "1"\n');
  await put('src/main.rs', 'fn main() {}\n');
  await put('build.rs', 'fn main() {}\n');
  const lock = spawnSync('cargo', ['generate-lockfile', '--offline'], { cwd: dir, encoding: 'utf8' });
  assert.equal(lock.status, 0, lock.stderr);
  return { dir, put, manifest: path.join(dir, 'Cargo.toml') };
}

const review = {
  name: 'leaf-mpl', version: '1.2.3', applied: ['MPL-2.0'], basis: 'ADR 0002 section 8', unmodified: true,
  texts: { LICENSE: hash(MPL_TEXT) },
};
const policy = (crates = []) => parsePolicy({
  schema: 1, permissive: ['MIT', 'Apache-2.0'], extended: ['MPL-2.0'], copyleft: ['MPL-2.0'], libraries: [], exceptions: {},
  registries: [REGISTRY], crates, components: [], osProvided: [], installDifferences: [],
});

test('real cargo metadata: runtime, build-only and development crates are separated', { skip: !cargo }, async t => {
  const { manifest } = await fixture(t);
  const options = { manifest, targets: ['x86_64-unknown-linux-gnu'], native: process.execPath };
  // The MPL-2.0 crate is runtime and needs its review; the GPL crates are not redistributed.
  await assert.rejects(buildInventory({ ...options, policy: policy() }), /leaf-mpl 1\.2\.3: MPL-2\.0 needs a reviewed policy entry/);
  const { inventory, notices } = await buildInventory({ ...options, policy: policy([review]) });
  assert.deepEqual(inventory.runtime, ['cargo:fixture-shell@0.3.0', 'cargo:leaf-mit@1.2.3', 'cargo:leaf-mpl@1.2.3']);
  assert.deepEqual(inventory.crates.buildOnly.map(item => item.name), ['build-helper', 'macro-dep']);
  assert.ok(!JSON.stringify(inventory).includes('dev-only'));
  assert.equal(inventory.crates.runtime[1].source.sha256, hash('leaf-mpl'));
  assert.equal(inventory.crates.runtime[1].approval, 'ADR 0002 section 8');
  assert.match(notices, /MIT fixture text/);
  assert.match(notices, /Mozilla Public License Version 2\.0 \(fixture text\)/);
  assert.ok(!notices.includes('GPL'));
});

test('real cargo metadata: lock drift fails instead of resolving a new crate silently', { skip: !cargo }, async t => {
  const { manifest, put } = await fixture(t);
  assert.equal(cargoMetadata({ manifest }).packages.length, 6);
  const original = await readFile(manifest, 'utf8');
  // A crate that is available but not locked: cargo --locked must refuse to add it.
  await put('vendor/unlocked/Cargo.toml', '[package]\nname = "unlocked"\nversion = "1.0.0"\nedition = "2021"\nlicense = "MIT"\n');
  await put('vendor/unlocked/src/lib.rs', '');
  await put('vendor/unlocked/.cargo-checksum.json', JSON.stringify({ files: {}, package: hash('unlocked') }));
  await put('Cargo.toml', original.replace('leaf-mit = "1"', 'leaf-mit = "1"\nunlocked = "1"'));
  assert.throws(() => cargoMetadata({ manifest }), /cargo metadata failed:[\s\S]*lock/i);
  await assert.rejects(buildInventory({ manifest, targets: [], native: process.execPath, policy: policy([review]) }),
    /cargo metadata failed/);
});

test('the command line produces the inventory and the Rust notices once', { skip: !cargo }, async t => {
  const { manifest, dir } = await fixture(t);
  const policyFile = path.join(dir, 'policy.json');
  await writeFile(policyFile, JSON.stringify({
    schema: 1, permissive: ['MIT'], extended: ['MPL-2.0'], copyleft: ['MPL-2.0'], libraries: [], exceptions: {}, registries: [REGISTRY],
    crates: [review], components: [], osProvided: [], installDifferences: [],
  }));
  const output = path.join(dir, 'inventory.json');
  const notices = path.join(dir, 'rust-notices.txt');
  const args = ['--manifest', manifest, '--target', 'x86_64-unknown-linux-gnu', '--native', process.execPath, '--policy', policyFile,
    '--output', output, '--notices', notices];
  const run = () => spawnSync(process.execPath, [cli, ...args], { encoding: 'utf8' });
  const first = run();
  assert.equal(first.status, 0, first.stderr);
  assert.match(first.stdout, /2 runtime crates, 0 bundled components, 1 binaries, 2 build-only crates/);
  const inventory = JSON.parse(await readFile(output, 'utf8'));
  assert.equal(inventory.binaries[hash(await readFile(process.execPath))], 'cargo:fixture-shell@0.3.0');
  assert.equal(inventory.inputs.policy, hash(await readFile(policyFile)));
  assert.match(await readFile(notices, 'utf8'), /RUST CRATES LINKED INTO THE DESKTOP SHELL/);
  // A leftover inventory must never pass for a new build.
  const second = run();
  assert.equal(second.status, 1);
  assert.match(second.stderr, /EEXIST/);
  // Unknown or unreviewed licences fail the command and write nothing.
  await rm(output);
  await rm(notices);
  await writeFile(policyFile, JSON.stringify({ ...JSON.parse(await readFile(policyFile, 'utf8')), crates: [] }));
  const failed = run();
  assert.equal(failed.status, 1);
  assert.match(failed.stderr, /native-inventory: native inventory failed \(1 problem\)/);
  await assert.rejects(readFile(output), { code: 'ENOENT' });
});

test('the notices command runs before bundling and the post-bundle inventory must agree with what was packed', { skip: !cargo }, async t => {
  const { manifest, dir } = await fixture(t);
  const policyFile = path.join(dir, 'policy.json');
  const withReview = crates => JSON.stringify({
    schema: 1, permissive: ['MIT'], extended: ['MPL-2.0'], copyleft: ['MPL-2.0'], libraries: [], exceptions: {}, registries: [REGISTRY],
    crates, components: [], osProvided: [], installDifferences: [],
  });
  await writeFile(policyFile, withReview([review]));
  const notices = path.join(dir, 'rust-notices.txt');
  const crates = path.join(dir, 'crates.json');
  const command = path.join(path.dirname(cli), 'native-inventory-rust-notices.mjs');
  const notice = (...args) => spawnSync(process.execPath, [command, '--manifest', manifest, '--target', 'x86_64-unknown-linux-gnu',
    '--policy', policyFile, ...args], { encoding: 'utf8' });

  // Before bundling: no binary, no bundle.
  const first = notice('--output', notices, '--crates', crates);
  assert.equal(first.status, 0, first.stderr);
  assert.match(first.stderr, /2 runtime crates for x86_64-unknown-linux-gnu; notices sha256 [0-9a-f]{64}/);
  const written = await readFile(notices, 'utf8');
  assert.match(written, /fixture-shell 0\.3\.0 links the 2 third-party Rust crates/);
  assert.match(written, /Mozilla Public License Version 2\.0 \(fixture text\)/);
  assert.ok(!written.includes('GPL'));
  const summary = JSON.parse(await readFile(crates, 'utf8'));
  assert.equal(summary.inputs.notices, hash(written));
  assert.equal(summary.inputs.cargoLock, hash(await readFile(path.join(dir, 'Cargo.lock'))));
  assert.deepEqual(summary.crates.buildOnly.map(item => item.name), ['build-helper', 'macro-dep']);
  // Standard output when no file is named; an existing file is never overwritten.
  assert.equal(notice().stdout, written);
  assert.match(notice('--output', notices).stderr, /EEXIST/);
  // --check compares a packed copy and writes nothing.
  assert.equal(notice('--check', notices).status, 0);
  await writeFile(notices, written + 'tampered\n');
  const stale = notice('--check', notices);
  assert.equal(stale.status, 1);
  assert.match(stale.stderr, /differs from the notices derived now/);

  // After bundling: the same notices are demanded of the full inventory.
  await writeFile(notices, written);
  const inventory = (...args) => spawnSync(process.execPath, [cli, '--manifest', manifest, '--target', 'x86_64-unknown-linux-gnu',
    '--native', process.execPath, '--policy', policyFile, ...args], { encoding: 'utf8' });
  const ok = inventory('--output', path.join(dir, 'inventory.json'), '--expect-notices', notices);
  assert.equal(ok.status, 0, ok.stderr);
  assert.equal(JSON.parse(await readFile(path.join(dir, 'inventory.json'), 'utf8')).inputs.notices, hash(written));
  await writeFile(notices, written + 'tampered\n');
  const drift = inventory('--output', path.join(dir, 'inventory2.json'), '--expect-notices', notices);
  assert.equal(drift.status, 1);
  assert.match(drift.stderr, /Rust notices packed before bundling differ/);
  await assert.rejects(readFile(path.join(dir, 'inventory2.json')), { code: 'ENOENT' });

  // An unreviewed licence stops the command, names the blocked target and writes nothing.
  await writeFile(policyFile, withReview([]));
  const refused = notice('--output', path.join(dir, 'refused.txt'), '--crates', path.join(dir, 'refused.json'));
  assert.equal(refused.status, 1);
  assert.match(refused.stderr, /^native-inventory-rust-notices: native inventory failed \(1 problem\)/);
  assert.match(refused.stderr, /blocked targets: x86_64-unknown-linux-gnu \(1 crate\)/);
  await assert.rejects(readFile(path.join(dir, 'refused.txt')), { code: 'ENOENT' });
  await assert.rejects(readFile(path.join(dir, 'refused.json')), { code: 'ENOENT' });
});
