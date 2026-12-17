// Restore every Ubuntu file in the Tauri AppDir to the exact bytes of its
// archive package, then repack it with the same type 2 runtime. See
// linux-packaging.md. Run on the Ubuntu build host after `tauri build`:
//
//   node scripts/desktop-ci/linux-library-bytes.mjs --appdir <AppDir> \
//     --appimage <built AppImage> --output <new AppImage> --report <json> --work <empty dir>
//
// Nothing is approved here. Every file must be the application's own, a known
// generated cache, or a package member whose bytes are proved against a .deb
// that apt verified. Anything else, any ambiguity and any unsafe link fails
// the run before an output exists.

import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
  chmodSync, cpSync, existsSync, lstatSync, mkdirSync, readdirSync, readFileSync, readlinkSync, rmdirSync,
  realpathSync, renameSync, rmSync, writeFileSync,
} from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';

const posix = path.posix;
export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

// Files the application or its installer supplies. Their review is separate.
const OWN = [
  /^AppRun$/, /^AppRun\.wrapped$/, /^apprun-hooks\/linuxdeploy-plugin-gtk\.sh$/, /^Practice Exam\.png$/,
  /^usr\/bin\/practice-exam$/, /^usr\/lib\/Practice Exam\/[^/]+(?:\/[^/]+)*$/,
  /^usr\/share\/applications\/Practice Exam\.desktop$/, /^usr\/share\/doc\/practice-exam\/[^/]+$/,
  /^usr\/share\/icons\/hicolor\/[^/]+\/apps\/practice-exam\.png$/,
];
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
export const TIFF_LOADER = 'usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-tiff.so';
// The only packages the TIFF omission may take out besides the loader itself.
export const TIFF_STACK = new Set(['libtiff5', 'libjbig0', 'libdeflate0']);
export const LOADER_CACHE = 'usr/lib/gdk-pixbuf-2.0/2.10.0/loaders.cache';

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

// Remove `start` and every library it alone brings in. Libraries are found by
// their DT_NEEDED name directly under usr/lib, which is how linuxdeploy lays
// them out. A library any other ELF still needs stays.
export function exclusiveClosure(start, elfs) {
  const removed = new Set(start);
  for (let changed = true; changed;) {
    changed = false;
    const wanted = new Set();
    for (const [name, info] of elfs) if (!removed.has(name)) for (const need of info.needed) wanted.add(need);
    for (const name of removed) {
      for (const need of elfs.get(name)?.needed ?? []) {
        const file = 'usr/lib/' + need;
        if (elfs.has(file) && !removed.has(file) && !wanted.has(need)) {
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
//   member(pkg, listed) -> { bytes, mode, version, architecture, deb } from an apt-verified .deb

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

export function restoreTree(root, host, { omitTiff = true } = {}) {
  const { entries, problems } = walk(root);
  const report = { files: {}, removed: [], generated: [], own: [], links: {} };
  const located = new Map();
  for (const [name, entry] of entries) {
    if (entry.kind !== 'file') continue;
    if (own(name)) report.own.push(name);
    else if (GENERATED.has(name)) report.generated.push(name);
    else {
      try {
        located.set(name, locate(name, host));
      } catch (error) {
        problems.push(error.message);
      }
    }
  }
  if (problems.length) return { problems, report };

  if (omitTiff) {
    try {
      omitTiffLoader(root, entries, located, report);
    } catch (error) {
      problems.push(error.message);
      return { problems, report };
    }
  }

  // Prove every member first; write nothing until all of them pass.
  const restore = [];
  for (const [name, source] of located) {
    try {
      const member = host.member(source.pkg, source.listed);
      const installed = host.read(source.real);
      if (!installed.equals(member.bytes)) throw new Error('installed ' + source.real + ' differs from ' + source.pkg);
      const status = sameBuild(readFileSync(path.join(root, name)), member.bytes, name);
      report.files[name] = {
        package: source.pkg, version: member.version, architecture: member.architecture,
        member: source.listed, deb: member.deb, sha256: sha256(member.bytes), status,
      };
      if (status === 'restored') restore.push([name, member]);
    } catch (error) {
      problems.push(error.message);
    }
  }
  for (const [name, entry] of entries) {
    if (entry.kind !== 'link') continue;
    try {
      report.links[name] = resolveLink(entries, name);
    } catch (error) {
      problems.push(error.message);
    }
  }
  if (problems.length) return { problems, report };
  for (const [name, member] of restore) replaceFile(root, name, member.bytes, member.mode);
  return { problems, report };
}

function replaceFile(root, name, bytes, mode) {
  const file = path.join(root, name);
  assert.ok(lstatSync(file).isFile(), name + ' is no longer a regular file');
  const temporary = file + '.restore';
  writeFileSync(temporary, bytes, { flag: 'wx', mode });
  chmodSync(temporary, mode);
  renameSync(temporary, file);
}

function omitTiffLoader(root, entries, located, report) {
  const elfs = new Map();
  for (const [name, entry] of entries) {
    if (entry.kind !== 'file') continue;
    const bytes = readFileSync(path.join(root, name));
    if (isElf(bytes)) elfs.set(name, elf(bytes));
  }
  if (!elfs.has(TIFF_LOADER)) throw new Error('TIFF loader ' + TIFF_LOADER + ' not found');
  const removed = exclusiveClosure([TIFF_LOADER], elfs);
  const packageName = name => located.get(name)?.pkg.replace(/:.*/, '');
  for (const name of removed) {
    if (name !== TIFF_LOADER && !TIFF_STACK.has(packageName(name))) {
      throw new Error('TIFF omission would also remove ' + name + ' from ' + packageName(name) + '; review it first');
    }
  }
  const lost = new Set([...removed].map(name => located.get(name)?.pkg));
  // Copyright files go with packages that no longer ship anything else.
  const remaining = new Set();
  for (const [name, source] of located) {
    if (!removed.has(name) && !/^usr\/share\/doc\/[^/]+\/copyright$/.test(name)) remaining.add(source.pkg);
  }
  for (const [name, source] of located) {
    if (lost.has(source.pkg) && !remaining.has(source.pkg)) removed.add(name);
  }
  const links = [];
  for (const [name, entry] of entries) {
    if (entry.kind !== 'link') continue;
    try {
      if (removed.has(resolveLink(entries, name))) links.push(name);
    } catch {
      // Reported with every other link later.
    }
  }
  const cache = path.join(root, LOADER_CACHE);
  const text = dropLoaderBlock(readFileSync(cache, 'utf8'), posix.basename(TIFF_LOADER));
  // Check the result before deleting anything.
  const gone = new Set([...removed].map(name => posix.basename(name)));
  for (const [name, info] of elfs) {
    if (removed.has(name)) continue;
    for (const need of info.needed) if (gone.has(need)) throw new Error(name + ' still needs removed ' + need);
  }
  for (const [name, source] of located) {
    if (!removed.has(name) && /^libjbig0(?::|$)/.test(source.pkg)) throw new Error('jbigkit file remains: ' + name);
  }
  for (const name of [...removed, ...links]) {
    rmSync(path.join(root, name));
    entries.delete(name);
    located.delete(name);
    const parent = posix.dirname(name);
    if (parent.startsWith('usr/share/doc/') && !readdirSync(path.join(root, parent)).length) {
      rmdirSync(path.join(root, parent));
      entries.delete(parent);
    }
  }
  writeFileSync(cache, text);
  report.removed = [...removed, ...links].sort();
}

// ---------------------------------------------------------------------------
// WebKitGTK release builds spawn helpers from the compiled-in PKGLIBEXECDIR
// and load the injected bundle from PKGLIBDIR. With unmodified library bytes
// those are host paths. This loader-level redirect maps exactly WEBKIT_DIR to
// the same path inside the AppDir, never falls back to the host, and passes
// itself only to the helpers it redirected.

export const shimSource = `// Generated by linux-library-bytes.mjs. MIT, part of this application.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <limits.h>
#include <spawn.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const char prefix[] = PREFIX "/";
static const char preload[] = "LD_PRELOAD=" NAME;
static char root[PATH_MAX];
static size_t rootLength;

__attribute__((constructor)) static void init(void) {
  Dl_info info;
  char self[PATH_MAX];
  static const char tail[] = "/usr/lib/" NAME;
  if (!dladdr((void *) init, &info) || !info.dli_fname || !realpath(info.dli_fname, self)) return;
  size_t length = strlen(self);
  if (length <= sizeof tail - 1 || strcmp(self + length - (sizeof tail - 1), tail)) return;
  rootLength = length - (sizeof tail - 1);
  memcpy(root, self, rootLength);
}

/* 0: another path; 1: rewritten; -1: a helper path this AppDir cannot provide. */
static int map(const char *path, char *out) {
  if (!path || strncmp(path, prefix, sizeof prefix - 1)) return 0;
  size_t length = strlen(path);
  if (!rootLength || strstr(path, "/../") || rootLength + length >= PATH_MAX) return -1;
  memcpy(out, root, rootLength);
  memcpy(out + rootLength, path, length + 1);
  return access(out, F_OK) == 0 ? 1 : -1;
}

/* The helper finds this library by name through the AppDir library path. */
static int withPreload(char *const envp[], char **out, size_t room) {
  size_t used = 0;
  out[used++] = (char *) preload;
  for (; envp && *envp; envp++) {
    if (!strncmp(*envp, "LD_PRELOAD=", 11)) continue;
    if (used + 1 >= room) return -1;
    out[used++] = *envp;
  }
  out[used] = NULL;
  return 0;
}

#define NEXT(name) static __typeof__(name) *next; if (!next) next = (__typeof__(name) *) dlsym(RTLD_NEXT, #name)
#define ROOM 4096
extern char **environ;

int execve(const char *path, char *const argv[], char *const envp[]) {
  NEXT(execve);
  char buffer[PATH_MAX];
  int r = map(path, buffer);
  if (r < 0) { errno = ENOENT; return -1; }
  if (!r) return next(path, argv, envp);
  char *env[ROOM];
  if (withPreload(envp, env, ROOM)) { errno = E2BIG; return -1; }
  return next(buffer, argv, env);
}

int execv(const char *path, char *const argv[]) { return execve(path, argv, environ); }

int posix_spawn(pid_t *pid, const char *path, const posix_spawn_file_actions_t *actions,
                const posix_spawnattr_t *attr, char *const argv[], char *const envp[]) {
  NEXT(posix_spawn);
  char buffer[PATH_MAX];
  int r = map(path, buffer);
  if (r < 0) return ENOENT;
  if (!r) return next(pid, path, actions, attr, argv, envp);
  char *env[ROOM];
  if (withPreload(envp, env, ROOM)) return E2BIG;
  return next(pid, buffer, actions, attr, argv, env);
}

int posix_spawnp(pid_t *pid, const char *path, const posix_spawn_file_actions_t *actions,
                 const posix_spawnattr_t *attr, char *const argv[], char *const envp[]) {
  if (path[0] == '/') return posix_spawn(pid, path, actions, attr, argv, envp);
  NEXT(posix_spawnp);
  return next(pid, path, actions, attr, argv, envp);
}

void *dlopen(const char *path, int flags) {
  NEXT(dlopen);
  char buffer[PATH_MAX];
  int r = map(path, buffer);
  if (r < 0) return NULL;
  return next(r ? buffer : path, flags);
}
`;

export function buildShim(output, { prefix = WEBKIT_DIR, name = SHIM, cc = 'cc', work }) {
  const source = path.join(work, 'apcy-webkit-paths.c');
  writeFileSync(source, shimSource, { flag: 'wx' });
  execFileSync(cc, [
    '-std=gnu11', '-O2', '-Wall', '-Wextra', '-Werror', '-shared', '-fPIC', '-s',
    '-ffile-prefix-map=' + work + '=.', '-Wl,--build-id=sha1', '-Wl,-soname,' + name,
    '-DPREFIX=' + JSON.stringify(prefix), '-DNAME=' + JSON.stringify(name), '-o', output, source, '-ldl',
  ], { stdio: ['ignore', 'inherit', 'inherit'] });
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

export function dpkgHost({ work, debs }) {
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
    if (!existsSync(deb)) throw new Error('apt did not download ' + file);
    deb = realpathSync(deb);
    // apt checked the file against the signed index; confirm it here too.
    const digests = new Set();
    for (const record of run('apt-cache', ['show', want]).split(/\n\n+/)) {
      const field = key => new RegExp('^' + key + ': (.+)$', 'm').exec(record)?.[1];
      if (field('Package') === item.name && field('Version') === item.version && field('Architecture') === item.architecture) {
        if (field('SHA256')) digests.add(field('SHA256'));
      }
    }
    const debHash = sha256(readFileSync(deb));
    if (!digests.has(debHash)) throw new Error(file + ' SHA-256 ' + debHash + ' is not in the apt index');
    const control = run('dpkg-deb', ['-f', deb, 'Package', 'Version', 'Architecture']);
    assert.equal(control, 'Package: ' + item.name + '\nVersion: ' + item.version + '\nArchitecture: ' + item.architecture + '\n');
    const into = path.join(work, 'members', item.name + '_' + item.architecture);
    mkdirSync(into, { recursive: true });
    run('dpkg-deb', ['-x', deb, into]);
    const result = { into: realpathSync(into), item, deb: file + ' ' + debHash };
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
    member(pkg, listed) {
      const { into, item, deb } = unpack(pkg);
      const file = path.join(into, listed);
      const stat = lstatSync(file);
      if (!stat.isFile()) throw new Error(pkg + ' member ' + listed + ' is not a regular file');
      if (!realpathSync(file).startsWith(into + path.sep)) throw new Error(pkg + ' member ' + listed + ' escapes its package');
      return { bytes: readFileSync(file), mode: stat.mode & 0o755, version: item.version, architecture: item.architecture, deb };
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

export function main(argv) {
  const { values } = parseArgs({ args: argv, options: {
    appdir: { type: 'string' }, appimage: { type: 'string' }, output: { type: 'string' },
    report: { type: 'string' }, work: { type: 'string' }, debs: { type: 'string' },
    'keep-tiff': { type: 'boolean', default: false },
  } });
  for (const key of ['appdir', 'appimage', 'output', 'report', 'work']) assert.ok(values[key], 'missing --' + key);
  assert.ok(!existsSync(values.output) && !existsSync(values.report), 'refusing to replace an existing output');
  const work = path.resolve(values.work);
  mkdirSync(work, { recursive: true });
  assert.equal(readdirSync(work).length, 0, '--work must be empty');
  const input = readFileSync(values.appimage);
  checkDigest(input); // Proves the digest port against the bundler's own image.
  const review = JSON.parse(readFileSync(new URL('../native-inventory-linux/appimage-review.json', import.meta.url)));
  const prefix = runtimePrefix(input, review.launcher);

  const root = path.join(work, 'AppDir');
  cpSync(values.appdir, root, { recursive: true, verbatimSymlinks: true, errorOnExist: true, force: false });
  const host = dpkgHost({ work, debs: values.debs && path.resolve(values.debs) });
  const { problems, report } = restoreTree(root, host, { omitTiff: !values['keep-tiff'] });
  if (problems.length) throw new Error(problems.length + ' problems:\n' + problems.join('\n'));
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
  const differences = compareTrees(root, check);
  for (const [name, record] of Object.entries(report.files)) {
    if (sha256(readFileSync(path.join(check, name))) !== record.sha256) differences.push('package bytes changed ' + name);
  }
  if (differences.length) throw new Error('repacked image differs:\n' + differences.join('\n'));
  report.digest = checkDigest(image);
  report.runtime = { prefixBytes: prefix.length, sha256: sha256(prefix) };
  report.input = sha256(input);
  report.output = sha256(image);
  writeFileSync(values.report, JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
  renameSync(candidate, values.output);
  console.log('linux-library-bytes: ' + Object.keys(report.files).length + ' package files identical to their .deb members, '
    + Object.values(report.files).filter(item => item.status === 'restored').length + ' restored, '
    + report.removed.length + ' removed; ' + report.output);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) main(process.argv.slice(2));
