// Actual bundle inputs -> component provenance, OS provenance and installed-tree
// differences. This reads extracted trees itself; it does not use the scanner.
// Every binary must be claimed by exactly one reviewed component, every
// redistributed component must carry pinned copyright evidence, and anything
// this module cannot open or classify is a problem, never a skip.

import { lstat, readdir, readFile, readlink } from 'node:fs/promises';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';
import { elect } from './native-inventory-licence.mjs';
import { parsePolicy, sha256 } from './native-inventory-policy.mjs';
import { archiveType } from './native-archive.mjs';
import { binaryType } from './native-binary.mjs';

const archiveName = /\.(?:zip|tar|gz|7z|rar|cab|deb|dmg|msi|appimage|xz|bz2|zst|tgz)$/i;
export function globToRegExp(glob) {
  let source = '';
  for (let i = 0; i < glob.length; i++) {
    const char = glob[i];
    if (char === '*' && glob[i + 1] === '*') {
      source += glob[i + 2] === '/' ? '(?:.*/)?' : '.*';
      i += glob[i + 2] === '/' ? 2 : 1;
    } else if (char === '*') source += '[^/]*';
    else if (char === '?') source += '[^/]';
    else source += char.replace(/[\\^$.|+()[\]{}]/g, '\\$&');
  }
  return new RegExp('^' + source + '$');
}

// Walks without following links, like an installer would not. Returns
// name -> { hash, type } for regular files and 'link:<hash of target>' entries.
export async function walkTree(root, problems, label) {
  const files = new Map();
  if (!(await lstat(root)).isDirectory()) throw new Error(label + ': input must be a real directory');
  async function descend(dir, prefix) {
    for (const entry of (await readdir(dir)).sort()) {
      const name = prefix + entry;
      const file = path.join(dir, entry);
      if (entry.includes('\\') || /[\r\n]/.test(entry)) {
        problems.push(label + ': unsafe filename ' + JSON.stringify(name));
        continue;
      }
      const info = await lstat(file);
      if (info.isDirectory()) {
        await descend(file, name + '/');
      } else if (info.isSymbolicLink()) {
        files.set(name, { hash: 'link:' + sha256(await readlink(file)), type: null, link: true });
      } else if (info.isFile()) {
        const bytes = await readFile(file);
        const hash = sha256(bytes);
        files.set(name, { hash, type: binaryType(bytes) });
        checkNested(label + '/' + name, bytes, problems);
      } else {
        problems.push(label + ': ' + name + ' is not a regular file or link');
      }
    }
  }
  await descend(root, '');
  if (!files.size) throw new Error(label + ': empty tree');
  return files;
}

// A gzip member is opened (documentation is routinely compressed); every other
// archive needs extracting first because its binaries would otherwise be invisible.
function checkNested(location, bytes, problems) {
  const kind = archiveType(bytes);
  if (kind === 'gzip') {
    try {
      const inner = gunzipSync(bytes, { maxOutputLength: 512 * 1024 * 1024 });
      if (binaryType(inner) || archiveType(inner)) problems.push(location + ': compressed binary or archive');
    } catch {
      problems.push(location + ': unreadable gzip');
    }
  } else if (kind) {
    problems.push(location + ': nested ' + kind + ' archive; extract it before inventorying');
  } else if (archiveName.test(location)) {
    problems.push(location + ': unreadable or unsupported archive');
  }
}

const COPYRIGHT_FILE = /(?:^|\/)share\/(?:doc\/[^/]+\/copyright|licenses\/.+)$/;

const linuxDir = new URL('./native-inventory-linux/', import.meta.url);
const digest = /^[a-f0-9]{64}$/;

// A name or SONAME alone cannot identify a prebuilt library. Pin every
// approved file (including scripts) to bytes in both independent trees.
function checkPins(pins, files, problems) {
  for (const [name, hash] of Object.entries(pins)) {
    if (/[?*]/.test(name) || typeof hash !== 'string' || !digest.test(hash)) {
      throw new Error('invalid Linux file pin: ' + name);
    }
    for (const root of ['payload', 'installed']) {
      const entry = files[root]?.get(name);
      if (entry?.hash !== hash) {
        problems.push(root + '/' + name + ': expected SHA-256 ' + hash + ', found ' + (entry?.hash ?? 'no file'));
      }
    }
  }
}

export async function loadLinuxPolicy(policy, files, problems) {
  const record = JSON.parse(await readFile(new URL('policy.json', linuxDir)));
  if (Object.keys(record).sort().join() !== 'components,osProvided') throw new Error('invalid Linux policy keys');
  const components = record.components.map(item => {
    if (!item.source?.startsWith('https://') || item.optional || item.copyright.some(proof => 'root' in proof)) {
      throw new Error(item.id + ': Linux reviews require a source URL, required files and packaged copyright');
    }
    checkPins(item.files, files, problems);
    return {
      ...item, files: Object.keys(item.files),
      copyright: item.copyright.flatMap(proof => [proof, { ...proof, root: 'installed' }]),
    };
  });
  // Reuse the strict schema and the base licence tiers. Linux records cannot
  // add licences, exceptions, crates or reasons to ignore install differences.
  const checked = parsePolicy({
    schema: 1, ...policy,
    components: [...policy.components, ...components],
    osProvided: [...policy.osProvided, ...record.osProvided],
  });
  const pending = await pendingAppImage(files, problems);
  return { policy: checked, pending };
}

// This is a queue for review, never an approval mechanism. Collapse identical
// pending findings across the two trees without claiming a single binary.
async function pendingAppImage(files, problems) {
  const bytes = await readFile(new URL('appimage-review.json', linuxDir));
  const review = JSON.parse(bytes);
  if (review.status !== 'pending' || !review.ubuntu.length) throw new Error('invalid pending AppImage review');
  problems.push('AppImage distribution pending review of the static runtime (patched libfuse), GTK hook and ' +
    review.ubuntu.length + ' Ubuntu source packages. See native-inventory-linux/appimage-review.json.');
  const pending = new Map();
  for (const item of [review.gtk, ...review.ubuntu]) {
    if (!item.name || !item.licences || !item.source?.startsWith('https://') ||
        (item !== review.gtk && (!item.version || !digest.test(item.sha256)))) {
      throw new Error('incomplete AppImage review: ' + item.name);
    }
    checkPins(item.files, files, problems);
    for (const [name, hash] of Object.entries(item.files)) {
      if (pending.has(name)) throw new Error('duplicate AppImage review path ' + name);
      pending.set(name, hash);
    }
  }
  checkPins(review.commonLicences, files, problems);
  checkPins({
    'usr/share/doc/practice-exam/SOURCES.json': sha256(bytes),
    'usr/share/doc/practice-exam/COMMON-LICENSES.txt': sha256(await readFile(new URL('appimage-common-licenses.txt', linuxDir))),
  }, files, problems);
  return pending;
}

async function evidenceFile(item, trees, policyDir, files) {
  if (item.root === 'policy') {
    const bytes = await readFile(path.join(policyDir, item.path)).catch(() => null);
    return bytes && { sha256: sha256(bytes), bytes };
  }
  const entry = files[item.root]?.get(item.path);
  if (!entry || entry.link || !trees[item.root]) return null;
  return { sha256: entry.hash };
}

// Redistributed, non-crate components: binaries, installer runtimes and the
// copyright files beside them. Returns the pieces of the inventory they own.
export async function inspectBundle({ policy, policyDir, format, shell, native, bundle, trees, problems }) {
  const files = {};
  for (const [name, dir] of Object.entries(trees)) {
    if (dir) files[name] = await walkTree(dir, problems, name);
  }
  let pending = new Map();
  if (policyDir === import.meta.dirname) {
    ({ policy, pending } = await loadLinuxPolicy(policy, files, problems));
  }
  const rootName = 'cargo:' + shell.name + '@' + shell.version;
  const binaries = new Map([[native.hash, rootName]]);
  const claim = (hash, name, where) => {
    if (binaries.has(hash) && binaries.get(hash) !== name) {
      problems.push(where + ': hash ' + hash + ' is claimed as both ' + binaries.get(hash) + ' and ' + name);
    }
    binaries.set(hash, name);
  };
  const forFormat = policy.components.filter(item => item.formats.includes(format));
  const compiled = forFormat.filter(item => item.kind !== 'launcher').map(item => ({
    item, patterns: item.files.map(globToRegExp), matched: new Set(),
  }));
  const claimed = new Set();
  const used = new Map();
  const nameOf = item => item.kind + ':' + item.name + (item.version ? '@' + item.version : '');

  for (const [treeName, tree] of Object.entries(files)) {
    for (const [name, entry] of tree) {
      const location = treeName + '/' + name;
      const owners = compiled.filter(candidate => candidate.patterns.some(pattern => pattern.test(name)));
      if (owners.length > 1) problems.push(location + ': claimed by more than one component: ' +
        owners.map(owner => owner.item.id).join(', '));
      for (const owner of owners) {
        owner.matched.add(location);
        used.set(owner.item.id, owner.item);
      }
      if (pending.size && !owners.length && pending.get(name) !== entry.hash &&
          /^(?:apprun-hooks|usr\/lib\/girepository-1\.0|usr\/share\/glib-2\.0\/schemas)\//.test(name)) {
        problems.push('unreviewed AppImage hook or data file ' + treeName + '/' + name);
      }
      if (!entry.type || entry.hash === native.hash) continue;
      if (owners.length === 1) claim(entry.hash, nameOf(owners[0].item), location);
      else if (!owners.length && pending.get(name) !== entry.hash) problems.push('unreviewed binary ' + location + ' ' + entry.hash);
    }
  }
  if (bundle && bundle.type) {
    const launchers = forFormat.filter(item => item.kind === 'launcher');
    if (launchers.length !== 1) {
      problems.push('bundle ' + bundle.name + ' is a native binary (' + bundle.hash + ') and ' + format +
        ' needs exactly one reviewed launcher component, found ' + launchers.length);
    } else {
      claim(bundle.hash, nameOf(launchers[0]), 'bundle');
      used.set(launchers[0].id, launchers[0]);
    }
  }
  for (const { item, matched } of compiled) {
    if (!matched.size && !item.optional) problems.push('component ' + item.id + ' matches no file in the ' + format + ' trees');
  }
  for (const item of forFormat.filter(entry => entry.kind === 'launcher')) {
    if (!used.has(item.id) && !item.optional) problems.push('launcher component ' + item.id + ' has no native bundle file');
  }

  const components = [];
  for (const item of [...used.values()].sort((a, b) => a.id.localeCompare(b.id))) {
    const libraries = item.formats.every(entry => entry === 'appimage') ? policy.libraries : [];
    let applied;
    try {
      ({ applied } = elect(item.licences, {
        tiers: [{ name: 'permissive', ids: policy.permissive }, { name: 'extended', ids: policy.extended },
          { name: 'library', ids: libraries }],
        exceptions: policy.exceptions,
      }));
    } catch (error) {
      problems.push('component ' + item.id + ': ' + error.message);
      continue;
    }
    if (applied.some(id => policy.copyleft.includes(id) || libraries.includes(id)) && !item.source) {
      problems.push('component ' + item.id + ': ' + applied.join(', ') + ' needs a source provision');
    }
    const evidence = [];
    for (const proof of item.copyright) {
      const found = await evidenceFile(proof, trees, policyDir, files);
      if (!found) {
        problems.push('component ' + item.id + ': missing copyright evidence ' + proof.root + ':' + proof.path);
      } else if (found.sha256 !== proof.sha256) {
        problems.push('component ' + item.id + ': copyright evidence ' + proof.path + ' changed (' + found.sha256 + ')');
      } else {
        evidence.push(proof);
        if (proof.root !== 'policy') claimed.add(proof.path);
      }
    }
    components.push({
      id: item.id, name: nameOf(item), kind: item.kind, package: item.name, licence: item.licences, applied,
      approval: item.approval, source: item.source ?? null, copyright: evidence,
    });
  }
  if (format === 'appimage') {
    // Each copyright file needs an owner. Exact pending files already fail above.
    for (const [treeName, tree] of Object.entries(files)) {
      for (const [name, entry] of tree) {
        if (COPYRIGHT_FILE.test(name) && !claimed.has(name) && pending.get(name) !== entry.hash) {
          problems.push(treeName + '/' + name + ': copyright file belongs to no reviewed component');
        }
      }
    }
  }

  const provided = policy.osProvided.filter(item => item.formats.includes(format));
  return { binaries, components, osProvided: provided.map(item => ({ ...item })), files };
}

// Extracted payload against the installed tree, as an installer leaves them.
export function installDifferences({ policy, format, files, problems }) {
  if (!files.payload || !files.installed) return [];
  const table = tree => Object.fromEntries([...tree].map(([name, entry]) => [name, entry.hash]));
  const before = table(files.payload);
  const after = table(files.installed);

  const reasons = policy.installDifferences.filter(item => item.formats.includes(format))
    .map(item => ({ pattern: globToRegExp(item.path), reason: item.reason }));
  const differences = [];
  for (const name of [...new Set([...Object.keys(before), ...Object.keys(after)])].sort()) {
    const extracted = Object.hasOwn(before, name) ? before[name] : null;
    const installed = Object.hasOwn(after, name) ? after[name] : null;
    if (extracted === installed) continue;
    const match = reasons.find(item => item.pattern.test(name));
    if (!match) problems.push('unexplained installed tree difference: ' + name);
    else differences.push({ path: name, extracted, installed, reason: match.reason });
  }
  return differences;
}
