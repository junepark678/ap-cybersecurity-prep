import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdir, mkdtemp, readFile, rm, symlink, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import { buildInventory, checkContract, defaultPolicy } from './native-inventory.mjs';
import { debDependencies, globToRegExp } from './native-inventory-bundle.mjs';
import { classify, parseLock, shellPackage } from './native-inventory-cargo.mjs';
import { renderNotices } from './native-inventory-crates.mjs';
import { clauses, elect, parseExpression } from './native-inventory-licence.mjs';
import { loadPolicy, parsePolicy } from './native-inventory-policy.mjs';

const cli = fileURLToPath(new URL('./native-inventory.mjs', import.meta.url));
const REGISTRY = 'registry+https://github.com/rust-lang/crates.io-index';
const hash = value => createHash('sha256').update(value).digest('hex');
const elf = (...marks) => Buffer.concat([Buffer.from('7f454c46', 'hex'), Buffer.from(marks.join('|'))]);

const basePolicy = (extra = {}) => ({
  schema: 1,
  permissive: ['MIT', 'BSD-3-Clause', 'BSD-2-Clause', 'ISC', '0BSD', 'Apache-2.0'],
  extended: ['MPL-2.0', 'Unicode-3.0', 'Zlib'],
  copyleft: ['MPL-2.0'],
  libraries: ['LGPL-2.1-or-later'],
  exceptions: {},
  registries: [REGISTRY],
  crates: [], components: [], osProvided: [], installDifferences: [],
  ...extra,
});

async function workspace(t) {
  const dir = await mkdtemp(path.join(os.tmpdir(), 'native inventory-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const at = (...parts) => path.join(dir, ...parts);
  const put = async (name, content) => {
    await mkdir(path.dirname(at(name)), { recursive: true });
    await writeFile(at(name), content);
    return at(name);
  };
  return { at, put };
}

// Synthetic cargo metadata. specs: { name, license, kinds, source, version, files }.
// edges: [from, to, kind] with kind null (normal), 'build' or 'dev'.
async function synthetic(t, specs, edges) {
  const { at, put } = await workspace(t);
  const packages = [];
  let lock = '';
  for (const spec of specs) {
    const version = spec.version ?? '1.0.0';
    const member = spec.member ?? false;
    const id = member ? 'path+file:///ws#' + spec.name + '@' + version : REGISTRY + '#' + spec.name + '@' + version;
    if (!member) await mkdir(at('crates', spec.name + '-' + version), { recursive: true });
    for (const [file, text] of Object.entries(member ? {} : spec.files ?? { LICENSE: spec.name + ' licence text' })) {
      await put('crates/' + spec.name + '-' + version + '/' + file, text);
    }
    const checksum = hash(spec.name + version);
    if (!member) lock += `[[package]]\nname = "${spec.name}"\nversion = "${version}"\nsource = "${spec.source ?? REGISTRY}"\nchecksum = "${checksum}"\n\n`;
    else lock += `[[package]]\nname = "${spec.name}"\nversion = "${version}"\n\n`;
    packages.push({
      name: spec.name, version, id, license: spec.license === undefined ? 'MIT' : spec.license,
      source: member ? null : spec.source ?? REGISTRY, repository: spec.repository ?? null,
      manifest_path: at('crates', spec.name + '-' + version, 'Cargo.toml'),
      targets: [{ kind: spec.kinds ?? ['lib'], name: spec.name }],
    });
  }
  const idOf = name => packages.find(pkg => pkg.name === name).id;
  const nodes = packages.map(pkg => ({
    id: pkg.id,
    deps: edges.filter(([from]) => from === pkg.name).map(([, to, kind]) => ({
      name: to, pkg: idOf(to), dep_kinds: [{ kind: kind ?? null, target: null }],
    })),
  }));
  return {
    at, put, lock,
    metadata: {
      version: 1, packages, workspace_root: at('ws'),
      workspace_members: packages.filter((pkg, index) => specs[index].member).map(pkg => pkg.id),
      resolve: { nodes, root: null },
    },
  };
}

const shellSpec = { name: 'shell', member: true, kinds: ['bin'], license: null };

test('elects only approved licences and prefers the plainest permissive choice', () => {
  const tiers = [{ name: 'permissive', ids: ['MIT', 'Apache-2.0', 'BSD-3-Clause'] }, { name: 'extended', ids: ['MPL-2.0', 'Unicode-3.0', 'Zlib'] }];
  assert.deepEqual(elect('Apache-2.0 OR MIT', { tiers }), { applied: ['MIT'], tier: 'permissive' });
  assert.deepEqual(elect('MIT/Apache-2.0', { tiers }).applied, ['MIT']);
  assert.deepEqual(elect('Apache-2.0 / MIT', { tiers }).applied, ['MIT']);
  assert.deepEqual(elect('BSD-3-Clause AND MIT', { tiers }), { applied: ['BSD-3-Clause', 'MIT'], tier: 'permissive' });
  assert.deepEqual(elect('(MIT OR Apache-2.0) AND Unicode-3.0', { tiers }), { applied: ['MIT', 'Unicode-3.0'], tier: 'extended' });
  assert.deepEqual(elect('MPL-2.0 OR GPL-3.0-only', { tiers }), { applied: ['MPL-2.0'], tier: 'extended' });
  assert.deepEqual(elect('Unlicense OR MIT OR Zlib', { tiers }).tier, 'permissive');
  // AND needs every side approved.
  assert.throws(() => elect('MIT AND GPL-3.0-only', { tiers }), /not approved: GPL-3.0-only/);
  assert.throws(() => elect('GPL-2.0-only OR LGPL-2.1-only', { tiers }), /not approved/);
  assert.throws(() => elect('Unlicense', { tiers }), /not approved/);
});

test('rejects unsupported, deprecated and malformed licence expressions', () => {
  const tiers = [{ name: 'permissive', ids: ['MIT', 'Apache-2.0'] }];
  for (const bad of ['', '   ', 'MIT+', 'GPL-2.0+', 'MIT AND', 'OR MIT', '(MIT', 'MIT)', 'MIT; rm', 'LicenseRef-custom',
    'MIT WITH', 'MIT WITH OR Apache-2.0', 'MIT MIT', 'x'.repeat(600), '('.repeat(30) + 'MIT' + ')'.repeat(30)]) {
    assert.throws(() => elect(bad, { tiers }), Error, JSON.stringify(bad.slice(0, 20)));
  }
  assert.throws(() => elect(null, { tiers }), /missing licence/);
  // An exception is unusable until the policy ties it to a licence; an unreviewed one never satisfies a clause.
  assert.throws(() => elect('Apache-2.0 WITH LLVM-exception', { tiers }), /LLVM-exception/);
  assert.deepEqual(elect('Apache-2.0 WITH LLVM-exception', { tiers, exceptions: { 'LLVM-exception': ['Apache-2.0'] } }).applied, ['Apache-2.0']);
  assert.throws(() => elect('MIT WITH LLVM-exception', { tiers, exceptions: { 'LLVM-exception': ['Apache-2.0'] } }), /not approved/);
  assert.equal(clauses(parseExpression('(MIT OR Apache-2.0) AND (ISC OR Zlib)')).length, 4);
});

test('policy rejects typos, unmodified:false and unpinned evidence', () => {
  parsePolicy(basePolicy());
  assert.throws(() => parsePolicy({ ...basePolicy(), extra: 1 }), /unknown key extra/);
  assert.throws(() => parsePolicy({ ...basePolicy(), permissive: ['MIT+'] }), /invalid licence id/);
  assert.throws(() => parsePolicy({ ...basePolicy(), extended: ['MIT'] }), /more than one tier/);
  const entry = { name: 'a', version: '1.0.0', applied: ['MPL-2.0'], basis: 'ADR', unmodified: true };
  parsePolicy(basePolicy({ crates: [entry] }));
  assert.throws(() => parsePolicy(basePolicy({ crates: [{ ...entry, unmodified: false }] })), /unmodified/);
  assert.throws(() => parsePolicy(basePolicy({ crates: [{ ...entry, basis: ' ' }] })), /basis/);
  assert.throws(() => parsePolicy(basePolicy({ crates: [entry, entry] })), /duplicate/);
  assert.throws(() => parsePolicy(basePolicy({ crates: [{ ...entry, texts: { LICENSE: 'abc' } }] })), /invalid evidence/);
  const component = {
    id: 'lib', name: 'libx', kind: 'library', formats: ['appimage'], licences: 'LGPL-2.1-or-later', approval: 'ADR 0002',
    unmodified: true, files: ['usr/lib/libx.so'], copyright: [{ path: 'usr/share/doc/libx/copyright', sha256: hash('x') }],
  };
  parsePolicy(basePolicy({ components: [component] }));
  assert.throws(() => parsePolicy(basePolicy({ components: [{ ...component, copyright: [{ path: '../x', sha256: hash('x') }] }] })), /normalized relative/);
  assert.throws(() => parsePolicy(basePolicy({ components: [{ ...component, copyright: [{ path: 'a', sha256: 'zz' }] }] })), /SHA-256/);
  assert.throws(() => parsePolicy(basePolicy({ components: [{ ...component, formats: ['rpm'] }] })), /unknown format/);
  assert.throws(() => parsePolicy(basePolicy({ components: [{ ...component, kind: 'launcher' }] })), /launcher/);
});

test('the shipped policy loads and approves exactly the ADR allowlist', async () => {
  const policy = await loadPolicy(defaultPolicy);
  assert.deepEqual([...policy.permissive].sort(), ['0BSD', 'Apache-2.0', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC', 'MIT']);
  assert.deepEqual([...policy.extended].sort(), ['MPL-2.0', 'Unicode-3.0', 'Zlib']);
  assert.deepEqual(policy.copyleft, ['MPL-2.0']);
  for (const item of policy.crates) {
    assert.ok(item.basis.startsWith('ADR 000'), item.name);
    assert.equal(item.unmodified, true);
  }
});

test('runtime means normal edges from the shell; macros, build scripts and dev crates are not', async t => {
  const { metadata } = await synthetic(t, [
    shellSpec,
    { name: 'linked' }, { name: 'deep' }, { name: 'shared' },
    { name: 'derive', kinds: ['proc-macro'] }, { name: 'derive-helper' },
    { name: 'build-helper' }, { name: 'build-deep' },
    { name: 'tests-only' },
  ], [
    ['shell', 'linked', null], ['linked', 'deep', null], ['linked', 'derive', null],
    ['derive', 'derive-helper', null], ['shell', 'build-helper', 'build'], ['build-helper', 'build-deep', null],
    ['build-helper', 'shared', null], ['linked', 'shared', null], ['shell', 'tests-only', 'dev'],
  ]);
  const graph = classify(metadata, shellPackage(metadata));
  const names = map => [...map.values()].map(pkg => pkg.name).sort();
  assert.deepEqual(names(graph.firstParty), ['shell']);
  assert.deepEqual(names(graph.runtime), ['deep', 'linked', 'shared']);
  assert.deepEqual(names(graph.buildOnly), ['build-deep', 'build-helper', 'derive', 'derive-helper']);
});

test('picks the shipped package and refuses ambiguity or a missing graph', async t => {
  const { metadata } = await synthetic(t, [shellSpec, { name: 'other', member: true, kinds: ['bin'], license: null }], []);
  assert.throws(() => shellPackage(metadata), /exactly one workspace binary/);
  assert.equal(shellPackage(metadata, 'other').name, 'other');
  assert.throws(() => shellPackage(metadata, 'nope'), /no package nope/);
  assert.throws(() => shellPackage({ version: 2 }), /unsupported cargo metadata/);
  assert.throws(() => shellPackage({ ...metadata, resolve: { nodes: [{ id: 'x', deps: [{ dep_kinds: null }] }] } }), /dependency kinds/);
});

test('Cargo.lock entries are parsed and duplicates are refused', () => {
  const lock = parseLock('version = 4\n\n[[package]]\nname = "a"\nversion = "1.0.0"\nsource = "' + REGISTRY + '"\nchecksum = "' +
    'a'.repeat(64) + '"\ndependencies = [\n "b",\n]\n\n[[package]]\nname = "b"\nversion = "2.0.0"\n');
  assert.equal(lock.get(['a', '1.0.0', REGISTRY].join('\0')).checksum, 'a'.repeat(64));
  assert.ok(lock.has(['b', '2.0.0', ''].join('\0')));
  assert.throws(() => parseLock('[[package]]\nname = "a"\nversion = "1"\n[[package]]\nname = "a"\nversion = "1"\n'), /duplicate/);
  assert.throws(() => parseLock('[[package]]\nname = "a"\n'), /without name or version/);
});

async function inventoryOf(t, specs, edges, { policy = basePolicy(), lock, native } = {}) {
  const made = await synthetic(t, specs, edges);
  const file = native ?? await made.put('shell.bin', elf('shell'));
  return buildInventory({
    policy: parsePolicy(policy), policyDir: made.at('policy'), metadata: [made.metadata], targets: ['x86_64-unknown-linux-gnu'],
    lock: lock ?? made.lock, native: file,
  }).then(result => ({ ...result, made }));
}

test('approves permissive crates and lists build-only crates apart from runtime ones', async t => {
  const { inventory, notices } = await inventoryOf(t, [
    shellSpec, { name: 'a', license: 'Apache-2.0 OR MIT' }, { name: 'b', license: 'BSD-3-Clause AND MIT' },
    { name: 'macro', kinds: ['proc-macro'], license: 'GPL-3.0-only' },
  ], [['shell', 'a', null], ['shell', 'b', null], ['a', 'macro', null]]);
  assert.deepEqual(inventory.runtime, ['cargo:a@1.0.0', 'cargo:b@1.0.0', 'cargo:shell@1.0.0']);
  assert.deepEqual(inventory.crates.buildOnly.map(item => [item.name, item.licence]), [['macro', 'GPL-3.0-only']]);
  assert.ok(!inventory.runtime.includes('cargo:macro@1.0.0'));
  assert.equal(inventory.crates.runtime[0].approval, 'permissive allowlist (ADR 0001 section 7)');
  assert.deepEqual(inventory.crates.runtime[1].applied, ['BSD-3-Clause', 'MIT']);
  assert.match(notices, /a 1\.0\.0\n {2}Licence: Apache-2\.0 OR MIT\n {2}Used under: MIT/);
  assert.equal(Object.values(inventory.binaries).join(), 'cargo:shell@1.0.0');
  assert.equal(inventory.inputs.cargoLock.length, 64);
  checkContract(inventory);
});

test('fails closed on unsupported, unknown and missing licences at runtime', async t => {
  for (const [license, expected] of [
    ['GPL-3.0-only', /GPL-3\.0-only/], ['Unlicense', /Unlicense/], ['MIT+', /"\+"/], ['LicenseRef-custom', /reference/],
    ['MIT OR', /ends early/], [null, /no SPDX licence expression/], ['MIT AND GPL-2.0-only', /GPL-2\.0-only/],
  ]) {
    await assert.rejects(inventoryOf(t, [shellSpec, { name: 'bad', license }], [['shell', 'bad', null]]), expected, String(license));
  }
});

test('extended licences need a reviewed entry pinned to the exact texts', async t => {
  const specs = [shellSpec, { name: 'mpl', license: 'MPL-2.0', files: { LICENSE: 'Mozilla Public License text' } }];
  const edges = [['shell', 'mpl', null]];
  const entry = {
    name: 'mpl', version: '1.0.0', applied: ['MPL-2.0'], basis: 'ADR 0002 section 8', unmodified: true,
    texts: { LICENSE: hash('Mozilla Public License text') },
  };
  await assert.rejects(inventoryOf(t, specs, edges), /MPL-2\.0 needs a reviewed policy entry/);
  const approved = await inventoryOf(t, specs, edges, { policy: basePolicy({ crates: [entry] }) });
  assert.equal(approved.inventory.crates.runtime[0].approval, 'ADR 0002 section 8');
  assert.equal(approved.inventory.crates.runtime[0].reviewed, true);
  assert.match(approved.notices, /Source Code Form \(unmodified, MPL-2\.0\): https:\/\/static\.crates\.io\/crates\/mpl\/mpl-1\.0\.0\.crate/);
  // The text changed under the same version: the review no longer applies.
  await assert.rejects(inventoryOf(t, [shellSpec, { ...specs[1], files: { LICENSE: 'edited' } }], edges,
    { policy: basePolicy({ crates: [entry] }) }), /differ from the reviewed evidence/);
  // A review for a different licence than the expression resolves to.
  await assert.rejects(inventoryOf(t, specs, edges, { policy: basePolicy({ crates: [{ ...entry, applied: ['Zlib'] }] }) }),
    /review approves Zlib but the licence resolves to MPL-2\.0/);
  // A review that omits its text pins nothing.
  await assert.rejects(inventoryOf(t, specs, edges, { policy: basePolicy({ crates: [{ ...entry, texts: undefined }] }) }),
    /lacks pinned licence texts/);
  // An extended licence not listed in the policy is simply unapproved.
  await assert.rejects(inventoryOf(t, specs, edges, { policy: basePolicy({ extended: ['Zlib'], crates: [entry] }) }), /MPL-2\.0/);
});

test('a crate that ships no licence text needs a reviewed notice file', async t => {
  const commit = 'a'.repeat(40);
  const specs = [shellSpec, { name: 'bare', license: 'MIT', repository: 'https://github.com/someone/bare',
    files: { '.cargo_vcs_info.json': JSON.stringify({ git: { sha1: commit }, path_in_vcs: 'bare' }) } }];
  const edges = [['shell', 'bare', null]];
  await assert.rejects(inventoryOf(t, specs, edges), /ships no licence text/);
  const { at, put } = await workspace(t);
  void at;
  const notice = await put('n/bare.txt', 'Copyright (c) Someone\n');
  const review = { name: 'bare', version: '1.0.0', applied: ['MIT'], basis: 'ADR 0001 section 7', unmodified: true,
    notice: { path: 'n/bare.txt', sha256: hash('Copyright (c) Someone\n'),
      upstream: { repository: 'https://github.com/someone/bare', repositoryDeclared: true, commit, crateDir: 'bare', file: 'LICENSE' } } };
  const policyDir = path.dirname(path.dirname(notice));
  const made = await synthetic(t, specs, edges);
  const options = { policy: parsePolicy(basePolicy({ crates: [review] })), policyDir, metadata: [made.metadata], lock: made.lock,
    native: await made.put('s.bin', elf('s')) };
  const good = await buildInventory(options);
  assert.match(good.notices, /Copyright \(c\) Someone/);
  assert.deepEqual(good.inventory.crates.runtime[0].notice, [{ file: 'n/bare.txt', sha256: hash('Copyright (c) Someone\n') }]);
  await writeFile(notice, 'edited\n');
  await assert.rejects(buildInventory(options), /reviewed notice file changed/);
});

test('refuses crates from outside the lock, the approved registries or the workspace', async t => {
  const edges = [['shell', 'x', null]];
  await assert.rejects(inventoryOf(t, [shellSpec, { name: 'x', source: 'git+https://example.invalid/x#abc' }], edges,
    { lock: '' }), /source not approved: git\+/);
  await assert.rejects(inventoryOf(t, [shellSpec, { name: 'x' }], edges, { lock: '' }), /not in Cargo\.lock/);
  await assert.rejects(inventoryOf(t, [shellSpec, { name: 'x' }], edges,
    { lock: '[[package]]\nname = "x"\nversion = "1.0.0"\nsource = "' + REGISTRY + '"\n' }), /no checksum/);
  const made = await synthetic(t, [shellSpec, { name: 'x' }], edges);
  made.metadata.packages[1].source = null;
  await assert.rejects(buildInventory({ policy: parsePolicy(basePolicy()), metadata: [made.metadata], lock: made.lock,
    native: await made.put('s.bin', elf('s')) }), /path dependency outside the workspace/);
});

test('reports every problem at once and needs the native binary', async t => {
  await assert.rejects(inventoryOf(t, [shellSpec, { name: 'a', license: 'GPL-3.0-only' }, { name: 'b', license: 'Unlicense' }],
    [['shell', 'a', null], ['shell', 'b', null]]), /2 problems[\s\S]*GPL-3\.0-only[\s\S]*Unlicense/);
  const made = await synthetic(t, [shellSpec], []);
  await assert.rejects(buildInventory({ policy: parsePolicy(basePolicy()), metadata: [made.metadata], lock: made.lock }), /--native/);
  await assert.rejects(buildInventory({ policy: parsePolicy(basePolicy()), metadata: [made.metadata], lock: made.lock,
    native: await made.put('plain.txt', 'not a binary') }), /signature/);
});

test('a crate runtime on one target is runtime; one build-only everywhere is not', async t => {
  const a = await synthetic(t, [shellSpec, { name: 'win' }, { name: 'both' }], [['shell', 'both', 'build'], ['shell', 'win', null]]);
  const b = await synthetic(t, [shellSpec, { name: 'win' }, { name: 'both' }], [['shell', 'both', null]]);
  for (const one of [a, b]) one.metadata.workspace_root = a.metadata.workspace_root;
  for (const [index, name] of ['win', 'both'].entries()) {
    b.metadata.packages[index + 1].manifest_path = a.metadata.packages[index + 1].manifest_path;
    void name;
  }
  const result = await buildInventory({
    policy: parsePolicy(basePolicy()), metadata: [a.metadata, b.metadata], targets: ['t-a', 't-b'], lock: a.lock,
    native: await a.put('s.bin', elf('s')),
  });
  assert.deepEqual(result.inventory.crates.runtime.map(item => item.name), ['both', 'win']);
  assert.deepEqual(result.inventory.crates.buildOnly, []);
  assert.deepEqual(result.inventory.targets.map(item => item.target), ['t-a', 't-b']);
});

test('notices are deterministic and group identical texts', async t => {
  const specs = [shellSpec, { name: 'b', files: { LICENSE: 'same text' } }, { name: 'a', files: { 'LICENSE-MIT': 'same text\r\n', NOTICE: 'notice' } }];
  const edges = [['shell', 'b', null], ['shell', 'a', null]];
  const first = await inventoryOf(t, specs, edges);
  const second = await inventoryOf(t, [...specs].reverse(), [...edges].reverse());
  assert.equal(first.notices, second.notices);
  assert.equal(first.notices.match(/same text/g).length, 1);
  assert.match(first.notices, /Used by: a 1\.0\.0; b 1\.0\.0/);
  assert.equal(renderNotices({ name: 's', version: '1' }, [], []).includes('links the 0 third-party'), true);
});

test('binaries map provenance for every file in the bundle trees and need a reviewed component', async t => {
  const { at, put } = await workspace(t);
  const native = await put('app/shell', elf('native'));
  const lib = elf('webkit');
  const libHash = hash(lib);
  const copyright = 'Debian copyright for libwebkit\n';
  await put('payload/usr/bin/shell', elf('native'));
  await put('payload/usr/lib/libwebkit2gtk-4.1.so.0', lib);
  await put('payload/usr/share/doc/libwebkit2gtk/copyright', copyright);
  await put('payload/usr/share/doc/other/copyright', 'orphan\n');
  await put('payload/AppRun', '#!/bin/sh\nexec usr/bin/shell\n');
  await put('installed/usr/bin/shell', elf('native'));
  await put('installed/usr/lib/libwebkit2gtk-4.1.so.0', lib);
  await put('installed/usr/share/doc/libwebkit2gtk/copyright', copyright);
  await put('installed/usr/share/doc/other/copyright', 'orphan\n');
  await put('installed/AppRun', '#!/bin/sh\nexec usr/bin/shell\n');
  const bundle = await put('shell.AppImage', elf('runtime'));
  const component = {
    id: 'webkit', name: 'libwebkit2gtk-4.1-0', version: '2.50.6', kind: 'library', formats: ['appimage'],
    licences: 'LGPL-2.1-or-later AND BSD-2-Clause', approval: 'ADR 0002 section 8', unmodified: true,
    source: 'https://example.invalid/webkit-source', files: ['usr/lib/libwebkit2gtk-4.1.so*'],
    copyright: [{ path: 'usr/share/doc/libwebkit2gtk/copyright', sha256: hash(copyright) }],
  };
  const other = { id: 'other', name: 'other-lib', kind: 'installer', formats: ['appimage'], licences: 'MIT', approval: 'ADR 0001 section 7',
    unmodified: true, files: ['usr/share/doc/other/*'], copyright: [{ path: 'usr/share/doc/other/copyright', sha256: hash('orphan\n') }] };
  const launcher = { id: 'runtime', name: 'appimage-runtime', kind: 'launcher', formats: ['appimage'], licences: 'MIT',
    approval: 'ADR 0002 section 8', unmodified: true, copyright: [{ root: 'policy', path: 'runtime.txt', sha256: hash('runtime licence\n') }] };
  await put('policy/runtime.txt', 'runtime licence\n');
  const made = await synthetic(t, [shellSpec], []);
  const run = (policy, extra = {}) => buildInventory({
    policy: parsePolicy(basePolicy(policy)), policyDir: at('policy'), metadata: [made.metadata], lock: made.lock, native,
    format: 'appimage', bundle, payload: at('payload'), installed: at('installed'), ...extra,
  });

  const ok = await run({ components: [component, other, launcher] });
  assert.equal(ok.inventory.binaries[libHash], 'library:libwebkit2gtk-4.1-0@2.50.6');
  assert.equal(ok.inventory.binaries[hash(elf('native'))], 'cargo:shell@1.0.0');
  assert.equal(ok.inventory.binaries[hash(elf('runtime'))], 'launcher:appimage-runtime');
  assert.deepEqual(Object.keys(ok.inventory.binaries).length, 3);
  assert.ok(ok.inventory.runtime.includes('library:libwebkit2gtk-4.1-0@2.50.6'));
  assert.deepEqual(ok.inventory.components.map(item => item.id), ['other', 'runtime', 'webkit']);
  assert.deepEqual(ok.inventory.components[2].applied, ['BSD-2-Clause', 'LGPL-2.1-or-later']);
  assert.equal(ok.inventory.components[2].source, 'https://example.invalid/webkit-source');
  assert.deepEqual(ok.inventory.differences, []);
  checkContract(ok.inventory);

  await assert.rejects(run({ components: [other, launcher] }), /unreviewed binary payload\/usr\/lib\/libwebkit2gtk-4\.1\.so\.0/);
  await assert.rejects(run({ components: [component, other] }), /needs exactly one reviewed launcher component, found 0/);
  await assert.rejects(run({ components: [component, launcher] }), /usr\/share\/doc\/other\/copyright: copyright file belongs to no reviewed component/);
  await assert.rejects(run({ components: [component, other, launcher, { ...component, id: 'dup' }] }), /claimed by more than one component: (?:webkit, dup|dup, webkit)/);
  await assert.rejects(run({ components: [{ ...component, copyright: [{ ...component.copyright[0], sha256: hash('other') }] }, other, launcher] }),
    /copyright evidence usr\/share\/doc\/libwebkit2gtk\/copyright changed/);
  await assert.rejects(run({ components: [{ ...component, copyright: [{ path: 'usr/share/doc/missing/copyright', sha256: hash('x') }] }, other, launcher] }),
    /missing copyright evidence payload:usr\/share\/doc\/missing\/copyright/);
  await assert.rejects(run({ components: [{ ...component, source: undefined }, other, launcher] }), /needs a source provision/);
  await assert.rejects(run({ components: [{ ...component, licences: 'GPL-3.0-only' }, other, launcher] }), /GPL-3\.0-only/);
  await assert.rejects(run({ components: [{ ...component, files: ['usr/lib/nothing*'] }, other, launcher] }), /component webkit matches no file/);
  const optional = await run({ components: [{ ...component, files: ['usr/lib/libwebkit2gtk-4.1.so*', 'usr/lib/nothing*'] },
    other, launcher, { ...other, id: 'spare', files: ['spare/*'], optional: true, copyright: other.copyright }] });
  assert.equal(optional.inventory.components.length, 3);
  // The system-library tier exists only for the AppImage.
  await assert.rejects(run({ components: [{ ...component, formats: ['appimage', 'deb'] }, other, launcher] }), /LGPL-2\.1-or-later/);
  await assert.rejects(run({ components: [component, other, launcher] }, { installed: undefined }), /--payload and --installed/);
  // The same hash cannot be two different components.
  await put('payload/usr/lib/libother.so', lib);
  await assert.rejects(run({ components: [component, { ...other, files: [...other.files, 'usr/lib/libother.so'] }, launcher] }),
    /claimed as both (?:installer:other-lib and library:libwebkit2gtk-4\.1-0@2\.50\.6|library:libwebkit2gtk-4\.1-0@2\.50\.6 and installer:other-lib)/);
});

test('nested archives, unreadable archives and unsafe names cannot hide binaries', async t => {
  const { at, put } = await workspace(t);
  const native = await put('shell', elf('native'));
  const made = await synthetic(t, [shellSpec], []);
  const run = () => buildInventory({
    policy: parsePolicy(basePolicy()), policyDir: at('policy'), metadata: [made.metadata], lock: made.lock, native,
    format: 'nsis', payload: at('payload'), installed: at('installed'),
  });
  await put('installed/app.txt', 'x');
  await put('payload/app.txt', 'x');
  await put('payload/docs/changelog.gz', gzipSync('plain changelog'));
  await put('installed/docs/changelog.gz', gzipSync('plain changelog'));
  assert.ok(await run());
  await put('payload/docs/hidden.gz', gzipSync(elf('inside')));
  await assert.rejects(run(), /compressed binary or archive/);
  await rm(at('payload/docs/hidden.gz'));
  await put('payload/docs/broken.gz', Buffer.concat([Buffer.from('1f8b', 'hex'), Buffer.from('garbage')]));
  await assert.rejects(run(), /unreadable gzip/);
  await rm(at('payload/docs/broken.gz'));
  await put('payload/data.zip', Buffer.concat([Buffer.from('504b0304', 'hex'), Buffer.alloc(32)]));
  await assert.rejects(run(), /nested zip archive/);
  await rm(at('payload/data.zip'));
  await put('payload/data.xz', 'not really xz');
  await assert.rejects(run(), /unreadable or unsupported archive/);
  await rm(at('payload/data.xz'));
  await put('payload/back\\slash', 'x');
  await assert.rejects(run(), /unsafe filename/);
});

test('installed tree differences need a reviewed reason and exact hashes', async t => {
  const { at, put } = await workspace(t);
  const native = await put('shell.exe', Buffer.from('MZ-native'));
  await put('payload/shell.exe', Buffer.from('MZ-native'));
  await put('installed/shell.exe', Buffer.from('MZ-native'));
  await put('installed/uninstall.exe', Buffer.from('MZ-uninstaller'));
  await put('payload/readme.txt', 'x');
  await put('installed/readme.txt', 'x');
  const bundle = await put('setup.exe', Buffer.from('MZ-installer'));
  const made = await synthetic(t, [shellSpec], []);
  const stub = { id: 'nsis', name: 'nsis-stub', kind: 'launcher', formats: ['nsis'], licences: 'Zlib', approval: 'ADR 0002 section 8',
    unmodified: true, copyright: [{ root: 'policy', path: 'nsis.txt', sha256: hash('zlib\n') }] };
  const uninstaller = { id: 'uninstall', name: 'nsis-uninstaller', kind: 'installer', formats: ['nsis'], licences: 'Zlib',
    approval: 'ADR 0002 section 8', unmodified: true, files: ['uninstall.exe'], copyright: stub.copyright };
  await put('policy/nsis.txt', 'zlib\n');
  const reason = { path: 'uninstall.exe', formats: ['nsis'], reason: 'written by the installer at install time' };
  const run = (policy = {}) => buildInventory({
    policy: parsePolicy(basePolicy({ components: [stub, uninstaller], installDifferences: [reason], ...policy })),
    policyDir: at('policy'), metadata: [made.metadata], lock: made.lock, native, bundle, format: 'nsis',
    payload: at('payload'), installed: at('installed'),
  });
  const { inventory } = await run();
  assert.deepEqual(inventory.differences, [{ path: 'uninstall.exe', extracted: null, installed: hash('MZ-uninstaller'),
    reason: 'written by the installer at install time' }]);
  assert.equal(inventory.binaries[hash('MZ-uninstaller')], 'installer:nsis-uninstaller');
  assert.equal(inventory.binaries[hash('MZ-installer')], 'launcher:nsis-stub');
  await assert.rejects(run({ installDifferences: [] }), /unexplained installed tree difference: uninstall\.exe/);
  await assert.rejects(run({ installDifferences: [{ ...reason, formats: ['deb'] }] }), /unexplained/);
  await writeFile(at('installed/readme.txt'), 'changed');
  await assert.rejects(run(), /unexplained installed tree difference: readme\.txt/);
});

test('app bundles compare the installed tree with the one .app in the payload', async t => {
  const { at, put } = await workspace(t);
  const native = await put('shell', Buffer.concat([Buffer.from('cffaedfe', 'hex'), Buffer.from('native')]));
  await put('payload/Practice.app/Contents/Info.plist', '<plist/>');
  await put('payload/Practice.app/Contents/MacOS/shell', Buffer.concat([Buffer.from('cffaedfe', 'hex'), Buffer.from('native')]));
  await put('payload/background.png', 'finder');
  await put('installed/Contents/Info.plist', '<plist/>');
  await put('installed/Contents/MacOS/shell', Buffer.concat([Buffer.from('cffaedfe', 'hex'), Buffer.from('native')]));
  await symlink('/Applications', at('payload/Applications'));
  const made = await synthetic(t, [shellSpec], []);
  const run = () => buildInventory({
    policy: parsePolicy(basePolicy()), policyDir: at('policy'), metadata: [made.metadata], lock: made.lock, native,
    format: 'dmg', payload: at('payload'), installed: at('installed'),
  });
  assert.deepEqual((await run()).inventory.differences, []);
  await put('payload/Other.app/Contents/Info.plist', '<plist/>');
  await assert.rejects(run(), /one \.app with Info\.plist/);
});

test('deb dependencies are OS provenance and every one must be reviewed', async t => {
  assert.deepEqual([...debDependencies('Package: x\nDepends: libwebkit2gtk-4.1-0 (>= 2.40),\n libgtk-3-0 | libgtk-4-1:any\nRecommends: foo [amd64]\nDescription: Python and more')].sort(),
    ['foo', 'libgtk-3-0', 'libgtk-4-1', 'libwebkit2gtk-4.1-0']);
  const { at, put } = await workspace(t);
  const native = await put('shell', elf('native'));
  await put('payload/usr/bin/shell', elf('native'));
  await put('installed/usr/bin/shell', elf('native'));
  await put('control/control', 'Package: shell\nDepends: libwebkit2gtk-4.1-0, libgtk-3-0\n');
  const made = await synthetic(t, [shellSpec], []);
  const provided = [
    { name: 'WebKitGTK', formats: ['deb'], package: 'libwebkit2gtk-4.1-0', provider: 'distribution package', basis: 'ADR 0002 section 8' },
    { name: 'GTK 3', formats: ['deb'], package: 'libgtk-3-0', provider: 'distribution package', basis: 'ADR 0002 section 8' },
  ];
  const run = osProvided => buildInventory({
    policy: parsePolicy(basePolicy({ osProvided })), policyDir: at('policy'), metadata: [made.metadata], lock: made.lock, native,
    format: 'deb', payload: at('payload'), installed: at('installed'), control: at('control'),
  });
  const { inventory } = await run(provided);
  assert.deepEqual(inventory.osProvided.map(item => item.package), ['libwebkit2gtk-4.1-0', 'libgtk-3-0']);
  assert.ok(!inventory.runtime.some(name => name.includes('webkit')));
  await assert.rejects(run(provided.slice(0, 1)), /unreviewed deb dependency libgtk-3-0/);
  await assert.rejects(run([...provided, { ...provided[0], name: 'extra', package: 'libextra0' }]), /os-provided extra is not a dependency/);
});

test('the inventory satisfies the scanner contract and python-named dependencies cannot hide', async t => {
  const { inventory } = await inventoryOf(t, [shellSpec, { name: 'a' }], [['shell', 'a', null]]);
  // The same checks scripts/native-scan.mjs reconcile() makes on runtime names and binary hashes.
  assert.ok(Array.isArray(inventory.runtime) && inventory.runtime.length > 0);
  assert.equal(typeof inventory.binaries, 'object');
  assert.ok(Object.keys(inventory.binaries).every(key => /^[0-9a-f]{64}$/.test(key)));
  assert.ok(Array.isArray(inventory.differences));
  checkContract(inventory);
  for (const broken of [{ ...inventory, runtime: [] }, { ...inventory, binaries: {} }, { ...inventory, binaries: { abc: 'x' } },
    { ...inventory, differences: undefined }, { ...inventory, differences: [{ path: 'a', extracted: null, installed: 'h', reason: '' }] }]) {
    assert.throws(() => checkContract(broken), /native inventory failed/);
  }
  assert.equal(globToRegExp('usr/lib/**/libx.so.*').test('usr/lib/a/b/libx.so.1'), true);
  assert.equal(globToRegExp('usr/lib/*.so').test('usr/lib/a/b.so'), false);
  assert.equal(globToRegExp('a?c').test('a/c'), false);
});

test('the command line explains its usage and fails with a message', async t => {
  const run = (...args) => spawnSync(process.execPath, [cli, ...args], { encoding: 'utf8' });
  const usage = run();
  assert.equal(usage.status, 1);
  assert.match(usage.stderr, /native-inventory: node scripts\/native-inventory\.mjs/);
  const { at } = await workspace(t);
  // A target is required so the inventory is exact for the platform, not a superset.
  assert.equal(run('--manifest', at('Cargo.toml'), '--native', process.execPath).status, 1);
  const failed = run('--manifest', at('Cargo.toml'), '--target', 'x86_64-unknown-linux-gnu', '--native', process.execPath,
    '--output', at('inventory.json'));
  assert.equal(failed.status, 1);
  assert.match(failed.stderr, /^native-inventory: /);
  await assert.rejects(readFile(at('inventory.json')), { code: 'ENOENT' });
});

test('the shipped policy only names crates whose licence evidence is a hash', async () => {
  const policy = JSON.parse(await readFile(defaultPolicy, 'utf8'));
  for (const item of policy.crates) {
    assert.ok(item.texts || item.notice, item.name + ' needs pinned texts or a reviewed notice');
    if (item.notice) assert.match(item.notice.sha256, /^[0-9a-f]{64}$/);
  }
});

test('every shipped notice file matches its pinned hash and names where it came from', async () => {
  const policy = await loadPolicy(defaultPolicy);
  const withNotice = policy.crates.filter(item => item.notice);
  assert.deepEqual(withNotice.map(item => item.name).sort(),
    ['alloc-stdlib', 'dlopen2', 'libappindicator-sys', 'selectors', 'webview2-com', 'webview2-com-sys']);
  for (const item of withNotice) {
    const bytes = await readFile(path.join(path.dirname(defaultPolicy), item.notice.path));
    assert.equal(hash(bytes), item.notice.sha256, item.name);
    assert.ok(Boolean(item.notice.upstream) !== Boolean(item.notice.sibling), item.name);
    if (item.notice.upstream) {
      assert.match(item.notice.upstream.commit, /^[0-9a-f]{40}$/);
      assert.ok(!bytes.includes(13), item.name + ' notice must be the upstream bytes, not re-encoded');
    }
  }
});
