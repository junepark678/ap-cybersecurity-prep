// Restore every Ubuntu file in the Tauri AppDir to the exact bytes of its
// archive package, then repack it with the same type 2 runtime. See
// linux-packaging.md. Run on the Ubuntu build host after `tauri build`:
//
//   node scripts/desktop-ci/linux-library-bytes.mjs --appdir <AppDir> \
//     --appimage <built AppImage> --output <new AppImage> --report <json> --work <empty dir>
//
// Nothing is approved here. Every file must be the application's own, a known
// generated cache, or a package member whose bytes are proved against a .deb
// listed in a signed Ubuntu index. Anything else, any ambiguity and any unsafe
// link fails the run before the tree changes, and the changed tree is audited
// again before an output exists.

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
  chmodSync, cpSync, existsSync, linkSync, lstatSync, mkdirSync, readdirSync, readFileSync, readlinkSync, rmdirSync,
  realpathSync, renameSync, rmSync, unlinkSync, writeFileSync,
} from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';
import { bindDeb, bindPackage, loadIndexes, omissionChanges, provenanceManifest, reconcileManifest } from './ubuntu-index.mjs';

const posix = path.posix;
export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

// Files the application or its installer supplies. Their review is separate.
const OWN = [
  /^AppRun$/, /^AppRun\.wrapped$/, /^apprun-hooks\/linuxdeploy-plugin-gtk\.sh$/, /^Practice Exam\.png$/,
  /^usr\/bin\/practice-exam$/, /^usr\/lib\/Practice Exam\/[^/]+(?:\/[^/]+)*$/,
  /^usr\/share\/applications\/Practice Exam\.desktop$/, /^usr\/share\/doc\/practice-exam\/[^/]+$/,
  /^usr\/share\/icons\/hicolor\/[^/]+\/apps\/practice-exam\.png$/,
];
// The only own files that may be ELF. Anything else that is an ELF, such as a
// library under usr/lib/Practice Exam/, has no review and fails the run.
export const OWN_ELF = new Set(['AppRun.wrapped', 'usr/bin/practice-exam']);
// Generated from package inputs on the build host. No package owns them.
export const GENERATED = new Set([
  'usr/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache', 'usr/lib/gtk-3.0/3.0.0/immodules.cache',
  'usr/lib/gio/modules/giomodule.cache', 'usr/share/glib-2.0/schemas/gschemas.compiled',
]);
export const own = name => OWN.some(pattern => pattern.test(name));

export const MULTIARCH = 'x86_64-linux-gnu';
export const WEBKIT_DIR = '/usr/lib/' + MULTIARCH + '/webkit2gtk-4.1';
export const WEBKIT_HELPERS = ['WebKitWebProcess', 'WebKitNetworkProcess', 'injected-bundle/libwebkit2gtkinjectedbundle.so'];
export const SHIM = 'libapcy-webkit-paths.so';
export const SHIM_SOURCE = fileURLToPath(new URL('./apcy-webkit-paths.c', import.meta.url));
export const TIFF_LOADER = 'usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-tiff.so';
// The only packages the TIFF omission may take out besides the loader itself.
export const TIFF_STACK = new Set(['libtiff5', 'libjbig0', 'libdeflate0']);
export const LOADER_CACHE = 'usr/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache';
export const MANIFEST = 'usr/share/doc/practice-exam/SOURCES.json';

// ---------------------------------------------------------------------------
// ELF64 little-endian reading. Anything else is not an x86_64 payload.

export function isElf(bytes) {
  return bytes.length >= 4 && bytes.readUInt32BE(0) === 0x7f454c46;
}

export function elf(bytes) {
  if (!isElf(bytes) || bytes[4] !== 2 || bytes[5] !== 1) throw new Error('not a 64-bit little-endian ELF');
  const shoff = Number(bytes.readBigUInt64LE(0x28));
  const shentsize = bytes.readUInt16LE(0x3a);
  const shnum = bytes.readUInt16LE(0x3c);
  const shstrndx = bytes.readUInt16LE(0x3e);
  if (!shoff || shentsize !== 64 || shoff + shnum * 64 > bytes.length) throw new Error('missing or truncated section headers');
  const sections = [];
  for (let i = 0; i < shnum; i++) {
    const at = shoff + i * 64;
    sections.push({
      nameOffset: bytes.readUInt32LE(at), type: bytes.readUInt32LE(at + 4),
      offset: Number(bytes.readBigUInt64LE(at + 0x18)), size: Number(bytes.readBigUInt64LE(at + 0x20)),
      link: bytes.readUInt32LE(at + 0x28),
    });
  }
  const cstring = (table, offset) => {
    const start = table.offset + offset;
    const end = bytes.indexOf(0, start);
    if (start >= table.offset + table.size || end < 0 || end >= table.offset + table.size) throw new Error('bad string');
    return bytes.toString('latin1', start, end);
  };
  const names = sections[shstrndx];
  for (const section of sections) section.name = names ? cstring(names, section.nameOffset) : '';
  const result = { sections, end: shoff + shnum * 64, needed: [], soname: null, runpath: null, buildId: null };
  for (const section of sections) {
    if (section.type === 8) continue; // NOBITS has no file bytes.
    if (section.offset + section.size > bytes.length) throw new Error('section ' + section.name + ' outside file');
    if (section.type === 6) { // SHT_DYNAMIC
      const strings = sections[section.link];
      for (let at = section.offset; at + 16 <= section.offset + section.size; at += 16) {
        const tag = Number(bytes.readBigInt64LE(at));
        const value = Number(bytes.readBigUInt64LE(at + 8));
        if (tag === 0) break;
        if (tag === 1) result.needed.push(cstring(strings, value));
        if (tag === 14) result.soname = cstring(strings, value);
        if (tag === 15 || tag === 29) result.runpath = cstring(strings, value);
      }
    }
    if (section.type === 7 && section.name === '.note.gnu.build-id') {
      const at = section.offset;
      const namesz = bytes.readUInt32LE(at), descsz = bytes.readUInt32LE(at + 4), type = bytes.readUInt32LE(at + 8);
      const desc = at + 12 + Math.ceil(namesz / 4) * 4;
      if (type === 3 && bytes.toString('latin1', at + 12, at + 15) === 'GNU' && desc + descsz <= at + section.size) {
        result.buildId = bytes.toString('hex', desc, desc + descsz);
      }
    }
  }
  return result;
}

// ---------------------------------------------------------------------------
// Tree walking. Links are never followed and every link must stay inside.

export function walk(root) {
  const entries = new Map();
  const problems = [];
  const info = lstatSync(root);
  if (!info.isDirectory()) throw new Error(root + ' must be a real directory');
  const descend = (dir, prefix) => {
    for (const entry of readdirSync(dir).sort()) {
      const name = prefix + entry;
      const file = path.join(dir, entry);
      if (/[\\\r\n\0]/.test(entry)) {
        problems.push('unsafe filename ' + JSON.stringify(name));
        continue;
      }
      const stat = lstatSync(file);
      if (stat.isDirectory()) {
        entries.set(name, { kind: 'dir' });
        descend(file, name + '/');
      } else if (stat.isSymbolicLink()) {
        entries.set(name, { kind: 'link', target: readlinkSync(file) });
      } else if (stat.isFile()) {
        entries.set(name, { kind: 'file', mode: stat.mode & 0o777 });
      } else {
        problems.push(name + ' is not a regular file, directory or link');
      }
    }
  };
  descend(root, '');
  return { entries, problems };
}

// Follow relative links inside the tree map only. Returns the final regular
// file name or throws with the reason.
export function resolveLink(entries, name) {
  let current = name;
  for (let hop = 0; hop < 8; hop++) {
    const entry = entries.get(current);
    if (!entry) throw new Error('dangling link ' + name);
    if (entry.kind === 'file') return current;
    if (entry.kind === 'dir') throw new Error('link to a directory ' + name);
    if (posix.isAbsolute(entry.target)) throw new Error('absolute link ' + name + ' -> ' + entry.target);
    const next = posix.normalize(posix.join(posix.dirname(current), entry.target));
    if (next === '..' || next.startsWith('../') || next === '.') throw new Error('link escapes the AppDir ' + name);
    // A link inside a linked directory would escape the map; refuse it.
    for (let parent = posix.dirname(next); parent !== '.'; parent = posix.dirname(parent)) {
      if (entries.get(parent)?.kind !== 'dir') throw new Error('link through a non-directory ' + name);
    }
    current = next;
  }
  throw new Error('link chain too long ' + name);
}

// ---------------------------------------------------------------------------
// gdk-pixbuf loaders.cache: blank-line separated blocks, the first quoted
// line of each names the module.

export function dropLoaderBlock(text, module) {
  const blocks = text.split(/\n\n/);
  const matching = blocks.filter(block => block.split('\n').some(line => line === JSON.stringify(module)));
  if (matching.length !== 1) throw new Error('expected one loaders.cache block for ' + module + ', found ' + matching.length);
  const kept = blocks.filter(block => !matching.includes(block)).join('\n\n');
  if (kept.includes(module) || kept.includes(module.replace(/\.so$/, ''))) {
    throw new Error('loaders.cache still mentions ' + module);
  }
  return kept;
}

// The omission model only resolves literal library names. A path or loader
// token could resolve to a removed file through an adjacent alias.
function checkNeeded(name, info) {
  for (const need of info.needed) {
    if (need.includes('/') || need.includes('$')) throw new Error(name + ' has unsupported DT_NEEDED ' + need);
  }
}

// Remove `start` and every library it alone brings in. Libraries are found by
// their DT_NEEDED name directly under usr/lib, which is how linuxdeploy lays
// them out, following `links` (link name -> regular file) to the file itself.
// A library that any other ELF still needs, by any of its names, stays.
export function exclusiveClosure(start, elfs, links = {}) {
  for (const [name, info] of elfs) checkNeeded(name, info);
  const fileFor = need => {
    const name = 'usr/lib/' + need;
    const file = Object.hasOwn(links, name) ? links[name] : name;
    return elfs.has(file) ? file : null;
  };
  const removed = new Set(start);
  for (let changed = true; changed;) {
    changed = false;
    const wanted = new Set();
    for (const [name, info] of elfs) {
      if (removed.has(name)) continue;
      for (const need of info.needed) {
        const file = fileFor(need);
        if (file) wanted.add(file);
      }
    }
    for (const name of removed) {
      for (const need of elfs.get(name)?.needed ?? []) {
        const file = fileFor(need);
        if (file && !removed.has(file) && !wanted.has(file)) {
          removed.add(file);
          changed = true;
        }
      }
    }
  }
  return removed;
}

// ---------------------------------------------------------------------------
// Package resolution. `host` supplies:
//   realpath(path) -> canonical path or null
//   owners(path) -> ['pkg' ...] owning that exact listed path
//   read(path) -> Buffer of the installed file
//   member(pkg, listed) -> { bytes, mode, version, architecture, deb, origin } from a .deb bound to a
//     signed Ubuntu index; origin carries the index entry and its signed source descriptor
//   binding(pkg) -> { version, architecture, origin } for an installed package that is not
//     downloaded, bound by name, version and architecture to a signed Ubuntu index

const usrAliases = file => {
  const out = [file];
  const merged = /^\/usr\/(lib|lib64|bin|sbin)\//.exec(file);
  if (merged) out.push(file.slice(4));
  return out;
};

export function candidates(name) {
  if (name.startsWith('usr/lib/')) {
    const rest = name.slice('usr/lib/'.length);
    return ['/usr/lib/' + MULTIARCH + '/' + rest, '/usr/lib/' + rest];
  }
  return ['/' + name];
}

export function locate(name, host) {
  const found = new Map();
  for (const candidate of candidates(name)) {
    const real = host.realpath(candidate);
    if (!real) continue;
    for (const listed of usrAliases(real)) {
      for (const pkg of host.owners(listed)) found.set(pkg + '\0' + listed, { pkg, listed, real });
    }
  }
  const owners = [...found.values()];
  if (!owners.length) throw new Error('no installed package provides ' + name);
  if (owners.length > 1) {
    throw new Error('ambiguous package source for ' + name + ': ' + owners.map(item => item.pkg + ':' + item.listed).join(', '));
  }
  return owners[0];
}

// The AppDir copy may differ only where linuxdeploy rewrote an ELF. It must
// then be the same build as the package member.
export function sameBuild(current, original, name) {
  if (current.equals(original)) return 'unchanged';
  if (!isElf(current) || !isElf(original)) throw new Error(name + ' differs from its package and is not an ELF');
  const a = elf(current).buildId, b = elf(original).buildId;
  if (!a || !b) throw new Error(name + ' differs from its package and has no GNU build ID');
  if (a !== b) throw new Error(name + ' is a different build than its package (' + a + ' != ' + b + ')');
  return 'restored';
}

const packageName = located => name => located.get(name)?.pkg.replace(/:.*/, '');

// Decide what the TIFF omission removes, from the given ELF view of the tree,
// and prove that no remaining ELF needs any of it. Changes nothing.
export function planOmission(entries, located, elfs, links) {
  if (!elfs.has(TIFF_LOADER)) throw new Error('TIFF loader ' + TIFF_LOADER + ' not found');
  const libraries = exclusiveClosure([TIFF_LOADER], elfs, links);
  const pkgOf = packageName(located);
  for (const name of libraries) {
    if (name !== TIFF_LOADER && !TIFF_STACK.has(pkgOf(name))) {
      throw new Error('TIFF omission would also remove ' + name + ' from ' + pkgOf(name) + '; review it first');
    }
  }
  const removed = new Set(libraries);
  const lost = new Set([...libraries].map(name => located.get(name)?.pkg));
  // Copyright files go with packages that no longer ship anything else.
  const remaining = new Set();
  for (const [name, source] of located) {
    if (!removed.has(name) && !/^usr\/share\/doc\/[^/]+\/copyright$/.test(name)) remaining.add(source.pkg);
  }
  for (const [name, source] of located) if (lost.has(source.pkg) && !remaining.has(source.pkg)) removed.add(name);
  const removedLinks = Object.entries(links).filter(([, target]) => removed.has(target)).map(([name]) => name).sort();
  // Every name a removed library could be loaded by: its file name, its
  // soname and the name of every link to it, which goes with it.
  const gone = new Set();
  for (const name of libraries) {
    gone.add(posix.basename(name));
    if (elfs.get(name)?.soname) gone.add(elfs.get(name).soname);
  }
  for (const name of removedLinks) if (libraries.has(links[name])) gone.add(posix.basename(name));
  for (const [name, info] of elfs) {
    if (removed.has(name)) continue;
    for (const need of info.needed) if (gone.has(need)) throw new Error(name + ' still needs removed ' + need);
  }
  for (const [name, source] of located) {
    if (!removed.has(name) && /^libjbig0(?::|$)/.test(source.pkg)) throw new Error('jbigkit file remains: ' + name);
  }
  if (entries.get(LOADER_CACHE)?.kind !== 'file') throw new Error(LOADER_CACHE + ' must be a regular file');
  return { removed, links: removedLinks, gone: [...gone].sort() };
}

const sameSet = (a, b) => a.size === b.size && [...a].every(item => b.has(item));

export function restoreTree(root, host, { omitTiff = true } = {}) {
  const { entries, problems } = walk(root);
  const report = { files: {}, removed: [], generated: [], own: [], links: {}, omission: null };
  if (problems.length) return { problems, report };

  // Links and cache types first: nothing below reads or writes through a link.
  for (const [name, entry] of entries) {
    if (entry.kind !== 'link') continue;
    try {
      report.links[name] = resolveLink(entries, name);
    } catch (error) {
      problems.push(error.message);
    }
  }
  for (const name of GENERATED) {
    if (entries.has(name) && entries.get(name).kind !== 'file') problems.push(name + ' must be a regular file');
  }
  if (omitTiff && entries.get(LOADER_CACHE)?.kind !== 'file') problems.push(LOADER_CACHE + ' must be a regular file');
  if (problems.length) return { problems, report };

  const located = new Map();
  const current = new Map(); // ELF view of the bundler's tree
  const bundled = {};
  for (const [name, entry] of entries) {
    if (entry.kind !== 'file') continue;
    const bytes = readFileSync(path.join(root, name));
    const binary = isElf(bytes);
    try {
      if (own(name)) {
        report.own.push(name);
        if (binary && !OWN_ELF.has(name)) throw new Error(name + ' is an ELF among the application files and has no review');
      } else if (GENERATED.has(name)) {
        report.generated.push(name);
        if (binary) throw new Error('generated cache ' + name + ' is an ELF');
      } else {
        located.set(name, locate(name, host));
        bundled[name] = sha256(bytes);
      }
      if (binary) current.set(name, elf(bytes));
    } catch (error) {
      problems.push(error.message);
    }
  }
  if (problems.length) return { problems, report };

  // Which files the omission takes out is first decided on the bundler's
  // bytes, so that their packages are never fetched.
  let plan = null;
  if (omitTiff) {
    try {
      plan = planOmission(entries, located, current, report.links);
    } catch (error) {
      return { problems: [error.message], report };
    }
  }

  // Prove every kept member first; write nothing until all of them pass.
  const restore = [];
  const final = new Map(current);
  for (const [name, source] of located) {
    if (plan?.removed.has(name)) continue;
    try {
      const member = host.member(source.pkg, source.listed);
      const installed = host.read(source.real);
      if (!installed.equals(member.bytes)) throw new Error('installed ' + source.real + ' differs from ' + source.pkg);
      const status = sameBuild(readFileSync(path.join(root, name)), member.bytes, name);
      report.files[name] = {
        package: source.pkg, version: member.version, architecture: member.architecture,
        member: source.listed, deb: member.deb, sha256: sha256(member.bytes), bundled: bundled[name], status,
        ...member.origin,
      };
      if (status === 'restored') {
        restore.push([name, member]);
        final.set(name, elf(member.bytes));
      }
    } catch (error) {
      problems.push(error.message);
    }
  }
  if (problems.length) return { problems, report };

  // The shipped files are the package bytes, whose DT_NEEDED may differ from
  // what linuxdeploy left. The omission must come out the same on them.
  let cache = null;
  if (plan) {
    try {
      const gone = new Set(plan.gone);
      for (const [name, info] of final) {
        if (plan.removed.has(name)) continue;
        for (const need of info.needed) if (gone.has(need)) throw new Error(name + ' still needs removed ' + need + ' in its package bytes');
      }
      const again = planOmission(entries, located, final, report.links);
      if (!sameSet(again.removed, plan.removed)) {
        throw new Error('TIFF omission differs on the package bytes: ' + [...again.removed].sort().join(', '));
      }
      cache = dropLoaderBlock(readFileSync(path.join(root, LOADER_CACHE), 'utf8'), posix.basename(TIFF_LOADER));
    } catch (error) {
      return { problems: [error.message], report };
    }
  }

  // Files the omission takes out are still bound to their actual owning
  // package and its signed source, without fetching the package, so the
  // manifest can be reconciled against who really owns them.
  const omitted = {};
  for (const name of plan?.removed ?? []) {
    const source = located.get(name);
    if (!source) continue;
    try {
      const owner = host.binding(source.pkg);
      omitted[name] = {
        package: source.pkg, version: owner.version, architecture: owner.architecture, member: source.listed,
        bundled: bundled[name], ...owner.origin,
      };
    } catch (error) {
      problems.push(error.message);
    }
  }
  if (problems.length) return { problems, report };

  for (const [name, member] of restore) replaceFile(root, name, member.bytes, member.mode);
  if (plan) {
    for (const name of [...plan.removed, ...plan.links]) {
      rmSync(path.join(root, name));
      delete report.links[name];
      const parent = posix.dirname(name);
      if (parent.startsWith('usr/share/doc/') && !readdirSync(path.join(root, parent)).length) rmdirSync(path.join(root, parent));
    }
    replaceFile(root, LOADER_CACHE, Buffer.from(cache), lstatSync(path.join(root, LOADER_CACHE)).mode & 0o777);
    report.removed = [...plan.removed, ...plan.links].sort();
    report.omission = { gone: plan.gone, files: omitted };
  }
  report.own.sort();
  report.generated.sort();
  return { problems: auditTree(root, report), report };
}

// Replace a regular file by renaming a new file over it. The rename acts on
// the directory entry itself and never follows a link.
function replaceFile(root, name, bytes, mode) {
  const file = path.join(root, name);
  assert.ok(lstatSync(file).isFile(), name + ' is no longer a regular file');
  const temporary = file + '.restore';
  writeFileSync(temporary, bytes, { flag: 'wx', mode });
  chmodSync(temporary, mode);
  renameSync(temporary, file);
}

// Check a finished tree against the report: every entry accounted for exactly
// once, links safe and as recorded, package bytes as proved, no unreviewed
// ELF, nothing removed left behind and nothing needing what was removed.
export function auditTree(root, report, { shim = null } = {}) {
  const { entries, problems } = walk(root);
  const owned = new Set(report.own), generated = new Set(report.generated), removed = new Set(report.removed);
  const gone = new Set(report.omission?.gone ?? []);
  const seenLinks = new Set();
  for (const [name, entry] of entries) {
    if (removed.has(name)) problems.push('removed ' + name + ' is still present');
    if (entry.kind === 'link') {
      seenLinks.add(name);
      try {
        const target = resolveLink(entries, name);
        if (report.links[name] !== target) problems.push('link ' + name + ' is not in the report as ' + target);
      } catch (error) {
        problems.push(error.message);
      }
      continue;
    }
    if (entry.kind !== 'file') continue;
    const bytes = readFileSync(path.join(root, name));
    const record = report.files[name];
    const kinds = [record, owned.has(name), generated.has(name), name === shim?.library].filter(Boolean).length;
    if (kinds !== 1) problems.push(name + (kinds ? ' is accounted for more than once' : ' is not accounted for in the report'));
    if (record && sha256(bytes) !== record.sha256) problems.push('package bytes changed ' + name);
    if (name === shim?.library && sha256(bytes) !== shim.sha256) problems.push('redirect library changed');
    if (!isElf(bytes)) continue;
    if (!record && !OWN_ELF.has(name) && name !== shim?.library) problems.push('unreviewed ELF ' + name);
    let info;
    try {
      info = elf(bytes);
    } catch (error) {
      problems.push(name + ': ' + error.message);
      continue;
    }
    if (report.omission) {
      try {
        checkNeeded(name, info);
      } catch (error) {
        problems.push(error.message);
      }
    }
    for (const need of info.needed) if (gone.has(need)) problems.push(name + ' needs removed ' + need);
  }
  for (const name of Object.keys(report.files)) if (entries.get(name)?.kind !== 'file') problems.push('reported ' + name + ' is missing');
  for (const name of [...owned, ...generated]) if (entries.get(name)?.kind !== 'file') problems.push('reported ' + name + ' is missing');
  for (const name of Object.keys(report.links)) if (!seenLinks.has(name)) problems.push('reported link ' + name + ' is missing');
  if (report.omission && entries.get(LOADER_CACHE)?.kind === 'file'
    && readFileSync(path.join(root, LOADER_CACHE), 'utf8').includes(posix.basename(TIFF_LOADER, '.so'))) {
    problems.push(LOADER_CACHE + ' still names the TIFF loader');
  }
  return problems;
}

// ---------------------------------------------------------------------------
// WebKitGTK release builds spawn helpers from the compiled-in PKGLIBEXECDIR
// and load the injected bundle from PKGLIBDIR. With unmodified library bytes
// those are host paths. apcy-webkit-paths.c maps exactly WEBKIT_DIR to the
// same path inside the AppDir and never falls back to the host.

export function buildShim(output, { prefix = WEBKIT_DIR, name = SHIM, cc = 'cc', work }) {
  const source = path.join(work, 'apcy-webkit-paths.c');
  writeFileSync(source, readFileSync(SHIM_SOURCE), { flag: 'wx' });
  execFileSync(cc, [
    '-std=gnu11', '-O2', '-Wall', '-Wextra', '-Werror', '-shared', '-fPIC', '-pthread', '-s',
    '-ffile-prefix-map=' + work + '=.', '-Wl,--build-id=sha1', '-Wl,-soname,' + name, '-Wl,-z,noexecstack',
    '-DPREFIX=' + JSON.stringify(prefix), '-DNAME=' + JSON.stringify(name), '-o', output, source, '-ldl',
  ], { stdio: ['ignore', 'inherit', 'inherit'] });
  const info = elf(readFileSync(output));
  assert.deepEqual(info.needed.filter(item => item !== 'libdl.so.2'), ['libc.so.6'], 'the redirect may link only libc');
  return readFileSync(output);
}

export function installShim(root, { cc = 'cc', patchelf = 'patchelf', work }) {
  const webkit = readFileSync(path.join(root, 'usr/lib/libwebkit2gtk-4.1.so.0'));
  for (const text of [WEBKIT_DIR, WEBKIT_DIR + '/injected-bundle/']) {
    assert.ok(webkit.includes(Buffer.from('\0' + text + '\0', 'latin1')), 'libwebkit2gtk no longer names ' + text);
  }
  for (const helper of WEBKIT_HELPERS) {
    assert.ok(lstatSync(path.join(root, WEBKIT_DIR.slice(1), helper)).isFile(), 'AppDir lacks WebKit helper ' + helper);
  }
  const library = path.join(root, 'usr/lib', SHIM);
  assert.ok(!existsSync(library), SHIM + ' already present');
  const bytes = buildShim(library, { cc, work });
  chmodSync(library, 0o644);
  const native = path.join(root, 'usr/bin/practice-exam');
  assert.ok(lstatSync(native).isFile(), 'usr/bin/practice-exam must be a regular file');
  execFileSync(patchelf, ['--add-needed', SHIM, native]);
  const needed = elf(readFileSync(native)).needed;
  // It must come before libc and GLib in the global lookup scope.
  assert.equal(needed[0], SHIM, 'the redirect must be the first DT_NEEDED entry');
  return { library: 'usr/lib/' + SHIM, sha256: sha256(bytes), native: sha256(readFileSync(native)) };
}

// ---------------------------------------------------------------------------
// AppImage type 2: runtime ELF, then SquashFS at the end of its section headers.

const SIGNED = ['.digest_md5', '.sha256_sig', '.sig_key'];

export function runtimeSections(bytes) {
  const info = elf(bytes);
  const found = Object.fromEntries(SIGNED.map(name => {
    const matches = info.sections.filter(section => section.name === name);
    if (matches.length !== 1) throw new Error('runtime must have one ' + name + ' section');
    return [name, matches[0]];
  }));
  return { offset: info.end, sections: found };
}

// Byte-for-byte port of appimagetool's appimage_type2_digest_md5, including
// its reuse of one 4096-byte buffer: skipped bytes and the tail of the last
// chunk keep whatever the previous chunk left there.
export function appimagetoolDigest(bytes, ranges) {
  const CHUNK = 4096, md5 = createHash('md5'), buffer = Buffer.alloc(CHUNK);
  let position = 0, left = bytes.length, skipNext = 0;
  const read = (into, length) => {
    const count = Math.max(0, Math.min(length, bytes.length - position));
    if (count) bytes.copy(buffer, into, position, position + count); // fread at EOF reads nothing.
    position += length;
  };
  while (left > 0) {
    const current = position;
    let rest = CHUNK;
    if (skipNext > 0) {
      const skip = skipNext % CHUNK === 0 ? CHUNK : skipNext % CHUNK;
      rest -= skip;
      skipNext -= skip;
      position += skip;
    }
    for (const [offset, length] of ranges) {
      const delta = offset - current;
      if (offset && length && delta > 0 && delta < CHUNK) {
        const begin = delta % CHUNK;
        read(0, begin);
        rest -= begin + length;
        if (rest < 0) {
          skipNext = -rest;
          rest = 0;
        }
        position += CHUNK - rest - begin;
      }
    }
    if (rest > 0) read(CHUNK - rest, rest);
    md5.update(buffer);
    left -= CHUNK;
  }
  return md5.digest();
}

export function imageParts(image) {
  const { offset, sections } = runtimeSections(image);
  const ranges = SIGNED.map(name => [sections[name].offset, sections[name].size]);
  const digest = sections['.digest_md5'];
  return { offset, ranges, digest, sections };
}

export function checkDigest(image) {
  const { ranges, digest } = imageParts(image);
  const stored = image.subarray(digest.offset, digest.offset + digest.size);
  const computed = appimagetoolDigest(image, ranges);
  if (!computed.equals(stored)) throw new Error('AppImage digest ' + stored.toString('hex') + ' != ' + computed.toString('hex'));
  return computed.toString('hex');
}

// Keep the reviewed runtime: the prefix with a zero digest must match the pin.
export function runtimePrefix(image, pin) {
  const { offset, sections, digest } = imageParts(image);
  const prefix = Buffer.from(image.subarray(0, offset));
  prefix.fill(0, digest.offset, digest.offset + digest.size);
  for (const name of ['.sha256_sig', '.sig_key']) {
    const { offset: start, size } = sections[name];
    if (prefix.subarray(start, start + size).some(byte => byte !== 0)) throw new Error('signed runtimes are not supported');
  }
  if (pin && (offset !== pin.prefixBytes || sha256(prefix) !== pin.sha256)) {
    throw new Error('runtime prefix ' + offset + ' bytes ' + sha256(prefix) + ' is not the reviewed runtime');
  }
  return prefix;
}

export function assemble(prefix, squashfs) {
  const image = Buffer.concat([prefix, squashfs]);
  const { ranges, digest } = imageParts(image);
  appimagetoolDigest(image, ranges).copy(image, digest.offset);
  return image;
}

// ---------------------------------------------------------------------------
// Host access on the Ubuntu build machine.

export function dpkgHost({ work, debs, index }) {
  const run = (command, args, options = {}) => execFileSync(command, args, { encoding: 'utf8', maxBuffer: 1 << 28, ...options });
  const owners = new Map();
  const info = '/var/lib/dpkg/info';
  for (const list of readdirSync(info).filter(name => name.endsWith('.list')).sort()) {
    const pkg = list.slice(0, -5);
    for (const line of readFileSync(path.join(info, list), 'utf8').split('\n')) {
      if (!line) continue;
      if (!owners.has(line)) owners.set(line, new Set());
      owners.get(line).add(pkg);
    }
  }
  const installed = new Map();
  for (const line of run('dpkg-query', ['-W', '-f=${binary:Package}\\t${Package}\\t${Version}\\t${Architecture}\\n']).split('\n')) {
    if (!line) continue;
    const [spec, name, version, architecture] = line.split('\t');
    installed.set(spec, { spec, name, version, architecture });
    installed.set(name + ':' + architecture, { spec, name, version, architecture });
  }
  const originOf = entry => ({
    suite: entry.suite, component: entry.component, pool: entry.filename,
    source: entry.source, sourceVersion: entry.sourceVersion, dsc: entry.dsc,
  });
  const downloads = path.join(work, 'debs');
  mkdirSync(downloads, { recursive: true });
  const extracted = new Map();
  const unpack = pkg => {
    if (extracted.has(pkg)) return extracted.get(pkg);
    const item = installed.get(pkg);
    if (!item) throw new Error('package ' + pkg + ' is not installed');
    const want = item.name + ':' + item.architecture + '=' + item.version;
    const file = item.name + '_' + item.version.replace(':', '%3a') + '_' + item.architecture + '.deb';
    let deb = debs && existsSync(path.join(debs, file)) ? path.join(debs, file) : path.join(downloads, file);
    if (!existsSync(deb)) run('apt-get', ['download', want], { cwd: downloads, stdio: ['ignore', 'ignore', 'inherit'] });
    if (!lstatSync(deb, { throwIfNoEntry: false })?.isFile()) throw new Error('no regular file ' + file);
    const bytes = readFileSync(deb);
    const debHash = sha256(bytes);
    // Whatever fetched it, the .deb must be listed in a signed Ubuntu index.
    const origin = bindDeb(index, {
      name: item.name, version: item.version, architecture: item.architecture, sha256: debHash, size: bytes.length,
    });
    const copy = path.join(work, 'verified-' + file);
    writeFileSync(copy, bytes, { flag: 'wx' });
    const control = run('dpkg-deb', ['-f', copy, 'Package', 'Version', 'Architecture']);
    assert.equal(control, 'Package: ' + item.name + '\nVersion: ' + item.version + '\nArchitecture: ' + item.architecture + '\n');
    const into = path.join(work, 'members', item.name + '_' + item.architecture);
    mkdirSync(into, { recursive: true });
    run('dpkg-deb', ['-x', copy, into]);
    const result = { into: realpathSync(into), item, deb: file + ' ' + debHash, origin: originOf(origin) };
    extracted.set(pkg, result);
    return result;
  };
  return {
    realpath: file => {
      try {
        return realpathSync(file);
      } catch {
        return null;
      }
    },
    owners: file => [...(owners.get(file) ?? [])],
    read: file => readFileSync(file),
    binding(pkg) {
      const item = installed.get(pkg);
      if (!item) throw new Error('package ' + pkg + ' is not installed');
      const entry = bindPackage(index, { name: item.name, version: item.version, architecture: item.architecture });
      return { version: item.version, architecture: item.architecture, origin: originOf(entry) };
    },
    member(pkg, listed) {
      const { into, item, deb, origin } = unpack(pkg);
      const file = path.join(into, listed);
      const stat = lstatSync(file);
      if (!stat.isFile()) throw new Error(pkg + ' member ' + listed + ' is not a regular file');
      if (!realpathSync(file).startsWith(into + path.sep)) throw new Error(pkg + ' member ' + listed + ' escapes its package');
      return {
        bytes: readFileSync(file), mode: stat.mode & 0o755, version: item.version, architecture: item.architecture, deb, origin,
      };
    },
  };
}

// ---------------------------------------------------------------------------

function compareTrees(left, right) {
  const a = walk(left), b = walk(right);
  const problems = [...a.problems, ...b.problems];
  const names = new Set([...a.entries.keys(), ...b.entries.keys()]);
  for (const name of names) {
    const x = a.entries.get(name), y = b.entries.get(name);
    if (!x || !y || x.kind !== y.kind) problems.push('tree difference ' + name);
    else if (x.kind === 'link' && x.target !== y.target) problems.push('link difference ' + name);
    else if (x.kind === 'file' && (!readFileSync(path.join(left, name)).equals(readFileSync(path.join(right, name)))
      || (x.mode & 0o111) !== (y.mode & 0o111))) problems.push('file difference ' + name);
  }
  return problems;
}

function codename() {
  const release = readFileSync('/etc/os-release', 'utf8');
  const field = key => new RegExp('^' + key + '="?([^"\\n]*)"?$', 'm').exec(release)?.[1];
  assert.equal(field('ID'), 'ubuntu', 'the build host must be Ubuntu');
  const name = field('VERSION_CODENAME');
  assert.match(name ?? '', /^[a-z]+$/, 'missing VERSION_CODENAME');
  return name;
}

// Stage every output beside its destination (work may be another
// filesystem), then link each into place. link() never replaces a file, and a
// failure removes whatever this run already published.
export function publish(outputs) {
  const staged = outputs.map(([file, bytes, mode]) => {
    const temporary = path.join(path.dirname(path.resolve(file)), '.' + path.basename(file) + '.' + process.pid + '.partial');
    writeFileSync(temporary, bytes, { flag: 'wx', mode });
    chmodSync(temporary, mode);
    return [file, temporary];
  });
  const done = [];
  try {
    for (const [file, temporary] of staged) {
      linkSync(temporary, file);
      done.push(file);
    }
  } catch (error) {
    for (const file of done) unlinkSync(file);
    throw error;
  } finally {
    for (const [, temporary] of staged) rmSync(temporary, { force: true });
  }
}

export async function main(argv) {
  const { values } = parseArgs({ args: argv, options: {
    appdir: { type: 'string' }, appimage: { type: 'string' }, output: { type: 'string' },
    report: { type: 'string' }, work: { type: 'string' }, debs: { type: 'string' }, indexes: { type: 'string' },
    'keep-tiff': { type: 'boolean', default: false },
  } });
  for (const key of ['appdir', 'appimage', 'output', 'report', 'work']) assert.ok(values[key], 'missing --' + key);
  assert.ok(!existsSync(values.output) && !existsSync(values.report), 'refusing to replace an existing output');
  const work = path.resolve(values.work);
  mkdirSync(work, { recursive: true });
  assert.equal(readdirSync(work).length, 0, '--work must be empty');
  const input = readFileSync(values.appimage);
  checkDigest(input); // Proves the digest port against the bundler's own image.
  const reviewBytes = readFileSync(new URL('../native-inventory-linux/appimage-review.json', import.meta.url));
  const review = JSON.parse(reviewBytes);
  const omissionBytes = readFileSync(new URL('../native-inventory-linux/appimage-omitted.json', import.meta.url));
  const omissionPins = JSON.parse(omissionBytes);
  const prefix = runtimePrefix(input, review.launcher);

  const root = path.join(work, 'AppDir');
  cpSync(values.appdir, root, { recursive: true, verbatimSymlinks: true, errorOnExist: true, force: false });
  // Both indexes are project files, separate from the Ubuntu package members.
  const reader = readFileSync(new URL('../native-inventory-linux/appimage-common-licenses.txt', import.meta.url));
  for (const [name, expected] of [[MANIFEST, reviewBytes], ['usr/share/doc/practice-exam/COMMON-LICENSES.txt', reader]]) {
    const shipped = path.join(root, name);
    assert.ok(lstatSync(shipped).isFile() && readFileSync(shipped).equals(expected), name + ' must match the checked-in index');
  }
  const index = await loadIndexes({ codename: codename(), cache: values.indexes && path.resolve(values.indexes), work: path.join(work, 'index') });
  const host = dpkgHost({ work, debs: values.debs && path.resolve(values.debs), index });
  const { problems, report } = restoreTree(root, host, { omitTiff: !values['keep-tiff'] });
  const distinct = [...new Set(problems)];
  if (distinct.length) throw new Error(distinct.length + ' problems:\n' + distinct.join('\n'));
  const omitted = report.omission?.files ?? {};
  const mismatches = reconcileManifest(review, report.files, omitted, omissionPins);
  if (mismatches.length) {
    // Machine-readable: what the record would list if it followed the
    // provenance found here. The record itself is not changed.
    const corrections = path.join(work, 'manifest-corrections.json');
    writeFileSync(corrections, JSON.stringify({
      manifest: sha256(reviewBytes), omissionManifest: sha256(omissionBytes), problems: mismatches,
      changes: provenanceManifest(review, report.files, omitted), omittedChanges: omissionChanges(omitted, omissionPins),
      files: report.files, omitted,
    }, null, 2) + '\n', { flag: 'wx' });
    throw new Error('package report disagrees with shipped or omitted pins (see ' + corrections + '):\n' + mismatches.join('\n'));
  }
  report.indexes = index.releases;
  report.shim = installShim(root, { work });

  // Package the AppDir as appimagetool does, then reopen it independently.
  // mksquashfs refuses SOURCE_DATE_EPOCH together with -mkfs-time.
  const withoutEpoch = { ...process.env };
  delete withoutEpoch.SOURCE_DATE_EPOCH;
  const squashfs = path.join(work, 'payload.squashfs');
  execFileSync('mksquashfs', [root, squashfs, '-comp', 'zstd', '-root-owned', '-noappend', '-b', '128K', '-mkfs-time', '0',
    '-no-progress'], { stdio: ['ignore', 'ignore', 'inherit'], env: withoutEpoch });
  const image = assemble(prefix, readFileSync(squashfs));
  const check = path.join(work, 'check');
  const candidate = path.join(work, 'candidate.AppImage');
  writeFileSync(candidate, image, { flag: 'wx', mode: 0o755 });
  execFileSync('unsquashfs', ['-no-progress', '-offset', String(prefix.length), '-d', check, candidate], { stdio: ['ignore', 'ignore', 'inherit'] });
  const differences = [...compareTrees(root, check), ...auditTree(check, report, { shim: report.shim })];
  if (differences.length) throw new Error('repacked image differs:\n' + differences.join('\n'));
  report.digest = checkDigest(image);
  report.runtime = { prefixBytes: prefix.length, sha256: sha256(prefix) };
  report.input = sha256(input);
  report.output = sha256(image);
  publish([[values.output, image, 0o755], [values.report, JSON.stringify(report, null, 2) + '\n', 0o644]]);
  console.log('linux-library-bytes: ' + Object.keys(report.files).length + ' package files identical to their .deb members, '
    + Object.values(report.files).filter(item => item.status === 'restored').length + ' restored, '
    + report.removed.length + ' removed; ' + report.output);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) await main(process.argv.slice(2));
