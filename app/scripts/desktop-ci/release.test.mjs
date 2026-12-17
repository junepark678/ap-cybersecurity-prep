import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { checksums, one } from './install.mjs';
import { checkCatalogue, checkPackedNotices, checkPage } from './release.mjs';

const page = {
  title: 'Practice Exam', origin: 'tauri://localhost', items: 0, catalogue: { schema_version: 1, exams: [] },
  lines: ['Available practice exams', 'The exam catalogue could not be loaded.',
    'The exam catalogue is invalid at exams: the value is outside the allowed size or range.'],
};

test('require the specific empty catalogue both in dist and in the installed app', () => {
  const registration = data => '(function(r){r.catalog=JSON.parse(' + JSON.stringify(JSON.stringify(data)) +
    ');})(self.APCY_DATA=self.APCY_DATA||{});';
  checkCatalogue(registration(page.catalogue));
  assert.throws(() => checkCatalogue(''));
  assert.throws(() => checkCatalogue(registration({ schema_version: 1, exams: [{ id: 'fx-mini' }] })));
  checkPage(page, 'linux');
  checkPage({ ...page, origin: 'https://tauri.localhost' }, 'win32');
  for (const defect of [
    { title: 'wrong' }, { origin: 'http://localhost' }, { catalogue: null }, { items: 1 },
    { catalogue: { schema_version: 2, exams: [] } }, { lines: [] }, { lines: page.lines.slice(0, 2) },
    { lines: [...page.lines, 'Development fixtures'] },
  ]) assert.throws(() => checkPage({ ...page, ...defect }, 'linux'));
});

test('fail on missing or ambiguous files and mismatched or absent notices', context => {
  const root = mkdtempSync(join(tmpdir(), 'test packages '));
  context.after(() => rmSync(root, { recursive: true, force: true }));
  const name = 'THIRD-PARTY-LICENSES.txt';
  const find = () => one(root, '**/' + name);
  assert.throws(find);
  const combined = 'Web licences\nRust licences\n';
  const rust = 'Rust licences\n';
  mkdirSync(join(root, 'Practice Exam'));
  writeFileSync(join(root, 'Practice Exam', name), combined);
  checkPackedNotices(combined, rust, find());
  assert.throws(() => checkPackedNotices(combined, '', find()));
  assert.throws(() => checkPackedNotices('Web licences\n', rust, find()));
  assert.throws(() => checkPackedNotices('different\n' + rust, rust, find()));
  writeFileSync(join(root, name), combined);
  assert.throws(find);
});

test('checksum lists cover nested evidence, keep spaces and change with package bytes', context => {
  const root = mkdtempSync(join(tmpdir(), 'manifest '));
  context.after(() => rmSync(root, { recursive: true, force: true }));
  assert.throws(() => checksums(root, '**/*'));
  mkdirSync(join(root, 'evidence'));
  writeFileSync(join(root, 'evidence/scan.json'), '{}');
  writeFileSync(join(root, 'Practice Exam.deb'), 'abc');
  const manifest = checksums(root, '**/*');
  assert.equal(manifest, 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  Practice Exam.deb\n' +
    '44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a  evidence/scan.json\n');
  writeFileSync(join(root, 'Practice Exam.deb'), 'changed');
  assert.notEqual(checksums(root, '**/*'), manifest);
});
