import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
  chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import {
  appimagetoolDigest, assemble, buildShim, checkDigest, dropLoaderBlock, elf, exclusiveClosure, imageParts,
  LOADER_CACHE, resolveLink, restoreTree, runtimePrefix, sha256, SHIM, TIFF_LOADER, walk,
} from './linux-library-bytes.mjs';

// A minimal ELF64 with a dynamic section, a GNU build ID and optional extra
// PROGBITS sections. `pad` changes bytes without changing the build.
function makeElf({ buildId = 'ab'.repeat(20), needed = [], extra = [], pad = 0 } = {}) {
  const dynstr = Buffer.from('\0' + needed.map(name => name + '\0').join(''));
  const dynamic = Buffer.alloc((needed.length + 1) * 16);
  let at = 1;
  needed.forEach((name, i) => {
    dynamic.writeBigInt64LE(1n, i * 16);
    dynamic.writeBigUInt64LE(BigInt(at), i * 16 + 8);
    at += name.length + 1;
  });
  const id = buildId ? Buffer.from(buildId, 'hex') : null;
  const note = id ? Buffer.alloc(16 + id.length) : null;
  if (note) {
    note.writeUInt32LE(4, 0);
    note.writeUInt32LE(id.length, 4);
    note.writeUInt32LE(3, 8);
    note.write('GNU\0', 12, 'latin1');
    id.copy(note, 16);
  }
  const sections = [
    { name: '.dynstr', type: 3, data: dynstr },
    { name: '.dynamic', type: 6, data: dynamic, link: 1 },
    ...(note ? [{ name: '.note.gnu.build-id', type: 7, data: note }] : []),
    ...extra.map(([name, size]) => ({ name, type: 1, data: Buffer.alloc(size) })),
    { name: '.pad', type: 1, data: Buffer.alloc(pad, 0x5a) },
  ];
  const shstrtab = Buffer.from('\0' + sections.map(item => item.name + '\0').join('') + '.shstrtab\0');
  sections.push({ name: '.shstrtab', type: 3, data: shstrtab });
  const header = Buffer.alloc(64);
  header.writeUInt32BE(0x7f454c46, 0);
  header[4] = 2;
  header[5] = 1;
  header[6] = 1;
  const parts = [header];
  let offset = 64;
  for (const item of sections) {
    item.offset = offset;
    parts.push(item.data);
    offset += item.data.length;
  }
  const table = Buffer.alloc((sections.length + 1) * 64);
  let nameAt = 1;
  sections.forEach((item, i) => {
    const row = (i + 1) * 64;
    table.writeUInt32LE(nameAt, row);
    nameAt += item.name.length + 1;
    table.writeUInt32LE(item.type, row + 4);
    table.writeBigUInt64LE(BigInt(item.offset), row + 0x18);
    table.writeBigUInt64LE(BigInt(item.data.length), row + 0x20);
    table.writeUInt32LE(item.link ?? 0, row + 0x28);
  });
  header.writeBigUInt64LE(BigInt(offset), 0x28);
  header.writeUInt16LE(64, 0x3a);
  header.writeUInt16LE(sections.length + 1, 0x3c);
  header.writeUInt16LE(sections.length, 0x3e);
  return Buffer.concat([...parts, table]);
}

function scratch(t) {
  const dir = mkdtempSync(join(tmpdir(), 'linux-bytes-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return dir;
}

function put(root, name, bytes) {
  mkdirSync(dirname(join(root, name)), { recursive: true });
  writeFileSync(join(root, name), bytes);
}

// A package database in memory: AppDir name -> package, member bytes and
// optionally a different installed copy or extra owners.
function fakeHost(packages) {
  const byPath = new Map();
  for (const [pkg, files] of Object.entries(packages)) {
    for (const [listed, bytes] of Object.entries(files)) {
      if (!byPath.has(listed)) byPath.set(listed, []);
      byPath.get(listed).push({ pkg, bytes });
    }
  }
  return {
    installed: new Map(),
    downloads: [],
    realpath: file => (byPath.has(file) ? file : null),
    owners: file => (byPath.get(file) ?? []).map(item => item.pkg),
    read(file) {
      return this.installed.get(file) ?? byPath.get(file)[0].bytes;
    },
    member(pkg, listed) {
      this.downloads.push(pkg);
      const item = byPath.get(listed).find(entry => entry.pkg === pkg);
      return { bytes: item.bytes, mode: 0o644, version: '1', architecture: 'amd64', deb: pkg + '.deb' };
    },
  };
}

const lib = '/usr/lib/x86_64-linux-gnu/';
const original = makeElf({ needed: ['libc.so.6'] });
const rewritten = makeElf({ needed: ['libc.so.6'], pad: 64 }); // Same build, new layout.
const doc = Buffer.from('Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/\n');

function goodTree(root) {
  put(root, 'AppRun', '#!/bin/sh\n');
  put(root, 'usr/lib/libgood.so.1', rewritten);
  put(root, 'usr/share/doc/libgood1/copyright', doc);
  put(root, LOADER_CACHE, '"libpixbufloader-png.so"\n"png" 1 "gdk-pixbuf" "PNG" "LGPL"\n');
  symlinkSync('libgood.so.1', join(root, 'usr/lib/libgood.so'));
  return fakeHost({ libgood1: { [lib + 'libgood.so.1']: original, '/usr/share/doc/libgood1/copyright': doc } });
}

test('ELF reading finds DT_NEEDED, the GNU build ID and sections and rejects other files', () => {
  const info = elf(makeElf({ needed: ['libtiff.so.5', 'libc.so.6'], extra: [['.digest_md5', 16]] }));
  assert.deepEqual(info.needed, ['libtiff.so.5', 'libc.so.6']);
  assert.equal(info.buildId, 'ab'.repeat(20));
  assert.equal(info.sections.find(item => item.name === '.digest_md5').size, 16);
  assert.equal(elf(makeElf({ buildId: null })).buildId, null);
  assert.throws(() => elf(Buffer.from('#!/bin/sh\n')), /not a 64-bit/);
  const truncated = makeElf();
  assert.throws(() => elf(truncated.subarray(0, truncated.length - 10)), /truncated/);
});

test('a rewritten library is restored to its package member and everything else is accounted for', t => {
  const root = scratch(t);
  const host = goodTree(root);
  const { problems, report } = restoreTree(root, host, { omitTiff: false });
  assert.deepEqual(problems, []);
  assert.ok(readFileSync(join(root, 'usr/lib/libgood.so.1')).equals(original));
  assert.equal(report.files['usr/lib/libgood.so.1'].status, 'restored');
  assert.equal(report.files['usr/lib/libgood.so.1'].sha256, sha256(original));
  assert.equal(report.files['usr/share/doc/libgood1/copyright'].status, 'unchanged');
  assert.deepEqual(report.own, ['AppRun']);
  assert.deepEqual(report.generated, [LOADER_CACHE]);
  assert.deepEqual(report.links, { 'usr/lib/libgood.so': 'usr/lib/libgood.so.1' });
  assert.ok(!existsSync(join(root, 'usr/lib/libgood.so.1.restore')));
});

test('unknown, ambiguous and mismatched files fail closed without writing anything', async t => {
  const cases = {
    'no installed package provides usr/lib/mystery.so': (root, host) => {
      put(root, 'usr/lib/mystery.so', rewritten);
      return host;
    },
    'ambiguous package source for usr/lib/libgood.so.1': () => fakeHost({
      libgood1: { [lib + 'libgood.so.1']: original, '/usr/share/doc/libgood1/copyright': doc },
      impostor: { [lib + 'libgood.so.1']: original },
    }),
    'is a different build than its package': (root, host) => {
      put(root, 'usr/lib/libgood.so.1', makeElf({ buildId: 'cd'.repeat(20), needed: ['libc.so.6'] }));
      return host;
    },
    'has no GNU build ID': () => fakeHost({
      libgood1: { [lib + 'libgood.so.1']: makeElf({ buildId: null }), '/usr/share/doc/libgood1/copyright': doc },
    }),
    'copyright differs from its package and is not an ELF': (root, host) => {
      put(root, 'usr/share/doc/libgood1/copyright', 'edited\n');
      return host;
    },
    ['installed ' + lib + 'libgood.so.1 differs from libgood1']: (root, host) => {
      host.installed.set(lib + 'libgood.so.1', makeElf({ needed: ['libc.so.6'], pad: 8 }));
      return host;
    },
    'absolute link usr/lib/host.so -> /usr/lib/x86_64-linux-gnu/libgood.so.1': (root, host) => {
      symlinkSync(lib + 'libgood.so.1', join(root, 'usr/lib/host.so'));
      return host;
    },
    'link escapes the AppDir usr/lib/up.so': (root, host) => {
      symlinkSync('../../../outside.so', join(root, 'usr/lib/up.so'));
      return host;
    },
    'dangling link usr/lib/gone.so': (root, host) => {
      symlinkSync('missing.so.1', join(root, 'usr/lib/gone.so'));
      return host;
    },
    'link to a directory usr/lib/dir': (root, host) => {
      symlinkSync('../share', join(root, 'usr/lib/dir'));
      return host;
    },
    'unsafe filename': (root, host) => {
      put(root, 'usr/lib/bad\nname.so', 'x');
      return host;
    },
  };
  for (const [message, setup] of Object.entries(cases)) {
    await t.test(message, t => {
      const root = scratch(t);
      const host = setup(root, goodTree(root));
      const before = readFileSync(join(root, 'usr/lib/libgood.so.1'));
      const { problems } = restoreTree(root, host, { omitTiff: false });
      assert.ok(problems.some(problem => problem.includes(message)), problems.join('\n'));
      assert.ok(readFileSync(join(root, 'usr/lib/libgood.so.1')).equals(before), 'nothing may be restored after a problem');
    });
  }
});

test('links resolve only inside the tree, through real directories, without long chains', () => {
  const entries = new Map([
    ['a', { kind: 'link', target: 'b' }], ['b', { kind: 'link', target: 'usr/file' }],
    ['usr', { kind: 'dir' }], ['usr/file', { kind: 'file' }],
    ['loop', { kind: 'link', target: 'loop' }], ['viaLink', { kind: 'link', target: 'a/x' }],
  ]);
  assert.equal(resolveLink(entries, 'a'), 'usr/file');
  assert.throws(() => resolveLink(entries, 'loop'), /too long/);
  assert.throws(() => resolveLink(entries, 'viaLink'), /through a non-directory|dangling/);
});

function tiffTree(root, { extraJbigUser = false, onlyLoaderNeedsGdk = false } = {}) {
  const loader = makeElf({ needed: ['libtiff.so.5', 'libgdk_pixbuf-2.0.so.0'], buildId: '01'.repeat(20) });
  const png = makeElf({ needed: onlyLoaderNeedsGdk ? [] : ['libgdk_pixbuf-2.0.so.0'], buildId: '06'.repeat(20) });
  const tiff = makeElf({ needed: ['libjbig.so.0', 'libjpeg.so.8'], buildId: '02'.repeat(20) });
  const jbig = makeElf({ buildId: '03'.repeat(20) });
  const jpeg = makeElf({ buildId: '04'.repeat(20) });
  const gdk = makeElf({ needed: ['libjpeg.so.8', ...(extraJbigUser ? ['libjbig.so.0'] : [])], buildId: '05'.repeat(20) });
  const files = {
    [TIFF_LOADER]: ['libgdk-pixbuf-2.0-0', lib + 'gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-tiff.so', loader],
    [TIFF_LOADER.replace('tiff', 'png')]: ['libgdk-pixbuf-2.0-0', lib + 'gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-png.so', png],
    'usr/lib/libtiff.so.5': ['libtiff5', lib + 'libtiff.so.5.7.0', tiff],
    'usr/lib/libjbig.so.0': ['libjbig0', lib + 'libjbig.so.0', jbig],
    'usr/lib/libjpeg.so.8': ['libjpeg8', lib + 'libjpeg.so.8.2.2', jpeg],
    'usr/lib/libgdk_pixbuf-2.0.so.0': ['libgdk-pixbuf-2.0-0', lib + 'libgdk_pixbuf-2.0.so.0.4200.8', gdk],
    'usr/share/doc/libtiff5/copyright': ['libtiff5', '/usr/share/doc/libtiff5/copyright', doc],
    'usr/share/doc/libjbig0/copyright': ['libjbig0', '/usr/share/doc/libjbig0/copyright', doc],
    'usr/share/doc/libjpeg8/copyright': ['libjpeg8', '/usr/share/doc/libjpeg8/copyright', doc],
  };
  const packages = {};
  for (const [name, [pkg, listed, bytes]] of Object.entries(files)) {
    put(root, name, bytes);
    (packages[pkg] ??= {})[listed] = bytes;
  }
  symlinkSync('gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-tiff.so', join(root, 'usr/lib/libpixbufloader-tiff.so'));
  put(root, LOADER_CACHE, '# header\n\n"libpixbufloader-tiff.so"\n"tiff" 5 "gdk-pixbuf" "TIFF" "LGPL"\n\n'
    + '"libpixbufloader-png.so"\n"png" 5 "gdk-pixbuf" "PNG" "LGPL"\n');
  // The host maps flattened names through their real paths.
  const host = fakeHost(packages);
  const real = {
    [lib + 'libtiff.so.5']: lib + 'libtiff.so.5.7.0', [lib + 'libjpeg.so.8']: lib + 'libjpeg.so.8.2.2',
    [lib + 'libgdk_pixbuf-2.0.so.0']: lib + 'libgdk_pixbuf-2.0.so.0.4200.8',
  };
  const realpath = host.realpath;
  host.realpath = file => realpath(real[file] ?? file);
  return host;
}

test('omitting the TIFF loader removes libtiff, jbigkit and their notices and keeps shared libraries', t => {
  const root = scratch(t);
  const host = tiffTree(root);
  const { problems, report } = restoreTree(root, host);
  assert.deepEqual(problems, []);
  assert.deepEqual(report.removed, [
    TIFF_LOADER, 'usr/lib/libjbig.so.0', 'usr/lib/libpixbufloader-tiff.so', 'usr/lib/libtiff.so.5',
    'usr/share/doc/libjbig0/copyright', 'usr/share/doc/libtiff5/copyright',
  ]);
  const { entries } = walk(root);
  assert.ok(entries.has('usr/lib/libjpeg.so.8') && entries.has('usr/share/doc/libjpeg8/copyright'));
  assert.ok(!entries.has('usr/share/doc/libjbig0'), 'empty notice directories go too');
  assert.ok(!host.downloads.includes('libjbig0') && !host.downloads.includes('libtiff5'), 'no jbigkit package is fetched');
  const cache = readFileSync(join(root, LOADER_CACHE), 'utf8');
  assert.ok(!cache.includes('tiff') && cache.includes('"libpixbufloader-png.so"'));
});

test('jbigkit still reachable from another library fails the omission', t => {
  const root = scratch(t);
  const { problems } = restoreTree(root, tiffTree(root, { extraJbigUser: true }));
  assert.ok(problems.some(problem => problem.includes('jbigkit file remains')), problems.join('\n'));
  assert.ok(existsSync(join(root, TIFF_LOADER)), 'a failed omission must not delete files');
});

test('the omission refuses to take out anything beyond the reviewed TIFF stack', t => {
  const root = scratch(t);
  const { problems } = restoreTree(root, tiffTree(root, { onlyLoaderNeedsGdk: true }));
  assert.ok(problems.some(problem => problem.includes('would also remove usr/lib/libgdk_pixbuf-2.0.so.0')), problems.join('\n'));
  assert.ok(existsSync(join(root, TIFF_LOADER)));
});

test('closure and cache editing fail on unexpected shapes', () => {
  const elfs = new Map([
    ['a', { needed: ['libx.so'] }], ['usr/lib/libx.so', { needed: ['liby.so'] }],
    ['usr/lib/liby.so', { needed: [] }], ['other', { needed: ['liby.so'] }],
  ]);
  assert.deepEqual([...exclusiveClosure(['a'], elfs)].sort(), ['a', 'usr/lib/libx.so']);
  assert.throws(() => dropLoaderBlock('"libpixbufloader-png.so"\n', 'libpixbufloader-tiff.so'), /found 0/);
  const twice = '"libpixbufloader-tiff.so"\n"a"\n\n"libpixbufloader-tiff.so"\n"b"\n';
  assert.throws(() => dropLoaderBlock(twice, 'libpixbufloader-tiff.so'), /found 2/);
  assert.throws(() => dropLoaderBlock('"libpixbufloader-tiff.so"\n"a"\n\n"x"\n# libpixbufloader-tiff\n', 'libpixbufloader-tiff.so'),
    /still mentions/);
});

function runtime() {
  return makeElf({ extra: [['.digest_md5', 16], ['.upd_info', 1024], ['.sha256_sig', 1024], ['.sig_key', 8192]] });
}

test('the appimagetool digest port embeds a self-consistent digest that covers everything else', () => {
  const plain = Buffer.alloc(8192, 7);
  assert.ok(appimagetoolDigest(plain, []).equals(createHash('md5').update(plain).digest()));
  const prefix = runtime();
  const payload = Buffer.from('hsqs' + 'x'.repeat(10_000));
  const image = assemble(prefix, payload);
  const { digest, offset } = imageParts(image);
  assert.equal(offset, prefix.length);
  checkDigest(image);
  const stored = image.subarray(digest.offset, digest.offset + 16);
  assert.ok(stored.some(byte => byte !== 0));
  // Rewriting the digest field alone cannot change the computation.
  const zeroed = Buffer.from(image);
  zeroed.fill(0, digest.offset, digest.offset + 16);
  assert.ok(appimagetoolDigest(zeroed, imageParts(zeroed).ranges).equals(stored));
  const tampered = Buffer.from(image);
  tampered[tampered.length - 100] ^= 1;
  assert.throws(() => checkDigest(tampered), /AppImage digest/);
});

test('only the pinned, unsigned runtime prefix is reused', () => {
  const prefix = runtime();
  const image = assemble(prefix, Buffer.from('payload'));
  const reused = runtimePrefix(image, { prefixBytes: prefix.length, sha256: sha256(prefix) });
  assert.ok(reused.equals(prefix));
  assert.throws(() => runtimePrefix(image, { prefixBytes: prefix.length, sha256: '0'.repeat(64) }), /not the reviewed runtime/);
  const signed = Buffer.from(image);
  const { sections } = imageParts(signed);
  signed[sections['.sha256_sig'].offset] = 1;
  assert.throws(() => runtimePrefix(signed, null), /signed runtimes/);
});

const compiler = process.platform === 'linux' && spawnSync('cc', ['--version']).status === 0;

test('the WebKit redirect uses only the AppDir copy, passes itself to helpers and never falls back', {
  skip: !compiler && 'needs a C compiler on Linux',
}, t => {
  const base = scratch(t);
  const prefix = join(base, 'host', 'webkit2gtk-4.1');
  const root = join(base, 'app dir');
  const script = label => '#!/bin/sh\necho "' + label + ' $LD_PRELOAD"\n';
  for (const [dir, label] of [[prefix, 'host'], [join(root, prefix), 'appdir']]) {
    put(dir, 'helper', script(label));
    chmodSync(join(dir, 'helper'), 0o755);
  }
  put(prefix + '-other', 'helper', script('sibling'));
  chmodSync(join(prefix + '-other', 'helper'), 0o755);
  mkdirSync(join(root, 'usr/lib'), { recursive: true });
  const work = join(base, 'work');
  mkdirSync(work);
  buildShim(join(root, 'usr/lib', SHIM), { prefix, work });
  const run = target => spawnSync('/bin/sh', ['-c', 'exec "$0"', target], {
    encoding: 'utf8',
    // By name, as in the helpers: the AppDir path contains a space.
    env: { PATH: '/usr/bin:/bin', LD_PRELOAD: SHIM, LD_LIBRARY_PATH: join(root, 'usr/lib') },
  });
  assert.equal(run(join(prefix, 'helper')).stdout, 'appdir ' + SHIM + '\n');
  assert.equal(run(join(prefix + '-other', 'helper')).stdout.split(' ')[0], 'sibling');
  rmSync(join(root, prefix, 'helper'));
  const missing = run(join(prefix, 'helper'));
  assert.notEqual(missing.status, 0);
  assert.equal(missing.stdout, '', 'the host helper must not run');
  assert.equal(execFileSync('readelf', ['-d', join(root, 'usr/lib', SHIM)], { encoding: 'utf8' }).includes(SHIM), true);
});
