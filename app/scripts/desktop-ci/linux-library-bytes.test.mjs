import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import {
  chmodSync, cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import {
  appimagetoolDigest, assemble, auditTree, buildShim, checkDigest, dropLoaderBlock, elf, exclusiveClosure, imageParts,
  LOADER_CACHE, publish, resolveLink, restoreTree, runtimePrefix, sha256, SHIM, TIFF_LOADER, walk,
} from './linux-library-bytes.mjs';

// Symbolic links, execute bits and the ELF loader need a POSIX host; Windows
// runs only the pure checks.
const posixOnly = { skip: process.platform === 'win32' && 'needs POSIX links and file modes' };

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
      return this.installed.get(file) ?? this.members.get(file) ?? byPath.get(file)[0].bytes;
    },
    members: new Map(),
    member(pkg, listed) {
      this.downloads.push(pkg);
      const item = byPath.get(listed).find(entry => entry.pkg === pkg);
      const bytes = this.members.get(listed) ?? item.bytes;
      return { bytes, mode: 0o644, version: '1', architecture: 'amd64', deb: pkg + '.deb', origin: { source: pkg } };
    },
    bound: [],
    unbound: new Set(),
    binding(pkg) {
      this.bound.push(pkg);
      if (this.unbound.has(pkg)) throw new Error(pkg + ' 1 amd64 is not in a signed Ubuntu index');
      return { version: '1', architecture: 'amd64', origin: { source: pkg + '-source', sourceVersion: '1' } };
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

test('a rewritten library is restored to its package member and everything else is accounted for', posixOnly, t => {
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

test('unknown, ambiguous and mismatched files fail closed without writing anything', posixOnly, async t => {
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

function tiffTree(root, { extraJbigUser = false, onlyLoaderNeedsGdk = false, extraJpegUser = false, pngNeeds = [] } = {}) {
  const loader = makeElf({ needed: ['libtiff.so.5', 'libgdk_pixbuf-2.0.so.0'], buildId: '01'.repeat(20) });
  const png = makeElf({
    needed: [...(onlyLoaderNeedsGdk ? [] : ['libgdk_pixbuf-2.0.so.0']), ...(extraJpegUser ? ['libjpeg.so.8'] : []), ...pngNeeds],
    buildId: '06'.repeat(20),
  });
  const tiff = makeElf({ needed: ['libjbig.so.0', 'libjpeg.so.8'], buildId: '02'.repeat(20) });
  const jbig = makeElf({ buildId: '03'.repeat(20) });
  const jpeg = makeElf({ buildId: '04'.repeat(20) });
  const gdk = makeElf({
    needed: [...(extraJpegUser ? [] : ['libjpeg.so.8']), ...(extraJbigUser ? ['libjbig.so.0'] : [])], buildId: '05'.repeat(20),
  });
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

test('omitting the TIFF loader removes libtiff, jbigkit and their notices and keeps shared libraries', posixOnly, t => {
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
  // Every omitted package file keeps its actual owner, bound without a download.
  assert.deepEqual(Object.fromEntries(Object.entries(report.omission.files).map(([name, item]) => [name, item.package])), {
    [TIFF_LOADER]: 'libgdk-pixbuf-2.0-0', 'usr/lib/libjbig.so.0': 'libjbig0', 'usr/lib/libtiff.so.5': 'libtiff5',
    'usr/share/doc/libjbig0/copyright': 'libjbig0', 'usr/share/doc/libtiff5/copyright': 'libtiff5',
  });
  assert.equal(report.omission.files['usr/lib/libtiff.so.5'].source, 'libtiff5-source');
  assert.equal(report.omission.files['usr/lib/libtiff.so.5'].member, lib + 'libtiff.so.5.7.0');
  assert.equal(report.omission.files['usr/lib/libtiff.so.5'].bundled,
    sha256(makeElf({ needed: ['libjbig.so.0', 'libjpeg.so.8'], buildId: '02'.repeat(20) })));
});

test('an omitted package that is not in a signed index stops the run before anything changes', posixOnly, t => {
  const root = scratch(t);
  const host = tiffTree(root);
  host.unbound.add('libjbig0');
  const { problems } = restoreTree(root, host);
  assert.ok(problems.some(problem => problem.includes('libjbig0 1 amd64 is not in a signed Ubuntu index')), problems.join('\n'));
  assert.ok(existsSync(join(root, TIFF_LOADER)) && existsSync(join(root, 'usr/lib/libjbig.so.0')), 'nothing may be removed');
  assert.match(readFileSync(join(root, LOADER_CACHE), 'utf8'), /tiff/);
});

// Regressions for the independent review of 0ed2a0f: a library can be needed
// by the name of a link to it, which goes with it.
test('a kept library that needs a removed link name stops the omission', posixOnly, async t => {
  await t.test('on the bundler bytes', t => {
    const root = scratch(t);
    const host = tiffTree(root, { pngNeeds: ['libtiff-alias.so'] });
    // Found through LD_LIBRARY_PATH's usr/lib/x86_64-linux-gnu, not usr/lib.
    mkdirSync(join(root, 'usr/lib/x86_64-linux-gnu'));
    symlinkSync('../libtiff.so.5', join(root, 'usr/lib/x86_64-linux-gnu/libtiff-alias.so'));
    const { problems } = restoreTree(root, host);
    assert.ok(problems.some(problem => problem.includes(TIFF_LOADER.replace('tiff', 'png') + ' still needs removed libtiff-alias.so')),
      problems.join('\n'));
    assert.ok(existsSync(join(root, 'usr/lib/libtiff.so.5')) && existsSync(join(root, 'usr/lib/libjbig.so.0')));
    assert.deepEqual(host.downloads, [], 'nothing is fetched for a failed plan');
  });
  await t.test('on the package bytes', t => {
    const root = scratch(t);
    const host = tiffTree(root);
    mkdirSync(join(root, 'usr/lib/x86_64-linux-gnu'));
    symlinkSync('../libtiff.so.5', join(root, 'usr/lib/x86_64-linux-gnu/libtiff-alias.so'));
    // The bundled PNG loader does not need it; its package member does.
    const member = makeElf({ needed: ['libgdk_pixbuf-2.0.so.0', 'libtiff-alias.so'], buildId: '06'.repeat(20) });
    host.members.set(lib + 'gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-png.so', member);
    const { problems } = restoreTree(root, host);
    assert.ok(problems.some(problem => problem.includes('still needs removed libtiff-alias.so in its package bytes')), problems.join('\n'));
    assert.ok(existsSync(join(root, 'usr/lib/libtiff.so.5')) && !readFileSync(join(root, TIFF_LOADER.replace('tiff', 'png'))).equals(member));
  });
  await t.test('a link directly under usr/lib keeps its library', t => {
    const root = scratch(t);
    // Needed only by the alias name: the closure must see the link's file.
    const host = tiffTree(root, { pngNeeds: ['libjbig-alias.so'] });
    symlinkSync('libjbig.so.0', join(root, 'usr/lib/libjbig-alias.so'));
    const { problems } = restoreTree(root, host);
    assert.ok(problems.some(problem => problem.includes('jbigkit file remains: usr/lib/libjbig.so.0')), problems.join('\n'));
    assert.ok(existsSync(join(root, TIFF_LOADER)));
  });
});

test('jbigkit still reachable from another library fails the omission', posixOnly, t => {
  const root = scratch(t);
  const { problems } = restoreTree(root, tiffTree(root, { extraJbigUser: true }));
  assert.ok(problems.some(problem => problem.includes('jbigkit file remains')), problems.join('\n'));
  assert.ok(existsSync(join(root, TIFF_LOADER)), 'a failed omission must not delete files');
});

test('the omission refuses to take out anything beyond the reviewed TIFF stack', posixOnly, t => {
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


// ---------------------------------------------------------------------------
// Regressions for the independent review of 0977eab.

test('a linked loaders.cache is refused before anything is written through it', posixOnly, t => {
  const root = scratch(t);
  const host = tiffTree(root);
  const outside = join(dirname(root), 'outside-' + Date.now() + '.cache');
  const original = '"libpixbufloader-tiff.so"\n"tiff"\n\n"libpixbufloader-png.so"\n"png"\n';
  writeFileSync(outside, original);
  t.after(() => rmSync(outside, { force: true }));
  rmSync(join(root, LOADER_CACHE));
  symlinkSync(outside, join(root, LOADER_CACHE));
  const { problems } = restoreTree(root, host);
  assert.ok(problems.some(problem => problem.includes('absolute link')), problems.join('\n'));
  assert.ok(problems.some(problem => problem.includes(LOADER_CACHE + ' must be a regular file')), problems.join('\n'));
  assert.equal(readFileSync(outside, 'utf8'), original, 'the file outside the AppDir must be untouched');
  assert.ok(existsSync(join(root, TIFF_LOADER)) && existsSync(join(root, 'usr/lib/libjbig.so.0')), 'nothing may be removed');
});

test('a linked cache that stays inside the AppDir is still refused', posixOnly, t => {
  const root = scratch(t);
  const host = tiffTree(root);
  const real = join(root, 'usr/share/real.cache');
  put(root, 'usr/share/real.cache', readFileSync(join(root, LOADER_CACHE)));
  rmSync(join(root, LOADER_CACHE));
  symlinkSync('../../../share/real.cache', join(root, LOADER_CACHE));
  const before = readFileSync(real);
  const { problems } = restoreTree(root, host);
  assert.ok(problems.some(problem => problem.includes(LOADER_CACHE + ' must be a regular file')), problems.join('\n'));
  assert.ok(readFileSync(real).equals(before));
  assert.ok(existsSync(join(root, TIFF_LOADER)));
});

test('an unsafe link anywhere stops the omission before it deletes anything', posixOnly, t => {
  const root = scratch(t);
  const host = tiffTree(root);
  symlinkSync('/etc/passwd', join(root, 'usr/lib/escape'));
  const { problems } = restoreTree(root, host);
  assert.ok(problems.some(problem => problem.includes('absolute link usr/lib/escape')), problems.join('\n'));
  for (const name of [TIFF_LOADER, 'usr/lib/libtiff.so.5', 'usr/lib/libjbig.so.0', 'usr/share/doc/libjbig0/copyright']) {
    assert.ok(existsSync(join(root, name)), name + ' must remain');
  }
  assert.match(readFileSync(join(root, LOADER_CACHE), 'utf8'), /tiff/);
  assert.deepEqual(host.downloads, [], 'nothing is fetched for a tree with an unsafe link');
});

test('path-qualified dependencies block omission before writes and in the final audit', posixOnly, async t => {
  const need = '$ORIGIN/libtiff-alias.so';
  const member = makeElf({ needed: ['libjpeg.so.8', need], buildId: '05'.repeat(20) });
  const name = 'usr/lib/libgdk_pixbuf-2.0.so.0';
  for (const stage of ['bundled', 'restored', 'audit']) {
    await t.test(stage, t => {
      const root = scratch(t);
      const host = tiffTree(root);
      const alias = join(root, 'usr/lib/libtiff-alias.so');
      symlinkSync('libtiff.so.5', alias);
      if (stage === 'bundled') put(root, name, member);
      if (stage === 'restored') host.members.set(lib + 'libgdk_pixbuf-2.0.so.0.4200.8', member);
      const before = readFileSync(join(root, name));
      const { problems, report } = restoreTree(root, host);
      if (stage === 'audit') {
        assert.deepEqual(problems, []);
        put(root, name, member);
        problems.push(...auditTree(root, report));
      } else {
        assert.ok(existsSync(alias) && existsSync(join(root, TIFF_LOADER)));
        assert.deepEqual(readFileSync(join(root, name)), before);
        assert.match(readFileSync(join(root, LOADER_CACHE), 'utf8'), /tiff/);
      }
      assert.ok(problems.includes(name + ' has unsupported DT_NEEDED ' + need), problems.join('\n'));
    });
  }
});

test('restored package bytes that need the TIFF stack stop the omission', posixOnly, t => {
  const root = scratch(t);
  const host = tiffTree(root);
  // Same build ID as the bundled copy, but the package member needs libtiff.
  const member = makeElf({ needed: ['libjpeg.so.8', 'libtiff.so.5'], buildId: '05'.repeat(20) });
  host.members.set(lib + 'libgdk_pixbuf-2.0.so.0.4200.8', member);
  const { problems } = restoreTree(root, host);
  assert.ok(problems.some(problem => problem.includes('usr/lib/libgdk_pixbuf-2.0.so.0 still needs removed libtiff.so.5')),
    problems.join('\n'));
  assert.ok(existsSync(join(root, TIFF_LOADER)) && existsSync(join(root, 'usr/lib/libtiff.so.5')), 'nothing may be removed');
  assert.ok(!readFileSync(join(root, 'usr/lib/libgdk_pixbuf-2.0.so.0')).equals(member), 'nothing may be restored');
});

test('restored package bytes that drop a dependency change the plan and fail', posixOnly, t => {
  const root = scratch(t);
  const host = tiffTree(root, { extraJpegUser: true });
  // The bundled PNG loader needs libjpeg; its package member does not, so on
  // the shipped bytes libjpeg would be taken out with the TIFF stack.
  host.members.set(lib + 'gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-png.so',
    makeElf({ needed: ['libgdk_pixbuf-2.0.so.0'], buildId: '06'.repeat(20) }));
  const { problems } = restoreTree(root, host);
  assert.ok(problems.some(problem => problem.includes('would also remove usr/lib/libjpeg.so.8')), problems.join('\n'));
  assert.ok(existsSync(join(root, TIFF_LOADER)));
});

test('an ELF among the application files or caches has no review and fails', posixOnly, async t => {
  for (const name of ['usr/lib/Practice Exam/gstreamer-1.0/libextra.so', 'usr/lib/Practice Exam/THIRD-PARTY-LICENSES.txt',
    'usr/share/doc/practice-exam/SOURCES.json', 'usr/share/doc/practice-exam/COMMON-LICENSES.txt',
    'apprun-hooks/linuxdeploy-plugin-gtk.sh', LOADER_CACHE]) {
    await t.test(name, t => {
      const root = scratch(t);
      const host = goodTree(root);
      put(root, name, makeElf({ buildId: '77'.repeat(20) }));
      const before = readFileSync(join(root, 'usr/lib/libgood.so.1'));
      const { problems } = restoreTree(root, host, { omitTiff: false });
      assert.ok(problems.some(problem => problem.includes(name) && /ELF/.test(problem)), problems.join('\n'));
      assert.ok(readFileSync(join(root, 'usr/lib/libgood.so.1')).equals(before));
    });
  }
  await t.test('the two reviewed own executables are allowed', t => {
    const root = scratch(t);
    const host = goodTree(root);
    put(root, 'AppRun.wrapped', makeElf({ buildId: '88'.repeat(20) }));
    put(root, 'usr/bin/practice-exam', makeElf({ buildId: '99'.repeat(20), needed: ['libgood.so.1'] }));
    assert.deepEqual(restoreTree(root, host, { omitTiff: false }).problems, []);
  });
});

test('the finished tree is audited against the report', posixOnly, async t => {
  const mutations = {
    'is not accounted for in the report': root => put(root, 'usr/share/extra.txt', 'x'),
    'unreviewed ELF usr/lib/Practice Exam/late.so': root => put(root, 'usr/lib/Practice Exam/late.so', makeElf()),
    'package bytes changed usr/lib/libgood.so.1': root => put(root, 'usr/lib/libgood.so.1', rewritten),
    'link usr/lib/late.so is not in the report': root => symlinkSync('libgood.so.1', join(root, 'usr/lib/late.so')),
    'reported usr/share/doc/libgood1/copyright is missing': root => rmSync(join(root, 'usr/share/doc/libgood1/copyright')),
    'reported link usr/lib/libgood.so is missing': root => rmSync(join(root, 'usr/lib/libgood.so')),
  };
  for (const [message, mutate] of Object.entries(mutations)) {
    await t.test(message, t => {
      const root = scratch(t);
      const { problems, report } = restoreTree(root, goodTree(root), { omitTiff: false });
      assert.deepEqual(problems, []);
      mutate(root);
      const audit = auditTree(root, report);
      assert.ok(audit.some(problem => problem.includes(message)), audit.join('\n'));
    });
  }
  await t.test('a removed file that comes back fails', t => {
    const root = scratch(t);
    const { problems, report } = restoreTree(root, tiffTree(root));
    assert.deepEqual(problems, []);
    put(root, 'usr/lib/libjbig.so.0', makeElf({ buildId: '03'.repeat(20) }));
    assert.ok(auditTree(root, report).some(problem => problem.includes('removed usr/lib/libjbig.so.0 is still present')));
  });
});

// ---------------------------------------------------------------------------
// The redirect, compiled from apcy-webkit-paths.c and exercised with the C
// fixtures in redirect-fixtures/: a parent that has the redirect as its first
// DT_NEEDED entry and no LD_PRELOAD, a helper and a module, each built once as
// the host copy and once as the AppDir copy. The AppDir helper needs a library
// that only the AppDir's usr/lib has and carries no RUNPATH.

const compiler = process.platform === 'linux' && spawnSync('cc', ['--version']).status === 0;
const fixture = name => fileURLToPath(new URL('./redirect-fixtures/' + name, import.meta.url));

function redirectTree(base) {
  const prefix = join(base, 'host', 'webkit2gtk-4.1');
  const root = join(base, 'appdir');
  const cc = (...args) => execFileSync('cc', ['-std=gnu11', '-O2', '-Wall', '-Wextra', '-Werror', ...args], { stdio: 'inherit' });
  mkdirSync(join(root, 'usr/lib'), { recursive: true });
  mkdirSync(join(root, 'usr/bin'), { recursive: true });
  cc('-shared', '-fPIC', '-Wl,-soname,libapcy-fixture-dep.so', '-o', join(root, 'usr/lib/libapcy-fixture-dep.so'),
    fixture('dependency.c'));
  for (const [dir, origin] of [[prefix, 'host'], [join(root, prefix), 'appdir'], [prefix + '-other', 'sibling']]) {
    mkdirSync(join(dir, 'injected-bundle'), { recursive: true });
    const dependency = origin === 'appdir'
      ? ['-DDEP', '-Wl,--no-as-needed', '-L' + join(root, 'usr/lib'), '-l:libapcy-fixture-dep.so'] : [];
    cc('-DORIGIN="' + origin + '"', '-o', join(dir, 'helper'), fixture('helper.c'), ...dependency, '-ldl');
    cc('-DORIGIN="' + origin + '"', '-shared', '-fPIC', '-o', join(dir, 'injected-bundle/module.so'), fixture('module.c'));
  }
  const appdirHelper = elf(readFileSync(join(root, prefix, 'helper')));
  assert.ok(appdirHelper.needed.includes('libapcy-fixture-dep.so') && !appdirHelper.runpath, 'the AppDir helper needs its AppDir library');
  const work = join(base, 'work');
  mkdirSync(work);
  buildShim(join(root, 'usr/lib', SHIM), { prefix, work });
  // Linked like usr/bin/practice-exam after installShim: the redirect first,
  // found through the binary's own RUNPATH.
  cc('-pthread', '-o', join(root, 'usr/bin/parent'), fixture('parent.c'), '-Wl,--no-as-needed',
    '-L' + join(root, 'usr/lib'), '-l:' + SHIM, '-Wl,-rpath,$ORIGIN/../lib');
  assert.equal(elf(readFileSync(join(root, 'usr/bin/parent'))).needed[0], SHIM);
  return { prefix, root };
}

test('the WebKit redirect runs only AppDir helpers and modules and never falls back to the host', {
  skip: !compiler && 'needs a C compiler on Linux',
}, async t => {
  const base = scratch(t);
  const { prefix, root } = redirectTree(base);
  const shim = join(root, 'usr/lib', SHIM);
  const helper = join(prefix, 'helper');
  const module = join(prefix, 'injected-bundle/module.so');
  // No LD_PRELOAD and no LD_LIBRARY_PATH anywhere: the parent loads the
  // redirect through DT_NEEDED and starts children with a clean environment.
  // The AppDir helper then finds its dependency only through the
  // LD_LIBRARY_PATH the redirect gives it.
  const run = (appdir, ...args) => spawnSync(join(appdir, 'usr/bin/parent'), args, {
    encoding: 'utf8', env: { PATH: '/usr/bin:/bin' },
  });
  const inheriting = (value, appdir, ...args) => spawnSync(join(appdir, 'usr/bin/parent'), args, {
    encoding: 'utf8', env: { PATH: '/usr/bin:/bin', FIXTURE_CHILD_LIBPATH: value },
  });
  const appdirRun = 'helper appdir preload=' + shim + ' libpath=' + join(root, 'usr/lib') + ' dep=appdir\nmodule appdir\nexit 0\n';
  const calls = ['spawn', 'spawnp', 'execve', 'execv', 'execvp', 'execvpe'];

  for (const how of calls) {
    await t.test('through ' + how, () => {
      const result = run(root, how, helper, module);
      assert.equal(result.stdout, appdirRun, result.stderr);
    });
  }
  await t.test('an inherited LD_LIBRARY_PATH follows the AppDir library directory', () => {
    for (const how of calls) {
      const result = inheriting('/inherited/a:/inherited/b', root, how, helper, module);
      assert.equal(result.stdout, appdirRun.replace(' dep=', ':/inherited/a:/inherited/b dep='), how + '\n' + result.stderr);
    }
  });
  await t.test('from eight threads at once', () => {
    const result = run(root, 'threads', helper, module);
    const lines = text => text.split('\n').filter(Boolean).sort();
    assert.deepEqual(lines(result.stdout), lines(appdirRun.repeat(8)), result.stderr);
  });
  await t.test('other paths pass through with their environment unchanged', () => {
    const other = [join(prefix + '-other', 'helper'), join(prefix + '-other', 'injected-bundle/module.so')];
    for (const how of calls) {
      assert.equal(run(root, how, ...other).stdout, 'helper sibling preload=(none) libpath=(none) dep=none\nmodule sibling\nexit 0\n', how);
      assert.equal(inheriting('/inherited', root, how, ...other).stdout,
        'helper sibling preload=(none) libpath=/inherited dep=none\nmodule sibling\nexit 0\n', how);
    }
  });
  await t.test('libc execvpe still runs a script without #! through the shell', () => {
    // glibc's execvpe and execvp retry a file that fails with ENOEXEC as a
    // /bin/sh script. Outside the WebKit directory that must not change.
    const script = join(base, 'no-interpreter');
    writeFileSync(script, 'echo "script ran as $0"\n', { mode: 0o755 });
    for (const how of ['execvpe', 'execvp']) {
      const result = run(root, how, script);
      assert.equal(result.stdout, 'script ran as ' + script + '\nexit 0\n', how + '\n' + result.stderr);
    }
    // execve never did this and still does not.
    assert.equal(run(root, 'execve', script).stdout, 'error Exec format error\nexit 127\n');
  });
  await t.test('a non-canonical helper path is refused', () => {
    // Inside the AppDir this climbs back out to the host helper.
    const climb = '../'.repeat((root + prefix).split('/').filter(Boolean).length);
    for (const target of [prefix + '/injected-bundle/../helper', prefix + '/' + climb + prefix.slice(1) + '/helper']) {
      const result = run(root, 'spawn', target);
      assert.equal(result.stdout, 'error No such file or directory\n', target);
      assert.match(result.stderr, /refusing .*not canonical/);
    }
  });
  await t.test('an AppDir path the loader would split or expand disables the redirect', () => {
    // LD_PRELOAD splits on spaces and colons and LD_LIBRARY_PATH on colons and
    // semicolons. Both expand $ORIGIN, $LIB and $PLATFORM, which could name a
    // host directory, so the helper would load host modules.
    for (const name of ['app dir', 'app:dir', 'app;dir', 'app\tdir', 'app$ORIGIN', 'app${ORIGIN}', 'app$LIB', 'app$PLATFORM', 'app$']) {
      const unsafe = join(base, name);
      cpSync(root, unsafe, { recursive: true, verbatimSymlinks: true });
      for (const how of calls) {
        const result = run(unsafe, how, helper, module);
        const exit = how.startsWith('spawn') ? '' : 'exit 127\n';
        assert.equal(result.stdout, 'error No such file or directory\n' + exit, JSON.stringify(name) + ' ' + how);
        assert.match(result.stderr, /contains a space, colon, semicolon, tab, newline or '\$'/);
      }
      rmSync(unsafe, { recursive: true });
    }
  });
  await t.test('a missing AppDir module reports a real dlerror and never opens the host copy', () => {
    rmSync(join(root, prefix, 'injected-bundle/module.so'));
    const result = run(root, 'spawn', helper, module);
    assert.equal(result.stdout, 'helper appdir preload=' + shim + ' libpath=' + join(root, 'usr/lib') + ' dep=appdir\ndlerror '
      + join(root, module) + ': cannot open shared object file: No such file or directory\nexit 3\n');
  });
  await t.test('a missing AppDir helper fails and never runs the host copy', () => {
    rmSync(join(root, prefix, 'helper'));
    for (const how of calls) {
      const result = run(root, how, helper);
      const exit = how.startsWith('spawn') ? '' : 'exit 127\n'; // the forked child reports, then exits
      assert.equal(result.stdout, 'error No such file or directory\n' + exit, how + '\n' + result.stderr);
      assert.match(result.stderr, /refusing /);
    }
  });
});

test('outputs are published together, never over an existing file', posixOnly, t => {
  const dir = scratch(t);
  const image = join(dir, 'out.AppImage'), report = join(dir, 'report.json');
  writeFileSync(report, 'earlier');
  assert.throws(() => publish([[image, 'image', 0o755], [report, '{}', 0o644]]), /EEXIST/);
  assert.ok(!existsSync(image), 'a partial publish is undone');
  assert.equal(readFileSync(report, 'utf8'), 'earlier');
  rmSync(report);
  publish([[image, 'image', 0o755], [report, '{}', 0o644]]);
  assert.equal(readFileSync(image, 'utf8'), 'image');
  assert.equal(execFileSync('ls', ['-A', dir], { encoding: 'utf8' }), 'out.AppImage\nreport.json\n');
});
