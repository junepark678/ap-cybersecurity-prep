// Locked Cargo metadata -> runtime / build-only crate classification.
//
// Runtime means linked into the shipped binary: reachable from the shell
// package through normal dependency edges only. A procedural macro runs inside
// the compiler, so it is build-only, and so is everything only it reaches.
// Build-script edges are build-only, dev-dependencies are never traversed.

import { spawnSync } from 'node:child_process';
import path from 'node:path';

// Runs from the manifest's folder, as the Tauri build does, so cargo reads the same
// rust-toolchain.toml and .cargo/config.toml the build reads.
export function cargoMetadata({ manifest, target, cargo = 'cargo', features = [], noDefaultFeatures = false }) {
  const args = ['metadata', '--locked', '--format-version', '1', '--manifest-path', manifest];
  if (target) args.push('--filter-platform', target);
  if (features.length) args.push('--features', features.join(','));
  if (noDefaultFeatures) args.push('--no-default-features');
  const result = spawnSync(cargo, args, {
    cwd: path.dirname(manifest), encoding: 'utf8', maxBuffer: 512 * 1024 * 1024, timeout: 600_000,
    env: { ...process.env, LC_ALL: 'C' },
  });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error('cargo metadata failed: ' + (result.stderr || result.signal).trim());
  return JSON.parse(result.stdout);
}

// Cargo.lock is TOML but the package tables are flat; read only what is needed.
export function parseLock(text) {
  const packages = [];
  let current = null;
  for (const line of text.split(/\r?\n/)) {
    if (line.trim() === '[[package]]') {
      current = {};
      packages.push(current);
    } else if (/^\[/.test(line)) {
      current = null;
    } else if (current) {
      const match = /^(name|version|source|checksum)\s*=\s*"([^"]*)"\s*$/.exec(line);
      if (match) current[match[1]] = match[2];
    }
  }
  const index = new Map();
  for (const entry of packages) {
    if (!entry.name || !entry.version) throw new Error('Cargo.lock: package without name or version');
    const key = [entry.name, entry.version, entry.source ?? ''].join('\0');
    if (index.has(key)) throw new Error('Cargo.lock: duplicate package ' + entry.name + ' ' + entry.version);
    index.set(key, entry);
  }
  return index;
}

const procMacro = pkg => pkg.targets.some(target => target.kind.includes('proc-macro'));

function shape(metadata) {
  if (!metadata || metadata.version !== 1 || !Array.isArray(metadata.packages) ||
      !Array.isArray(metadata.workspace_members) || !metadata.resolve || !Array.isArray(metadata.resolve.nodes)) {
    throw new Error('unsupported cargo metadata (expected format version 1 with a resolve graph)');
  }
  for (const node of metadata.resolve.nodes) {
    if (!Array.isArray(node.deps) || node.deps.some(dep => !Array.isArray(dep.dep_kinds))) {
      throw new Error('unsupported cargo metadata (dependency kinds missing for ' + node.id + ')');
    }
  }
  const byId = new Map(metadata.packages.map(pkg => [pkg.id, pkg]));
  const nodes = new Map(metadata.resolve.nodes.map(node => [node.id, node]));
  return { byId, nodes };
}

// Which workspace member is the shipped binary. Explicit unless there is exactly one.
export function shellPackage(metadata, name) {
  const { byId } = shape(metadata);
  const members = metadata.workspace_members.map(id => byId.get(id));
  const candidates = name
    ? members.filter(pkg => pkg.name === name)
    : members.filter(pkg => pkg.targets.some(target => target.kind.includes('bin')));
  if (candidates.length !== 1) {
    throw new Error(name ? 'workspace has no package ' + name
      : 'expected exactly one workspace binary package, found ' + candidates.length + ' (use --package)');
  }
  if (!candidates[0].targets.some(target => target.kind.includes('bin'))) {
    throw new Error(candidates[0].name + ' has no binary target');
  }
  return candidates[0];
}

// Returns Maps of package id -> package for the shell (first party), its
// runtime crates and its build-only crates, for one resolved platform.
export function classify(metadata, shell) {
  const { byId, nodes } = shape(metadata);
  const members = new Set(metadata.workspace_members);
  const runtime = new Set([shell.id]);
  const reached = new Set([shell.id]);
  const queue = [shell.id];
  const edges = (id, kinds) => (nodes.get(id)?.deps ?? [])
    .filter(dep => dep.dep_kinds.some(kind => kinds.includes(kind.kind)))
    .map(dep => dep.pkg);
  while (queue.length) {
    const id = queue.pop();
    for (const next of edges(id, [null])) {
      if (!byId.has(next)) throw new Error('metadata references unknown package ' + next);
      reached.add(next);
      if (procMacro(byId.get(next)) || runtime.has(next)) continue;
      runtime.add(next);
      queue.push(next);
    }
  }
  // Everything else that building the shell needs: build scripts, macros and what they pull in.
  const buildQueue = [...reached].filter(id => !runtime.has(id));
  for (const id of runtime) for (const next of edges(id, ['build'])) if (!reached.has(next)) {
    reached.add(next);
    buildQueue.push(next);
  }
  while (buildQueue.length) {
    const id = buildQueue.pop();
    for (const next of edges(id, [null, 'build'])) if (!reached.has(next)) {
      reached.add(next);
      buildQueue.push(next);
    }
  }
  const pick = predicate => new Map([...reached].filter(predicate).sort().map(id => [id, byId.get(id)]));
  return {
    firstParty: pick(id => members.has(id) && runtime.has(id)),
    runtime: pick(id => !members.has(id) && runtime.has(id)),
    buildOnly: pick(id => !members.has(id) && !runtime.has(id)),
  };
}
