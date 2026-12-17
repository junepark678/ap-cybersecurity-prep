import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { sha256 } from '../native-inventory-policy.mjs';
import { components, loader, nsis, template, utils } from './windows-inputs.mjs';
import { archiveTool, packages, retrieveNotices, saveForReview } from './windows-notice-inputs.mjs';

test('Windows uses the system libarchive executable even when Git precedes it on PATH', () => {
  const root = 'D:\\Windows';
  assert.equal(archiveTool('win32', root), join(root, 'System32', 'tar.exe'));
  assert.equal(archiveTool('linux'), 'bsdtar');
  assert.equal(archiveTool('darwin'), 'tar');
});

test('the review covers exactly the five inventory candidates and no bootstrapper', () => {
  assert.deepEqual(packages.map(item => item.name), [nsis, utils, template, loader]);
  assert.deepEqual(packages.flatMap(item => item.notices), Object.values(components).flatMap(item => item.notices));
  assert.deepEqual(packages.flatMap(item => item.notices.map(([file]) => item.root + file)), [
    'nsis-3.13/COPYING', 'LICENSE_MIT', 'tauri-bundler-2.11.1/LICENSE-MIT', 'LICENSE.txt', 'NOTICE.txt',
  ]);
  assert.equal(packages[1].plugin.url,
    'https://raw.githubusercontent.com/tauri-apps/nsis-tauri-utils/0e7fc3e4bb8abef88a58c2f8a0644c75bf4334ab/LICENSE_MIT');
});

// Exercise the real archive reader offline with synthetic bytes only.
function fixture(context) {
  const cwd = mkdtempSync(join(tmpdir(), 'notice inputs '));
  context.after(() => rmSync(cwd, { recursive: true, force: true }));
  const sources = structuredClone(packages);
  const downloads = new Map();
  const files = new Map();
  function pack(item, members) {
    const format = item.name === template ? ['-z'] : ['--format=zip'];
    execFileSync(archiveTool(), [...format, '-cf', 'fixture.archive', ...members], { cwd });
    const archive = readFileSync(join(cwd, 'fixture.archive'));
    item.sha256 = sha256(archive);
    downloads.set(item.archive, archive);
  }
  for (const item of sources) {
    item.notices = item.notices.map(([file]) => {
      const text = 'fixture ' + file + '\nsecond line\n';
      const bytes = Buffer.from(text);
      files.set(file, bytes);
      let packed = bytes;
      if (item.plugin) {
        downloads.set(item.plugin.url, bytes);
        packed = Buffer.from(text.replaceAll('\n', '\r\n'));
        item.plugin.zipSize = packed.length;
        item.plugin.zipSha256 = sha256(packed);
      }
      const path = join(cwd, item.root, file);
      mkdirSync(dirname(path), { recursive: true });
      writeFileSync(path, packed);
      return [file, 'fixture ', bytes.length, sha256(bytes)];
    });
    pack(item, item.notices.map(([file]) => item.root + file));
  }
  const run = () => retrieveNotices(url => downloads.get(url), sources);
  return { sources, downloads, files, pack, run };
}

test('only raw candidates enter the review directory and only provenance enters the report', async context => {
  const { run, files, sources } = fixture(context);
  const result = await run();
  assert.deepEqual(result.files, files);
  assert.equal(result.report.status, 'unverified');
  assert.equal(result.report.inputs.length, 5);
  const manifest = JSON.stringify(result.report);
  assert.ok(!manifest.includes('fixture'));
  assert.throws(() => saveForReview(result.files, manifest, import.meta.dirname), /outside the repository/);
  const dir = saveForReview(result.files, manifest);
  context.after(() => rmSync(dir, { recursive: true, force: true }));
  assert.deepEqual(readdirSync(dir).sort(), [...files.keys(), 'provenance.json'].sort());
  assert.equal(readFileSync(join(dir, 'provenance.json'), 'utf8'), manifest);
  for (const input of result.report.inputs) {
    const item = sources.find(item => item.name === input.name);
    assert.deepEqual(readFileSync(join(dir, input.file)), files.get(input.file));
    assert.equal(input.archive, item.archive);
    assert.equal(input.archiveSha256, item.sha256);
    assert.equal(input.member, item.root + input.file);
    assert.equal(input.sha256, sha256(files.get(input.file)));
    assert.equal(input.size, files.get(input.file).length);
    assert.equal(input.sourceFile, item.plugin?.url);
    assert.equal(input.memberSha256, item.plugin?.zipSha256);
    assert.equal(input.approval, undefined);
  }
});

test('reject missing downloads and bad archive hashes before extraction', async context => {
  const { run, sources, downloads } = fixture(context);
  const { archive } = sources[0];
  downloads.delete(archive);
  await assert.rejects(run(), /missing input .*nsis-3.13.zip/);
  downloads.set(archive, Buffer.from('not an archive'));
  await assert.rejects(run(), /nsis-3.13.zip: unexpected SHA-256/);
});

test('a matching package cannot excuse missing, duplicate or changed notice inputs', async context => {
  const { run, sources, pack } = fixture(context);
  const sdk = sources.at(-1);
  for (const members of [['LICENSE.txt'], ['LICENSE.txt', 'NOTICE.txt', 'NOTICE.txt']]) {
    pack(sdk, members);
    await assert.rejects(run(), /missing or duplicate member NOTICE.txt/);
  }
  pack(sdk, ['LICENSE.txt', 'NOTICE.txt']);
  sdk.notices[1][2]++;
  await assert.rejects(run(), /NOTICE.txt: unexpected size/);
  sdk.notices[1][2]--;
  sdk.notices[1][3] = '0'.repeat(64);
  await assert.rejects(run(), /NOTICE.txt: unexpected SHA-256/);
  sdk.notices.pop();
  await assert.rejects(run(), /expected five/);
});

test('the plugin requires both fingerprints and the exact CRLF relationship', async context => {
  const { run, sources, downloads } = fixture(context);
  const item = sources[1];
  const { url } = item.plugin;
  const other = Buffer.from(downloads.get(url));
  other[other.length - 2] ^= 1;
  downloads.delete(url);
  await assert.rejects(run(), /missing input .*LICENSE_MIT/);
  downloads.set(url, other);
  await assert.rejects(run(), /LICENSE_MIT: unexpected SHA-256/);
  item.notices[0][3] = sha256(other);
  await assert.rejects(run(), /differs from source beyond line endings/);
  item.plugin.zipSha256 = '0'.repeat(64);
  await assert.rejects(run(), /LICENSE_MIT: unexpected SHA-256/);
});
