// Actual bundle inputs -> component provenance, OS provenance and installed-tree
// differences. This reads extracted trees itself; it does not use the scanner.
// Every binary must be claimed by exactly one reviewed component, every
// redistributed component must carry pinned copyright evidence, and anything
// this module cannot open or classify is a problem, never a skip.

import { lstat, readdir, readFile, readlink } from 'node:fs/promises';
import path from 'node:path';
import { gunzipSync } from 'node:zlib';
import { elect } from './native-inventory-licence.mjs';
import { sha256 } from './native-inventory-policy.mjs';

export function binaryType(bytes) {
  const magic = bytes.subarray(0, 4).toString('hex');
  if (magic === '7f454c46') return 'ELF';
  if (/^(?:feedfac[ef]|c[ef]faedfe|cafebab[ef]|b[ef]bafeca)$/.test(magic)) return 'Mach-O';
  if (magic.startsWith('4d5a')) return 'PE';
  return null;
}

function archiveKind(bytes) {
  const magic = bytes.subarray(0, 4).toString('hex');
  if (binaryType(bytes) === 'ELF' && bytes.toString('latin1', 8, 11) === 'AI\x02') return 'appimage';
  if (bytes.toString('latin1', 0, 21) === '!<arch>\ndebian-binary') return 'deb';
  if (bytes.length >= 512 && bytes.subarray(-512, -508).toString() === 'koly') return 'dmg';
  if (binaryType(bytes) === 'PE' && bytes.includes(Buffer.from('\xef\xbe\xad\xdeNullsoftInst', 'latin1'))) return 'nsis';
  if (magic === '504b0304' || magic === '504b0506') return 'zip';
  if (magic.startsWith('1f8b')) return 'gzip';
  if (bytes.toString('latin1', 257, 262) === 'ustar') return 'tar';
  return null;
}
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
        files.set(name, { hash: sha256(bytes), type: binaryType(bytes) });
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
  const kind = archiveKind(bytes);
  if (kind === 'gzip') {
    try {
      const inner = gunzipSync(bytes, { maxOutputLength: 512 * 1024 * 1024 });
      if (binaryType(inner) || archiveKind(inner)) problems.push(location + ': compressed binary or archive');
    } catch {
      problems.push(location + ': unreadable gzip');
    }
  } else if (kind) {
    problems.push(location + ': nested ' + kind + ' archive; extract it before inventorying');
  } else if (archiveName.test(location)) {
    problems.push(location + ': unreadable or unsupported archive');
  }
}

export function debDependencies(controlText) {
  const names = new Set();
  const unfolded = controlText.replace(/\r?\n[ \t]+/g, ' ');
  for (const line of unfolded.split(/\r?\n/)) {
    const match = /^(Depends|Pre-Depends|Recommends|Suggests):\s*(.*)$/i.exec(line);
    if (!match) continue;
    for (const alternative of match[2].split(/[,|]/)) {
      const name = alternative.replace(/\([^)]*\)|\[[^\]]*\]|<[^>]*>/g, '').trim().split(/\s+/)[0].replace(/:[\w-]+$/, '');
      if (name) names.add(name);
    }
  }
  return names;
}

const COPYRIGHT_FILE = /(?:^|\/)share\/(?:doc\/[^/]+\/copyright|licenses\/.+)$/;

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
      const owners = compiled.filter(candidate => candidate.patterns.some(pattern => pattern.test(name)));
      if (owners.length > 1) problems.push(treeName + '/' + name + ': claimed by more than one component: ' +
        owners.map(owner => owner.item.id).join(', '));
      for (const owner of owners) {
        owner.matched.add(treeName + '/' + name);
        used.set(owner.item.id, owner.item);
      }
      if (!entry.type) continue;
      if (entry.hash === native.hash) continue;
      if (owners.length === 1) claim(entry.hash, nameOf(owners[0].item), treeName + '/' + name);
      else if (!owners.length) problems.push('unreviewed binary ' + treeName + '/' + name + ' ' + entry.hash);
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
    // 107 Debian copyright files beside the libraries: each must belong to a reviewed component.
    for (const [treeName, tree] of Object.entries(files)) {
      for (const name of tree.keys()) {
        if (COPYRIGHT_FILE.test(name) && !claimed.has(name)) problems.push(treeName + '/' + name + ': copyright file belongs to no reviewed component');
      }
    }
  }

  const provided = policy.osProvided.filter(item => item.formats.includes(format));
  if (format === 'deb') {
    if (!trees.control) {
      problems.push('deb needs the extracted control directory (--control)');
    } else {
      const control = await readFile(path.join(trees.control, 'control'), 'utf8').catch(() => null);
      if (control === null) {
        problems.push('control directory has no control file');
      } else {
        const depends = debDependencies(control);
        const known = new Set([...provided.map(item => item.package).filter(Boolean), ...components.map(item => item.package)]);
        for (const name of depends) if (!known.has(name)) problems.push('unreviewed deb dependency ' + name);
        for (const item of provided) if (item.package && !depends.has(item.package)) {
          problems.push('os-provided ' + item.name + ' is not a dependency of the package (' + item.package + ')');
        }
      }
    }
  }
  return { binaries, components, osProvided: provided.map(item => ({ ...item })), files };
}

// Extracted payload against the installed tree, as an installer leaves them.
export function installDifferences({ policy, format, files, problems }) {
  if (!files.payload || !files.installed) return [];
  const table = tree => Object.fromEntries([...tree].map(([name, entry]) => [name, entry.hash]));
  let before = table(files.payload);
  const after = table(files.installed);
  if (format === 'zip' || format === 'dmg') {
    const plists = Object.keys(before).filter(name => /^[^/]+\.app\/Contents\/Info\.plist$/.test(name));
    if (plists.length !== 1) {
      problems.push('expected one .app with Info.plist in the payload');
      return [];
    }
    const prefix = plists[0].split('/')[0] + '/';
    before = Object.fromEntries(Object.entries(before)
      .filter(([name]) => name.startsWith(prefix)).map(([name, hash]) => [name.slice(prefix.length), hash]));
  }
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
