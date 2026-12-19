import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { inspectBundle, loadLinuxPolicy } from './native-inventory-bundle.mjs';
import { defaultPolicy } from './native-inventory.mjs';
import { loadPolicy, sha256 } from './native-inventory-policy.mjs';

const linux = new URL('./native-inventory-linux/', import.meta.url);
const read = file => readFile(new URL(file, linux));
const record = JSON.parse(await read('policy.json'));
const sources = await read('appimage-review.json');
const review = JSON.parse(sources);
const copyright = 'usr/share/doc/practice-exam/copyright';
const index = 'usr/share/doc/practice-exam/SOURCES.json';
const reader = 'usr/share/doc/practice-exam/COMMON-LICENSES.txt';
const readerBytes = await read('appimage-common-licenses.txt');
const plugin = 'usr/lib/Practice Exam/gstreamer-1.0/libgsttauriasset.so';

// Snapshot the hashes walkTree would see without storing third-party binaries.
function trees(format) {
  const table = {};
  for (const item of record.components.filter(item => item.formats.includes(format))) Object.assign(table, item.files);
  if (format === 'appimage') {
    for (const item of [...review.ubuntu, review.gtk]) Object.assign(table, item.files);
    Object.assign(table, review.commonLicences, { [index]: sha256(sources), [reader]: sha256(readerBytes) });
  }
  const tree = () => new Map(Object.entries(table).map(([name, hash]) => [name, { hash }]));
  return { payload: tree(), installed: tree() };
}

test('the Linux overlay adds only the pinned notices, licence texts and indexes', async () => {
  const config = JSON.parse(await read('../../src-tauri/tauri.linux.conf.json'));
  const from = '../scripts/native-inventory-linux/';
  assert.deepEqual(config, { bundle: { linux: {
    deb: { files: { ['/' + copyright]: from + 'gst-plugin-tauri.txt' } },
    appimage: { files: {
      ['/' + copyright]: from + 'appimage-notices.txt', ['/' + index]: from + 'appimage-review.json',
      ['/' + reader]: from + 'appimage-common-licenses.txt',
      ...Object.fromEntries(Object.keys(review.commonLicences).map(name => ['/' + name, '/' + name])),
    } },
  } } });
  for (const item of record.components) {
    const file = config.bundle.linux[item.formats[0]].files['/' + copyright];
    const bytes = await read(file.slice(from.length));
    assert.deepEqual(item.copyright, [{ path: copyright, sha256: sha256(bytes) }]);
    assert.match(bytes.toString(), /Permission is hereby granted/);
    assert.match(item.source, /^https:\/\/github\.com\/.+\/[0-9a-f]{40}(?:\/|$)/);
  }
  const pluginNotice = (await read('gst-plugin-tauri.txt')).toString();
  assert.ok(pluginNotice.includes(record.components.find(item => item.name === 'gst-plugin-tauri').files[plugin]));
  assert.equal(pluginNotice.match(/^https:\/\/static\.crates\.io\/.+\.crate\nSHA-256 [0-9a-f]{64}$/gm)?.length, 32);
});

test('the reader lists the regular Jammy files separately from Jammy aliases and Pango spellings', () => {
  const names = ['Apache-2.0', 'Artistic', 'CC0-1.0', 'GFDL-1.2', 'GFDL-1.3', 'GPL-1', 'GPL-2', 'GPL-3',
    'LGPL-2', 'LGPL-2.1', 'LGPL-3', 'MPL-1.1', 'MPL-2.0'];
  assert.deepEqual(Object.keys(review.commonLicences).sort(), names.map(name => 'usr/share/common-licenses/' + name));
  const [regular, aliases] = readerBytes.toString().split('\nJammy aliases\n');
  const [jammy, pango] = aliases.split('\nPango spellings\n');
  const rows = section => section.split('\n').filter(line => line.includes('common-licenses/')).map(line => line.split(/ +/));
  assert.deepEqual(rows(regular), names.map(name => [name, '../../common-licenses/' + name]));
  assert.deepEqual(rows(jammy), [['GPL', '../../common-licenses/GPL-3'], ['LGPL', '../../common-licenses/LGPL-3']]);
  assert.deepEqual(rows(pango), [['GPL-2.0', '../../common-licenses/GPL-2'], ['GPL-3.0', '../../common-licenses/GPL-3']]);
});

test('both AppImage trees reject altered reader mappings, missing texts and links replacing regular files', async () => {
  const policy = await loadPolicy(defaultPolicy);
  const files = trees('appimage');
  const changed = readerBytes.toString().replace('GPL-2.0', 'GPL-3.0');
  const missing = 'usr/share/common-licenses/GFDL-1.2';
  const linked = 'usr/share/common-licenses/MPL-1.1';
  const altered = 'usr/share/common-licenses/CC0-1.0';
  for (const tree of Object.values(files)) {
    tree.set(reader, { hash: sha256(changed) });
    tree.delete(missing);
    tree.set(linked, { link: true, hash: 'link:' + sha256('MPL-2.0') });
    tree.set(altered, { hash: sha256('edited') });
  }
  const problems = [];
  await loadLinuxPolicy(policy, 'appimage', files, problems);
  for (const root of ['payload', 'installed']) {
    for (const path of [reader, missing, linked, altered]) {
      const prefix = root + '/' + path + ': expected SHA-256';
      assert.ok(problems.some(message => message.startsWith(prefix)), prefix);
    }
  }
});

test('Jammy supplemental notices retain the original package members byte for byte', async () => {
  const notice = await read('appimage-notices.txt');
  for (const [pkg, size, hash] of [
    ['base-files', 1228, 'cdb5461d8515002d0fe3babb764eec3877458b20f4e4bb16219f62ea953afeea'],
    ['gir1.2-ayatanaappindicator3-0.1', 9126, '0f4cc75d3bc34b60bea1644c635c047ec39584c87cc0fcb5de72e13120229550'],
    ['libpcre3', 2765, 'ac9276490d2fa167442ae1aae33926514ad10c8886baa40046c5e367fccc5938'],
  ]) {
    const heading = Buffer.from('\n' + pkg + '\n\n');
    const offset = notice.indexOf(heading);
    assert.ok(offset >= 0, pkg);
    const start = offset + heading.length;
    assert.equal(sha256(notice.subarray(start, start + size)), hash, pkg);
  }
});

test('deb pins its plugin in both trees and gets only GTK and WebKitGTK from Depends', async () => {
  const policy = await loadPolicy(defaultPolicy);
  const files = trees('deb');
  const problems = [];
  const result = await loadLinuxPolicy(policy, 'deb', files, problems);
  assert.deepEqual(problems, []);
  assert.deepEqual(result.policy.osProvided.filter(item => item.formats.includes('deb')).map(item => item.package),
    ['libwebkit2gtk-4.1-0', 'libgtk-3-0']);
  const components = result.policy.components.filter(item => item.formats.includes('deb'));
  assert.deepEqual(components.map(item => item.files), [[plugin]]);
  assert.deepEqual(components[0].copyright.map(item => item.root), ['payload', 'installed']);
  assert.equal(result.pending.size, 0);

  files.payload.set(plugin, { hash: sha256('changed') });
  files.installed.delete(plugin);
  await loadLinuxPolicy(policy, 'deb', files, problems);
  assert.equal(problems.length, 2);
  assert.match(problems[0], /payload\/.*libgsttauriasset\.so: expected SHA-256/);
  assert.match(problems[1], /installed\/.*libgsttauriasset\.so: .*no file/);
});

test('pending records never hide mutations or unexpected files in the default inventory', async t => {
  const root = await mkdtemp(join(tmpdir(), 'appimage-review-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await mkdir(join(root, 'usr/lib'), { recursive: true });
  await mkdir(join(root, 'apprun-hooks'));
  const altered = Buffer.from('\x7fELFaltered');
  await writeFile(join(root, 'usr/lib/libjbig.so.0'), altered);
  await writeFile(join(root, 'usr/lib/other.so'), Buffer.from('\x7fELFother'));
  await writeFile(join(root, 'apprun-hooks/extra.sh'), '#!/bin/sh\n');
  const problems = [];
  const result = await inspectBundle({
    policy: await loadPolicy(defaultPolicy), policyDir: import.meta.dirname,
    format: 'appimage', shell: { name: 'shell', version: '1' }, native: { hash: sha256('native') },
    bundle: { name: 'shell.AppImage', hash: sha256('runtime'), type: 'ELF' },
    trees: { payload: root, installed: root }, problems,
  });
  assert.ok(!result.binaries.has(sha256(altered)));
  for (const message of ['pending review', 'exactly one reviewed launcher', 'unreviewed binary payload/usr/lib/libjbig.so.0',
    'unreviewed binary installed/usr/lib/other.so', 'unreviewed AppImage hook or data file payload/apprun-hooks/extra.sh']) {
    assert.ok(problems.some(problem => problem.includes(message)), message);
  }
});

test('exact Jammy evidence remains pending and cannot approve any library or the runtime', async () => {
  const policy = await loadPolicy(defaultPolicy);
  const files = trees('appimage');
  const problems = [];
  const { policy: checked, pending } = await loadLinuxPolicy(policy, 'appimage', files, problems);
  assert.equal(problems.length, 1);
  assert.match(problems[0], /pending review.*libfuse.*94 Ubuntu/);
  assert.deepEqual(checked.components.filter(item => item.formats.includes('appimage')).map(item => item.files),
    [['AppRun.wrapped'], ['AppRun'], ['usr/lib/libapcy-webkit-paths.so']]);
  assert.ok(!checked.osProvided.some(item => item.formats.includes('appimage')));
  assert.equal([...pending.keys()].filter(name => name.endsWith('/copyright')).length, 95);
  assert.ok(!review.ubuntu.some(item => item.name === 'jbigkit'));
  assert.ok(!pending.has('usr/lib/libjbig.so.0'));
  const base = review.ubuntu.find(item => item.name === 'base-files');
  assert.equal(base.version, '12ubuntu4.7');
  assert.deepEqual(base.packages, ['base-files']);
  assert.deepEqual(base.files, review.commonLicences);
  assert.ok(!pending.has(reader));
  assert.equal(review.launcher.dependencies.length, 6);
  for (const item of review.ubuntu) {
    assert.ok(item.packages.length && Object.keys(item.files).length);
    assert.match(item.source, /^https:\/\/archive\.ubuntu\.com\/ubuntu\/pool\/.+\.dsc$/);
    assert.match(item.sha256, /^[a-f0-9]{64}$/);
  }

  files.installed.delete(index);
  files.payload.delete('usr/share/common-licenses/LGPL-2.1');
  files.payload.set('usr/lib/libgdk_pixbuf-2.0.so.0', { hash: sha256('changed') });
  files.installed.delete('usr/lib/libapcy-webkit-paths.so');
  files.installed.set('AppRun', { hash: sha256('changed wrapper') });
  const changed = [];
  await loadLinuxPolicy(policy, 'appimage', files, changed);
  for (const name of [index, 'LGPL-2.1', 'libgdk_pixbuf-2.0.so.0', 'libapcy-webkit-paths.so', 'AppRun']) {
    assert.ok(changed.some(message => message.includes(name + ': expected SHA-256')), name);
  }
});

test('pending launcher records the original x86_64 build and installed Alpine revisions', () => {
  const { build, dependencies, sha256: runtime } = review.launcher;
  assert.equal(review.status, 'pending');
  assert.equal(runtime, '617aa77314d57c8b8e4fae9c3f0b35af7b30d5529cb69e98f64f92510ed98a46');
  assert.equal(build.artifactId, 12218723981);
  assert.equal(build.artifactSha256, '2846e576967ab10660a48a0d038bdd0ffe35267eef00f64a74839e841bc1d5b3');
  assert.equal(build.logSha256, 'b7ef27950ff358619a262a8ce0afc12960d19c2351d0feae4748e2abc1dc871b');
  assert.match(build.command, /-static-pie runtime\.c -lsquashfuse -lsquashfuse_ll -lzstd -lz -lfuse3 -lmimalloc -o runtime$/);
  const alpine = dependencies.filter(item => item.package);
  assert.deepEqual(alpine.map(item => [item.name, item.package, item.version]), [
    ['musl', 'musl-dev', '1.2.5-r11'],
    ['libzstd', 'zstd-static', '1.5.6-r2'],
    ['zlib', 'zlib-static', '1.3.2-r1'],
    ['mimalloc', 'mimalloc2-dev', '2.1.7-r0'],
  ]);
  for (const item of alpine) {
    assert.ok(item.source.includes('/8f01bd5af18e4f66b7df105bdd7cab10de2ee1fa/'));
    assert.match(item.recipeSha256, /^[a-f0-9]{64}$/);
    assert.match(item.review, /pending/);
  }
});

test('matching changes to launcher evidence in both packaged indexes fail the source pin', async () => {
  const policy = await loadPolicy(defaultPolicy);
  for (const alter of [
    launcher => { launcher.build.artifactSha256 = sha256('another ZIP'); },
    launcher => { launcher.build.command = launcher.build.command.replace(' -lmimalloc', ''); },
    launcher => { launcher.dependencies.find(item => item.name === 'musl').version = '1.2.5-r12'; },
    launcher => { launcher.dependencies = launcher.dependencies.filter(item => item.name !== 'mimalloc'); },
  ]) {
    const copy = structuredClone(review);
    alter(copy.launcher);
    const hash = sha256(JSON.stringify(copy, null, 2) + '\n');
    const files = trees('appimage');
    for (const tree of Object.values(files)) tree.set(index, { hash });
    const problems = [];
    await loadLinuxPolicy(policy, 'appimage', files, problems);
    for (const root of ['payload', 'installed']) {
      assert.ok(problems.some(message => message.includes(root + '/' + index + ': expected SHA-256')), root);
    }
  }
});
