import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { gzipSync } from 'node:zlib';
import {
  addBinaries, addSources, bindDeb, bindPackage, loadIndexes, paragraphs, parseRelease, provenanceManifest, readCacheEntry,
  reconcileManifest, writeCacheEntry,
} from './ubuntu-index.mjs';

const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const hash = text => sha256(Buffer.from(text));

function scratch(t) {
  const dir = mkdtempSync(join(tmpdir(), 'ubuntu-index-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return dir;
}

const deb = Buffer.from('a .deb');
const dsc = 'pool/main/f/foo/foo_1.0-1.dsc';
const packages = [
  'Package: libfoo1', 'Source: foo (1.0-1)', 'Version: 1.0-1ubuntu0.1', 'Architecture: amd64',
  'Filename: pool/main/f/foo/libfoo1_1.0-1ubuntu0.1_amd64.deb', 'Size: ' + deb.length, 'SHA256: ' + sha256(deb), '',
  'Package: foo-common', 'Source: foo', 'Version: 1.0-1', 'Architecture: all', 'Filename: pool/main/f/foo/foo-common_1.0-1_all.deb',
  'Size: 9', 'SHA256: ' + hash('common'), '',
].join('\n');
const sources = [
  'Package: foo', 'Version: 1.0-1', 'Directory: pool/main/f/foo', 'Checksums-Sha256:',
  ' ' + hash('dsc') + ' 3 foo_1.0-1.dsc', ' ' + hash('tar') + ' 3 foo_1.0.orig.tar.xz', '',
].join('\n');

test('control paragraphs keep continuation lines and reject malformed input', () => {
  assert.deepEqual(paragraphs('A: 1\nB:\n x\n y\n\nA: 2\n'), [{ A: '1', B: '\nx\ny' }, { A: '2' }]);
  assert.throws(() => paragraphs(' x\n'), /continuation/);
  assert.throws(() => paragraphs('A: 1\nA: 2\n'), /repeated/);
  assert.throws(() => paragraphs('not a field\n'), /bad control line/);
});

test('Release fields must name Ubuntu, the host codename and the suite', () => {
  const release = (fields = {}) => Object.entries({
    Origin: 'Ubuntu', Label: 'Ubuntu', Suite: 'jammy', Codename: 'jammy', ...fields,
  }).filter(([, value]) => value !== null).map(([key, value]) => key + ': ' + value).join('\n')
    + '\nSHA256:\n ' + hash('p') + ' 1 main/binary-amd64/Packages.gz\n';
  assert.equal(parseRelease(release(), { codename: 'jammy', suite: 'jammy' }).files.size, 1);
  assert.throws(() => parseRelease(release({ Origin: 'Evil' }), { codename: 'jammy', suite: 'jammy' }), /Origin/);
  assert.throws(() => parseRelease(release({ Label: null }), { codename: 'jammy', suite: 'jammy' }), /Label/);
  assert.throws(() => parseRelease(release({ Codename: 'noble' }), { codename: 'jammy', suite: 'jammy' }), /Codename/);
  assert.throws(() => parseRelease(release(), { codename: 'jammy', suite: 'jammy-updates' }), /Suite/);
  assert.throws(() => parseRelease(release({ 'Valid-Until': 'Thu, 01 Jan 2015 00:00:00 UTC' }), { codename: 'jammy', suite: 'jammy' }),
    /expired/);
  assert.throws(() => parseRelease('Origin: Ubuntu\nLabel: Ubuntu\nSuite: jammy\nCodename: jammy\n', { codename: 'jammy', suite: 'jammy' }),
    /no SHA-256/);
});

function memoryIndex() {
  const index = { binaries: new Map(), sources: new Map() };
  addBinaries(index.binaries, packages, { suite: 'jammy-updates', component: 'main' });
  addSources(index.sources, sources, { suite: 'jammy-updates', component: 'main' });
  return index;
}

test('a .deb binds to its index entry and its signed source descriptor', () => {
  const index = memoryIndex();
  const bound = bindDeb(index, { name: 'libfoo1', version: '1.0-1ubuntu0.1', architecture: 'amd64', sha256: sha256(deb), size: deb.length });
  assert.equal(bound.source, 'foo');
  assert.equal(bound.sourceVersion, '1.0-1');
  assert.deepEqual(bound.dsc, { suite: 'jammy-updates', component: 'main', sha256: hash('dsc'), url: 'https://archive.ubuntu.com/ubuntu/' + dsc });
  const want = { name: 'libfoo1', version: '1.0-1ubuntu0.1', architecture: 'amd64', sha256: sha256(deb), size: deb.length };
  assert.throws(() => bindDeb(index, { ...want, sha256: hash('other') }), /is not in a signed Ubuntu index/);
  assert.throws(() => bindDeb(index, { ...want, size: deb.length + 1 }), /is not in a signed Ubuntu index/);
  assert.throws(() => bindDeb(index, { ...want, version: '1.0-2' }), /is not in a signed Ubuntu index/);
  assert.throws(() => bindDeb(index, { ...want, architecture: 'i386' }), /is not in a signed Ubuntu index/);
  // A Source field without a version names the binary version.
  const common = bindDeb(index, { name: 'foo-common', version: '1.0-1', architecture: 'all', sha256: hash('common'), size: 9 });
  assert.equal(common.source + ' ' + common.sourceVersion, 'foo 1.0-1');
});

test('a package that is not downloaded binds by name, version and architecture alone', () => {
  const index = memoryIndex();
  const bound = bindPackage(index, { name: 'libfoo1', version: '1.0-1ubuntu0.1', architecture: 'amd64' });
  assert.equal(bound.source + ' ' + bound.sourceVersion, 'foo 1.0-1');
  assert.equal(bound.dsc.sha256, hash('dsc'));
  assert.throws(() => bindPackage(index, { name: 'libfoo1', version: '1.0-2', architecture: 'amd64' }), /not in a signed Ubuntu index/);
  assert.throws(() => bindPackage(index, { name: 'libbogus1', version: '1.0-1ubuntu0.1', architecture: 'amd64' }),
    /not in a signed Ubuntu index/);
  // Two signed entries for the same package that disagree on the source.
  addBinaries(index.binaries, packages.replace('Source: foo (1.0-1)', 'Source: bar (1.0-1)'), { suite: 'jammy-security', component: 'main' });
  assert.throws(() => bindPackage(index, { name: 'libfoo1', version: '1.0-1ubuntu0.1', architecture: 'amd64' }), /has entries for/);
});

test('a source without a signed descriptor, or with two different ones, fails', () => {
  const index = memoryIndex();
  index.sources.clear();
  const want = { name: 'libfoo1', version: '1.0-1ubuntu0.1', architecture: 'amd64', sha256: sha256(deb), size: deb.length };
  assert.throws(() => bindDeb(index, want), /has 0 signed descriptors/);
  addSources(index.sources, sources, { suite: 'jammy', component: 'main' });
  addSources(index.sources, sources.replace(hash('dsc'), hash('other')), { suite: 'jammy-security', component: 'main' });
  assert.throws(() => bindDeb(index, want), /has 2 signed descriptors/);
});

// A throwaway signing key stands in for the Ubuntu archive key.
const gpgAvailable = process.platform !== 'win32'
  && spawnSync('gpg', ['--version']).status === 0 && spawnSync('gpgv', ['--version']).status === 0;

function signer(t) {
  const base = scratch(t);
  const home = join(base, 'g');
  mkdirSync(home, { mode: 0o700 });
  const env = { ...process.env, GNUPGHOME: home };
  t.after(() => spawnSync('gpgconf', ['--kill', 'all'], { env }));
  const gpg = args => execFileSync('gpg', ['--batch', '--quiet', '--pinentry-mode', 'loopback', '--passphrase', '', ...args],
    { env, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  const key = uid => {
    gpg(['--quick-gen-key', uid, 'ed25519', 'sign', 'never']);
    return /^fpr:+([0-9A-F]{40}):/m.exec(gpg(['--with-colons', '--list-keys', uid]))[1];
  };
  const archive = key('Test Archive <archive@example.invalid>');
  const other = key('Someone Else <other@example.invalid>');
  const keyring = join(base, 'keyring.gpg');
  writeFileSync(keyring, execFileSync('gpg', ['--batch', '--export', archive, other], { env }));
  const sign = (text, fingerprint = archive) => {
    const file = join(base, 'release-' + Math.random().toString(16).slice(2));
    writeFileSync(file, text);
    gpg(['--local-user', fingerprint, '--clearsign', '--output', file + '.asc', file]);
    return readFileSync(file + '.asc', 'utf8');
  };
  return { base, archive, other, keyring, sign };
}

function archive(sign, { suite = 'jammy', origin = 'Ubuntu', packagesText = packages, signedBy } = {}) {
  const packagesGz = gzipSync(Buffer.from(packagesText));
  const sourcesGz = gzipSync(Buffer.from(sources));
  const release = ['Origin: ' + origin, 'Label: Ubuntu', 'Suite: ' + suite, 'Codename: jammy', 'Acquire-By-Hash: yes', 'SHA256:',
    ' ' + sha256(packagesGz) + ' ' + packagesGz.length + ' main/binary-amd64/Packages.gz',
    ' ' + sha256(sourcesGz) + ' ' + sourcesGz.length + ' main/source/Sources.gz', ''].join('\n');
  const base = 'http://mirror.invalid/ubuntu/dists/' + suite + '/';
  const files = new Map([
    [base + 'InRelease', Buffer.from(sign(release, signedBy))],
    [base + 'main/binary-amd64/by-hash/SHA256/' + sha256(packagesGz), packagesGz],
    [base + 'main/source/by-hash/SHA256/' + sha256(sourcesGz), sourcesGz],
  ]);
  return { files, base, packagesGz };
}

test('indexes load only from InRelease files a pinned key signed', { skip: !gpgAvailable && 'needs gpg and gpgv' }, async t => {
  const keys = signer(t);
  const options = (files, extra = {}) => ({
    codename: 'jammy', mirror: 'http://mirror.invalid/ubuntu', components: ['main'], pockets: [''],
    keyring: keys.keyring, keys: new Set([keys.archive]), work: join(keys.base, 'w-' + Math.random().toString(16).slice(2)),
    fetchBytes: async url => {
      if (!files.has(url)) throw new Error('no ' + url);
      return files.get(url);
    },
    ...extra,
  });
  const want = { name: 'libfoo1', version: '1.0-1ubuntu0.1', architecture: 'amd64', sha256: sha256(deb), size: deb.length };

  await t.test('a good archive binds the package', async () => {
    const index = await loadIndexes(options(archive(keys.sign).files));
    assert.equal(bindDeb(index, want).dsc.sha256, hash('dsc'));
  });
  await t.test('an unsigned InRelease fails', async () => {
    const { files, base } = archive(keys.sign);
    files.set(base + 'InRelease', Buffer.from('Origin: Ubuntu\nLabel: Ubuntu\nSuite: jammy\nCodename: jammy\n'));
    await assert.rejects(loadIndexes(options(files)), /no good signature/);
  });
  await t.test('a signature from another key in the keyring fails', async () => {
    await assert.rejects(loadIndexes(options(archive(keys.sign, { signedBy: keys.other }).files)), /not signed by a pinned/);
  });
  await t.test('an edited signed text fails', async () => {
    const { files, base } = archive(keys.sign);
    files.set(base + 'InRelease', Buffer.from(files.get(base + 'InRelease').toString().replace('Label: Ubuntu', 'Label: Ubuntv')));
    await assert.rejects(loadIndexes(options(files)), /no good signature/);
  });
  await t.test('text outside the signature is ignored', async () => {
    const { files, base } = archive(keys.sign);
    const forged = gzipSync(Buffer.from(packages.replace(sha256(deb), hash('forged'))));
    files.set(base + 'InRelease', Buffer.concat([
      Buffer.from('SHA256:\n ' + sha256(forged) + ' ' + forged.length + ' main/binary-amd64/Packages.gz\n\n'),
      files.get(base + 'InRelease'),
    ]));
    files.set(base + 'main/binary-amd64/by-hash/SHA256/' + sha256(forged), forged);
    const index = await loadIndexes(options(files));
    assert.throws(() => bindDeb(index, { ...want, sha256: hash('forged') }), /not in a signed Ubuntu index/);
    assert.equal(bindDeb(index, want).source, 'foo');
  });
  await t.test('a signed Release that is not Ubuntu fails', async () => {
    await assert.rejects(loadIndexes(options(archive(keys.sign, { origin: 'Example' }).files)), /Origin/);
  });
  await t.test('a Packages file that differs from the signed hash fails', async () => {
    const { files, base, packagesGz } = archive(keys.sign);
    files.set(base + 'main/binary-amd64/by-hash/SHA256/' + sha256(packagesGz), gzipSync(Buffer.from(packages + '\n')));
    await assert.rejects(loadIndexes(options(files)), /does not match its signed SHA-256/);
  });
  await t.test('a cache that is a link, or holds links or special files, is refused', async () => {
    const { files, packagesGz } = archive(keys.sign);
    const outside = join(keys.base, 'outside-' + Math.random().toString(16).slice(2));
    writeFileSync(outside, 'outside');
    for (const [label, setup, message] of [
      ['linked cache directory', cache => { rmSync(cache, { recursive: true }); symlinkSync(join(keys.base, 'elsewhere'), cache); },
        /must be a directory, not a link/],
      ['linked InRelease', cache => symlinkSync(outside, join(cache, 'jammy_InRelease')), /jammy_InRelease is a link/],
      ['linked index file', cache => symlinkSync(outside, join(cache, 'sha256-' + sha256(packagesGz))), /is a link/],
      ['directory as an entry', cache => mkdirSync(join(cache, 'jammy_InRelease')), /not a regular file/],
      ['named pipe as an entry', cache => execFileSync('mkfifo', [join(cache, 'jammy_InRelease')]), /not a regular file/],
    ]) {
      const cache = join(keys.base, 'cache-' + Math.random().toString(16).slice(2));
      mkdirSync(cache);
      mkdirSync(join(keys.base, 'elsewhere'), { recursive: true });
      setup(cache);
      await assert.rejects(loadIndexes(options(files, { cache })), message, label);
      assert.equal(readFileSync(outside, 'utf8'), 'outside', label);
    }
  });
  await t.test('new cache entries never write through a predictable or existing name', async () => {
    const { files, packagesGz } = archive(keys.sign);
    const cache = join(keys.base, 'cache-' + Math.random().toString(16).slice(2));
    mkdirSync(cache);
    const outside = join(keys.base, 'victim-' + Math.random().toString(16).slice(2));
    writeFileSync(outside, 'victim');
    // The old fixed temporary names, planted as links to a file outside.
    for (const name of ['jammy_InRelease.part', 'sha256-' + sha256(packagesGz) + '.part']) symlinkSync(outside, join(cache, name));
    const index = await loadIndexes(options(files, { cache }));
    assert.equal(bindDeb(index, want).source, 'foo');
    assert.equal(readFileSync(outside, 'utf8'), 'victim');
    assert.ok(lstatSync(join(cache, 'jammy_InRelease')).isFile());
    assert.ok(readFileSync(join(cache, 'sha256-' + sha256(packagesGz))).equals(packagesGz));
    assert.deepEqual(readdirSync(cache).filter(name => name.endsWith('.part') && !lstatSync(join(cache, name)).isSymbolicLink()), [],
      'no temporary file is left behind');
  });
  await t.test('a tampered cache is fetched again and a tampered cached InRelease fails', async () => {
    const { files, packagesGz } = archive(keys.sign);
    const cache = join(keys.base, 'cache');
    mkdirSync(cache);
    writeFileSync(join(cache, 'sha256-' + sha256(packagesGz)), 'tampered');
    const fetched = [];
    const index = await loadIndexes(options(files, { cache, fetchBytes: async url => (fetched.push(url), files.get(url)) }));
    assert.ok(fetched.some(url => url.endsWith(sha256(packagesGz))));
    assert.equal(bindDeb(index, want).source, 'foo');
    assert.ok(readFileSync(join(cache, 'sha256-' + sha256(packagesGz))).equals(packagesGz));
    writeFileSync(join(cache, 'jammy_InRelease'), readFileSync(join(cache, 'jammy_InRelease'), 'utf8').replace('Suite: jammy', 'Suite: jammx'));
    await assert.rejects(loadIndexes(options(files, { cache })), /no good signature/);
  });
});

test('cache entries are read without following links and written through exclusive temporary files', { skip: process.platform === 'win32' }, t => {
  const dir = scratch(t);
  assert.equal(readCacheEntry(join(dir, 'absent')), null);
  writeCacheEntry(join(dir, 'entry'), Buffer.from('one'));
  writeCacheEntry(join(dir, 'entry'), Buffer.from('two'));
  assert.equal(readCacheEntry(join(dir, 'entry')).toString(), 'two');
  symlinkSync(join(dir, 'entry'), join(dir, 'link'));
  assert.throws(() => readCacheEntry(join(dir, 'link')), /is a link/);
  assert.deepEqual(readdirSync(dir).sort(), ['entry', 'link']);
  // Writing over a link replaces the link itself, never its target.
  writeCacheEntry(join(dir, 'link'), Buffer.from('three'));
  assert.equal(readFileSync(join(dir, 'entry'), 'utf8'), 'two');
  assert.ok(lstatSync(join(dir, 'link')).isFile());
});

const gdk = 'https://archive.ubuntu.com/ubuntu/pool/main/g/gdk-pixbuf/gdk-pixbuf_2.dsc';
const gcc = 'https://archive.ubuntu.com/ubuntu/pool/main/g/gcc-12/gcc-12_12.dsc';

// A manifest shaped like the AppImage record: gdk-pixbuf with the TIFF loader
// and a typelib package, the TIFF stack, and gcc-12 whose copyright file comes
// from gcc-12-base through Ubuntu's /usr/share/doc/libatomic1 link.
function manifest() {
  return {
    commonLicences: { 'usr/share/common-licenses/GPL-2': hash('gpl') },
    ubuntu: [{
      name: 'foo', version: '1.0-1', packages: ['libfoo1'], sha256: hash('dsc'), source: 'https://archive.ubuntu.com/ubuntu/' + dsc,
      files: { 'usr/lib/libfoo.so.1': hash('bundled'), 'usr/share/doc/libfoo1/copyright': hash('doc') },
    }, {
      name: 'gdk-pixbuf', version: '2', packages: ['gir1.2-gdkpixbuf-2.0', 'libgdk-pixbuf-2.0-0'], sha256: hash('gdk'), source: gdk,
      files: {
        'usr/lib/libgdk_pixbuf-2.0.so.0': hash('gdk.so'), 'usr/lib/girepository-1.0/GdkPixbuf-2.0.typelib': hash('typelib'),
        'usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-tiff.so': hash('loader'),
      },
    }, {
      name: 'tiff', version: '4', packages: ['libtiff5'], sha256: hash('tiff'), source: 'https://archive.ubuntu.com/ubuntu/pool/t.dsc',
      files: { 'usr/lib/libtiff.so.5': hash('t'), 'usr/share/doc/libtiff5/copyright': hash('tc') },
    }, {
      name: 'gcc-12', version: '12', packages: ['gcc-12-base', 'libatomic1'], sha256: hash('gcc'), source: gcc,
      files: { 'usr/lib/libatomic.so.1': hash('atomic'), 'usr/share/doc/libatomic1/copyright': hash('gcc doc') },
    }],
  };
}
const record = (pkg, source, version, url, dscHash, bundled, extra = {}) => ({
  package: pkg + ':amd64', source, sourceVersion: version, sha256: hash('member ' + bundled), bundled: hash(bundled),
  dsc: { sha256: hash(dscHash), url }, ...extra,
});
const foo = (bundled, extra) => record('libfoo1', 'foo', '1.0-1', 'https://archive.ubuntu.com/ubuntu/' + dsc, 'dsc', bundled, extra);
const reportFiles = () => ({
  'usr/lib/libfoo.so.1': foo('bundled'),
  'usr/share/doc/libfoo1/copyright': foo('doc'),
  'usr/lib/libgdk_pixbuf-2.0.so.0': record('libgdk-pixbuf-2.0-0', 'gdk-pixbuf', '2', gdk, 'gdk', 'gdk.so'),
  'usr/lib/girepository-1.0/GdkPixbuf-2.0.typelib': record('gir1.2-gdkpixbuf-2.0', 'gdk-pixbuf', '2', gdk, 'gdk', 'typelib'),
  'usr/lib/libatomic.so.1': record('libatomic1', 'gcc-12', '12', gcc, 'gcc', 'atomic'),
  'usr/share/doc/libatomic1/copyright': record('gcc-12-base', 'gcc-12', '12', gcc, 'gcc', 'gcc doc'),
  'usr/share/common-licenses/GPL-2': { package: 'base-files:amd64', sha256: hash('gpl'), bundled: hash('gpl') },
});
const reportOmitted = () => ({
  'usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-tiff.so': record('libgdk-pixbuf-2.0-0', 'gdk-pixbuf', '2', gdk, 'gdk', 'loader'),
  'usr/lib/libtiff.so.5': record('libtiff5', 'tiff', '4', 'https://archive.ubuntu.com/ubuntu/pool/t.dsc', 'tiff', 't'),
  'usr/share/doc/libtiff5/copyright': record('libtiff5', 'tiff', '4', 'https://archive.ubuntu.com/ubuntu/pool/t.dsc', 'tiff', 'tc'),
});

test('the package report must agree exactly with the packaged source manifest', async t => {
  assert.deepEqual(reconcileManifest(manifest(), reportFiles(), reportOmitted()), []);

  const cases = {
    'which the manifest does not list': (m, f) => { f['usr/lib/libbar.so'] = foo('x', { source: 'bar' }); },
    'manifest does not list usr/lib/libfoo.so.2 under foo': (m, f) => { f['usr/lib/libfoo.so.2'] = foo('x'); },
    'does not list binary package libfoo-extra': (m, f) => { f['usr/lib/libfoo.so.1'].package = 'libfoo-extra:amd64'; },
    'differs from the signed Sources index': m => { m.ubuntu[0].sha256 = hash('other'); },
    'usr/lib/libfoo.so.1 bundler bytes differ from the manifest pin': (m, f) => { f['usr/lib/libfoo.so.1'].bundled = hash('changed'); },
    'manifest file usr/share/doc/libfoo1/copyright is neither in the image nor omitted by its owner': (m, f) => {
      delete f['usr/share/doc/libfoo1/copyright'];
    },
    'common licence usr/share/common-licenses/GPL-2 differs': (m, f) => { f['usr/share/common-licenses/GPL-2'].sha256 = hash('edited'); },
    'common licence usr/share/common-licenses/GPL-3 missing': m => { m.commonLicences['usr/share/common-licenses/GPL-3'] = hash('3'); },
    'manifest package libfoo-doc owns no file shipped or omitted under foo': m => { m.ubuntu[0].packages.push('libfoo-doc'); },
    'manifest foo lists a binary package twice': m => { m.ubuntu[0].packages.push('libfoo1'); },
    // Regressions for the independent review of 0ed2a0f: an omission in a
    // source no longer excuses its other packages or a bogus one.
    'manifest package gir1.2-gdkpixbuf-2.0 owns no file shipped or omitted under gdk-pixbuf': (m, f) => {
      delete f['usr/lib/girepository-1.0/GdkPixbuf-2.0.typelib'];
      delete m.ubuntu[1].files['usr/lib/girepository-1.0/GdkPixbuf-2.0.typelib'];
    },
    'manifest package bogus-package owns no file shipped or omitted under gdk-pixbuf': m => { m.ubuntu[1].packages.push('bogus-package'); },
    'manifest package bogus-tiff owns no file shipped or omitted under tiff': m => { m.ubuntu[2].packages.push('bogus-tiff'); },
    // The omitted files themselves are bound to their real owner.
    'manifest file usr/lib/libtiff.so.5 is neither in the image nor omitted by its owner': (m, f, o) => { delete o['usr/lib/libtiff.so.5']; },
    'manifest tiff does not list binary package libtiff-tools, which owns omitted usr/lib/libtiff.so.5': (m, f, o) => {
      o['usr/lib/libtiff.so.5'].package = 'libtiff-tools:amd64';
    },
    'omitted usr/lib/libtiff.so.5 comes from source jbigkit 2.1, which the manifest does not list': (m, f, o) => {
      Object.assign(o['usr/lib/libtiff.so.5'], { source: 'jbigkit', sourceVersion: '2.1' });
    },
    'manifest does not list usr/lib/libtiff.so.5 under gdk-pixbuf': (m, f, o) => {
      o['usr/lib/libtiff.so.5'] = record('libgdk-pixbuf-2.0-0', 'gdk-pixbuf', '2', gdk, 'gdk', 't');
    },
    'usr/lib/libtiff.so.5 bundler bytes differ from the manifest pin': (m, f, o) => { o['usr/lib/libtiff.so.5'].bundled = hash('x'); },
    'usr/lib/libtiff.so.5 is both shipped and omitted': (m, f, o) => { f['usr/lib/libtiff.so.5'] = o['usr/lib/libtiff.so.5']; },
    // gcc-12-base owns the libatomic1 copyright file on Ubuntu.
    'manifest gcc-12 does not list binary package gcc-12-base, which owns shipped usr/share/doc/libatomic1/copyright': m => {
      m.ubuntu[3].packages = ['libatomic1'];
    },
  };
  for (const [message, mutate] of Object.entries(cases)) {
    await t.test(message, () => {
      const m = manifest(), f = reportFiles(), o = reportOmitted();
      mutate(m, f, o);
      const problems = reconcileManifest(m, f, o);
      assert.ok(problems.some(problem => problem.includes(message)), problems.join('\n'));
    });
  }
});

test('the provenance manifest names exactly what a record update would change', () => {
  assert.deepEqual(provenanceManifest(manifest(), reportFiles(), reportOmitted()), []);
  const m = manifest();
  m.ubuntu[3].packages = ['libatomic1'];
  m.ubuntu[1].packages.push('bogus-package');
  const changes = provenanceManifest(m, reportFiles(), reportOmitted());
  assert.deepEqual(changes.map(change => [change.name, change.addPackages, change.removePackages]), [
    ['gcc-12', ['gcc-12-base'], []],
    ['gdk-pixbuf', [], ['bogus-package']],
  ]);
  assert.deepEqual(changes[0].owners['gcc-12-base'], { shipped: ['usr/share/doc/libatomic1/copyright'], omitted: [] });
  assert.deepEqual(changes[1].owners['libgdk-pixbuf-2.0-0'].omitted, ['usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/libpixbufloader-tiff.so']);
});
