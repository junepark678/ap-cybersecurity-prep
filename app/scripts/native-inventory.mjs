#!/usr/bin/env node
// Independent native dependency and licence inventory (ADR 0002 sections 8 and 13).
//
// Builds, from locked Cargo metadata and the extracted bundle itself, the
// inventory that scripts/native-scan.mjs consumes: resolved runtime names, a
// SHA-256 -> component map for every native binary, and the explained installed
// tree differences. It also records approval, notice and source provision per
// redistributed component, keeps build-only crates and OS-provided components
// apart, and writes the Rust notices to append to THIRD-PARTY-LICENSES.txt.
// Any unreviewed or unsupported licence, or anything it cannot classify, fails.

import { lstat, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';
import { binaryType, inspectBundle, installDifferences } from './native-inventory-bundle.mjs';
import { cargoMetadata, classify, parseLock, shellPackage } from './native-inventory-cargo.mjs';
import { checkSiblings, evaluateCrate, renderNotices } from './native-inventory-crates.mjs';
import { FORMATS, loadPolicy, sha256 } from './native-inventory-policy.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
export const defaultPolicy = path.join(here, 'native-inventory.policy.json');

const compare = (a, b) => a.name.localeCompare(b.name) || a.version.localeCompare(b.version, 'en', { numeric: true });

function fail(problems, blocked = []) {
  const unique = [...new Set(problems)];
  const shown = unique.slice(0, 40).map(line => '  - ' + line).join('\n');
  const targets = blocked.length ? '\nblocked targets: ' + blocked.map(item => item.target + ' (' + item.crates + ' crate' +
    (item.crates === 1 ? '' : 's') + ')').join(', ') : '';
  throw new Error('native inventory failed (' + unique.length + ' problem' + (unique.length === 1 ? '' : 's') + '):\n' + shown +
    (unique.length > 40 ? '\n  ... and ' + (unique.length - 40) + ' more' : '') + targets);
}

// The shape scripts/native-scan.mjs reconcile() and compareTrees() rely on.
export function checkContract(inventory) {
  const problems = [];
  const names = value => Array.isArray(value) && value.length > 0 &&
    value.every(item => typeof item === 'string' && item.trim());
  if (!names(inventory.runtime)) problems.push('runtime must be a non-empty array of names');
  const binaries = inventory.binaries;
  if (!binaries || typeof binaries !== 'object' || Array.isArray(binaries) || !Object.keys(binaries).length) {
    problems.push('binaries must map SHA-256 to a component name');
  } else {
    for (const [hash, name] of Object.entries(binaries)) {
      if (!/^[0-9a-f]{64}$/.test(hash) || typeof name !== 'string' || !name.trim()) problems.push('invalid binaries entry ' + hash);
    }
  }
  if (!Array.isArray(inventory.differences)) problems.push('differences must be an array');
  else {
    for (const entry of inventory.differences) {
      const hash = value => value === null || typeof value === 'string';
      if (typeof entry.path !== 'string' || !hash(entry.extracted) || !hash(entry.installed) ||
          typeof entry.reason !== 'string' || !entry.reason.trim()) problems.push('invalid difference ' + entry.path);
    }
  }
  if (problems.length) fail(problems);
}

async function fileRecord(file, keepBytes = false) {
  const bytes = await readFile(file);
  const hash = sha256(bytes);
  return { name: path.basename(file), hash, sha256: hash, type: binaryType(bytes), bytes: keepBytes ? bytes : undefined };
}

// The crate half shared by the notices command (before bundling) and the full inventory (after): locked metadata for
// every target, runtime and build-only classification, and a licence review of each runtime crate.
// options: { policy (parsed), policyDir, manifest | metadata[], targets[], package, lock (text), features, noDefaultFeatures }
// Review problems are pushed to `problems`; `blocked` lists each target with a crate that did not pass.
export async function resolveCrates(options, problems) {
  const { policy } = options;
  const policyDir = options.policyDir ?? here;
  const targets = options.targets?.length ? options.targets : [undefined];
  const metadata = options.metadata ?? targets.map(target => cargoMetadata({
    manifest: options.manifest, target, features: options.features, noDefaultFeatures: options.noDefaultFeatures,
  }));
  const shell = shellPackage(metadata[0], options.package);
  const graph = { runtime: new Map(), buildOnly: new Map(), firstParty: new Map() };
  const perTarget = [];
  const runtimeIds = [];
  for (const [index, one] of metadata.entries()) {
    const found = classify(one, shellPackage(one, shell.name));
    if (found.firstParty.size === 0) throw new Error('no first-party package in the resolved graph');
    perTarget.push({ target: targets[index] ?? 'unfiltered', runtime: found.runtime.size, buildOnly: found.buildOnly.size });
    runtimeIds.push(new Set(found.runtime.keys()));
    for (const kind of Object.keys(graph)) for (const [id, pkg] of found[kind]) graph[kind].set(id, pkg);
  }
  // A crate needed at runtime on any platform is runtime; it is not also build-only.
  for (const id of graph.runtime.keys()) graph.buildOnly.delete(id);

  const lockText = options.lock ?? await readFile(path.join(metadata[0].workspace_root, 'Cargo.lock'), 'utf8');
  const lock = parseLock(lockText);
  const evaluated = [];
  const failing = new Set();
  for (const [id, pkg] of [...graph.runtime.entries()].sort(([, a], [, b]) => compare(a, b))) {
    const own = [];
    evaluated.push({ id, ...await evaluateCrate(pkg, { lock, policy, policyDir, problems: own }) });
    if (own.length) failing.add(id);
    problems.push(...own);
  }
  for (const { name, version, message } of checkSiblings(evaluated)) {
    problems.push(name + ' ' + version + ': ' + message);
    failing.add(evaluated.find(item => item.record.name === name && item.record.version === version).id);
  }
  const blocked = perTarget.map((item, index) => ({
    target: item.target, crates: [...runtimeIds[index]].filter(id => failing.has(id)).length,
  })).filter(item => item.crates > 0);
  return { shell, graph, perTarget, lockText, evaluated, blocked };
}

// Everything the notices need and nothing about a bundle: used before bundling so the Rust notices exist to be packed.
export async function buildRustNotices(options) {
  const problems = [];
  const { shell, graph, perTarget, lockText, evaluated, blocked } = await resolveCrates(options, problems);
  if (problems.length) fail(problems, blocked);
  const notices = renderNotices(shell, evaluated, options.policy.copyleft);
  return {
    notices,
    summary: {
      schema: 1, generator: 'native-inventory-rust-notices', shell: { name: shell.name, version: shell.version },
      targets: perTarget, crates: crateRecords(graph, evaluated),
      inputs: { cargoLock: sha256(lockText), policy: options.policyHash ?? null, notices: sha256(notices) },
    },
  };
}

const crateRecords = (graph, evaluated) => ({
  runtime: evaluated.map(item => item.record),
  buildOnly: [...graph.buildOnly.values()].sort(compare).map(pkg => ({
    name: pkg.name, version: pkg.version, licence: pkg.license ?? null,
    note: 'build-only: not linked into the shipped binary and not redistributed',
  })),
  firstParty: [...graph.firstParty.values()].sort(compare).map(pkg => ({ name: pkg.name, version: pkg.version })),
});

// options: the resolveCrates options plus { format, native, bundle, payload, installed, control, expectNotices (text) }
export async function buildInventory(options) {
  if (!options.native) throw new Error('the compiled native binary is required (--native)');
  const problems = [];
  const { policy } = options;
  const policyDir = options.policyDir ?? here;
  const { shell, graph, perTarget, lockText, evaluated, blocked } = await resolveCrates(options, problems);

  const inventory = {
    schema: 1,
    generator: 'native-inventory',
    shell: { name: shell.name, version: shell.version },
    format: options.format ?? null,
    targets: perTarget,
    runtime: [],
    binaries: {},
    differences: [],
    crates: crateRecords(graph, evaluated),
    components: [],
    osProvided: [],
    inputs: { cargoLock: sha256(lockText), policy: options.policyHash ?? null, notices: null },
  };
  const notices = renderNotices(shell, evaluated, policy.copyleft);
  inventory.inputs.notices = sha256(notices);
  // The notices packed before bundling must be exactly the ones this run derives from the same locked graph.
  if (options.expectNotices !== undefined && options.expectNotices !== notices) {
    problems.push('the Rust notices packed before bundling differ from those derived now (sha256 ' +
      sha256(options.expectNotices) + ' versus ' + inventory.inputs.notices + ')');
  }

  const names = new Set([
    ...[...graph.firstParty.values()].map(pkg => 'cargo:' + pkg.name + '@' + pkg.version),
    ...evaluated.map(item => item.record.id),
  ]);

  const native = await fileRecord(options.native);
  if (!native.type) problems.push('native file has no ELF, Mach-O or PE signature: ' + native.name);
  inventory.inputs.native = { name: native.name, sha256: native.sha256 };
  inventory.binaries[native.hash] = 'cargo:' + shell.name + '@' + shell.version;
  if (options.format) {
    if (!FORMATS.includes(options.format)) throw new Error('unknown bundle format ' + options.format);
    const nsis = options.format === 'nsis';
    if (nsis && options.bundle && !(await lstat(options.bundle)).isFile()) throw new Error('expected a regular NSIS installer');
    const bundle = options.bundle ? await fileRecord(options.bundle, nsis) : null;
    if (bundle) inventory.inputs.bundle = { name: bundle.name, sha256: bundle.sha256 };
    const trees = { payload: options.payload, installed: options.installed, control: options.control };
    if (!options.payload || !options.installed) problems.push('both --payload and --installed trees are required with a bundle format');
    const result = await inspectBundle({
      policy, policyDir, format: options.format, shell, native, bundle,
      trees: Object.fromEntries(Object.entries(trees).filter(([, dir]) => dir)), problems,
    });
    for (const [hash, name] of result.binaries) inventory.binaries[hash] = name;
    for (const item of result.components) names.add(item.name);
    inventory.components = result.components.map(({ package: _package, ...item }) => item);
    if (result.uninstaller) {
      inventory.inputs.uninstaller = result.uninstaller;
      if (sha256(await readFile(options.bundle)) !== bundle.hash) problems.push('NSIS installer changed during inspection');
    }
    inventory.osProvided = result.osProvided;
    inventory.differences = installDifferences({ policy, format: options.format, files: result.files, problems });
  }
  inventory.runtime = [...names].sort();
  inventory.binaries = Object.fromEntries(Object.entries(inventory.binaries).sort(([a], [b]) => a.localeCompare(b)));
  if (problems.length) fail(problems, blocked);
  checkContract(inventory);
  return { inventory, notices };
}

const usage = [
  'node scripts/native-inventory.mjs --manifest CARGO_TOML --target TRIPLE [--target TRIPLE ...] --native FILE',
  '    [--package NAME] [--feature NAME ...] [--no-default-features] [--policy FILE]',
  '    [--format deb|appimage|nsis|dmg|zip --bundle FILE --payload DIR --installed DIR [--control DIR]]',
  '    [--output INVENTORY_JSON] [--notices RUST_NOTICES_TXT] [--expect-notices RUST_NOTICES_TXT]',
  'Before bundling, emit the Rust notices with: node scripts/native-inventory-rust-notices.mjs --help',
].join('\n');

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      manifest: { type: 'string' }, target: { type: 'string', multiple: true }, package: { type: 'string' },
      feature: { type: 'string', multiple: true }, 'no-default-features': { type: 'boolean' },
      policy: { type: 'string' }, native: { type: 'string' }, bundle: { type: 'string' }, format: { type: 'string' },
      payload: { type: 'string' }, installed: { type: 'string' }, control: { type: 'string' },
      output: { type: 'string' }, notices: { type: 'string' }, 'expect-notices': { type: 'string' },
    },
  });
  if (positionals.length || !values.manifest || !values.native || !values.target?.length) throw new Error(usage);
  const resolve = value => value && path.resolve(value);
  const policyFile = resolve(values.policy ?? defaultPolicy);
  const { inventory, notices } = await buildInventory({
    policy: await loadPolicy(policyFile), policyDir: path.dirname(policyFile),
    policyHash: sha256(await readFile(policyFile)),
    manifest: resolve(values.manifest), targets: values.target, package: values.package,
    features: values.feature, noDefaultFeatures: values['no-default-features'],
    format: values.format, native: resolve(values.native), bundle: resolve(values.bundle),
    payload: resolve(values.payload), installed: resolve(values.installed), control: resolve(values.control),
    expectNotices: values['expect-notices'] ? await readFile(resolve(values['expect-notices']), 'utf8') : undefined,
  });
  const json = JSON.stringify(inventory, null, 2) + '\n';
  // Never overwrite an earlier inventory or notice file: a stale one must not pass for this build.
  if (values.output) await writeFile(resolve(values.output), json, { flag: 'wx' });
  if (values.notices) await writeFile(resolve(values.notices), notices, { flag: 'wx' });
  if (values.output || values.notices) {
    console.log('native-inventory: ' + inventory.crates.runtime.length + ' runtime crates, ' + inventory.components.length +
      ' bundled components, ' + Object.keys(inventory.binaries).length + ' binaries, ' + inventory.crates.buildOnly.length +
      ' build-only crates');
  } else {
    console.log(json);
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch(error => {
    console.error('native-inventory: ' + error.message);
    process.exitCode = 1;
  });
}
