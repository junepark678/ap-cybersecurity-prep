import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { brotliCompressSync } from 'node:zlib';
import { fakePng } from '../../desktop-smoke/fake-app.mjs';
import { text } from '../../src/text/catalogue.ts';
import { releasedIds } from '../released.ts';
import { checksums, one } from './install.mjs';
import { checkCatalogue, checkEmbedded, checkPackedNotices, checkPage, expectedPage, verifyWindow } from './release.mjs';

const ids = ['exam-3', 'exam-1'];
const registration = (key, data) => '(function(r){r' + key + '=JSON.parse(' + JSON.stringify(JSON.stringify(data)) +
  ');})(self.APCY_DATA=self.APCY_DATA||{});\n';

function fixture(context, selected) {
  const root = mkdtempSync(join(tmpdir(), 'desktop release '));
  context.after(() => rmSync(root, { recursive: true, force: true }));
  const dist = join(root, 'dist');
  const manifest = join(root, 'exams/released.yaml');
  mkdirSync(join(root, 'exams'));
  writeFileSync(manifest, JSON.stringify({ exams: selected }));
  mkdirSync(join(dist, 'exams'), { recursive: true });
  writeFileSync(join(dist, 'index.html'), '<title>Practice Exam</title>');
  writeFileSync(join(dist, 'app.js'), '/* synthetic */');
  const packages = [];
  const figures = new Map();
  const exams = selected.map((id, order) => {
    const hash = String(order + 1).repeat(64);
    const title = 'Synthetic “' + id + '”';
    const header = { exam_hash: hash, schema_version: 1 };
    const questions = { ...header, exam: id, title, section1: { questions: Array.from({ length: 60 }, (_, i) => i) } };
    const answers = { key: id };
    packages.push({ ...questions, answers });
    for (const [kind, payload] of Object.entries({ questions, answers })) {
      const key = '["' + id + '/' + kind + '"]';
      writeFileSync(join(dist, 'exams', id + '.' + kind + '.js'),
        registration(key, { format: 1, ...header, kind, exam_id: id, payload }));
    }
    return { id, order, title, hash, question_count: 60, questions: 'exams/' + id + '.questions.js',
      answers: 'exams/' + id + '.answers.js' };
  });
  const catalogue = { schema_version: 1, exams };
  const file = join(dist, 'exams/catalog.js');
  writeFileSync(file, registration('.catalog', catalogue));
  const check = async () => checkCatalogue(dist, await releasedIds(root), { packages, figures });
  return { root, dist, file, manifest, catalogue, figures, check };
}

test('empty means a single registered empty list, with no stale exam scripts', async context => {
  const { dist, file, catalogue, check } = fixture(context, []);
  assert.deepEqual((await check()).catalogue, catalogue);
  const good = readFileSync(file, 'utf8');
  for (const source of ['', good + good, '/*' + good + '*/', registration('.catalog', { ...catalogue, schema_version: 2 }),
    registration('.catalog', { ...catalogue, exams: [{ id: 'fx-mini' }] })]) {
    writeFileSync(file, source);
    await assert.rejects(check);
  }
  writeFileSync(file, good);
  writeFileSync(join(dist, 'exams/exam-1.answers.js'), 'stale');
  await assert.rejects(check, /unexpected release file/);
});

test('manifest order, package metadata and both data scripts must agree exactly', async context => {
  const { dist, file, manifest, catalogue, check } = fixture(context, ids);
  assert.deepEqual((await check()).catalogue, catalogue);
  writeFileSync(manifest, 'exams: [exam-1, exam-3]');
  await assert.rejects(check, /manifest order/);
  writeFileSync(manifest, JSON.stringify({ exams: ids }));
  const [first, second] = catalogue.exams;
  for (const exams of [[second, first], [first], [first, first], [], [first, second, first],
    ...[{ hash: second.hash }, { title: 'Practice Exam 3' }, { order: 1 }, { question_count: 59 },
      { answers: second.answers }, { questions: second.questions }, { extra: true }]
      .map(change => [{ ...first, ...change }, second])]) {
    writeFileSync(file, registration('.catalog', { ...catalogue, exams }));
    await assert.rejects(check, /differs from compiled/);
  }
  writeFileSync(file, registration('.catalog', catalogue));
  for (const script of [first.questions, second.answers]) {
    const path = join(dist, script);
    const good = readFileSync(path, 'utf8');
    writeFileSync(path, good.replace(/[12]{64}/, '0'.repeat(64)));
    await assert.rejects(check, /differs from compiled/);
    rmSync(path);
    await assert.rejects(check, /missing release files/);
    writeFileSync(path, good);
  }
  writeFileSync(join(dist, 'index.html'), '<title>Wrong</title>');
  await assert.rejects(check, /Practice Exam/);
});

test('installed bytes must contain exactly the verified scripts and figures, even with stale build outputs', async context => {
  const { root, dist, figures, check } = fixture(context, ids);
  const figure = 'exam-3/figures/one.svg';
  figures.set(figure, Buffer.from('<svg/>'));
  mkdirSync(join(dist, 'exams/exam-3/figures'), { recursive: true });
  writeFileSync(join(dist, 'exams', figure), 'wrong');
  await assert.rejects(check, /wrong release figure/);
  writeFileSync(join(dist, 'exams', figure), figures.get(figure));
  const { hashes } = await check();
  const assets = join(root, 'practice-exam/123/out/tauri-codegen-assets');
  mkdirSync(assets, { recursive: true });
  const native = join(root, 'executable');
  const encoded = Object.keys(hashes).map((name, i) => {
    const bytes = brotliCompressSync(readFileSync(join(dist, name)));
    writeFileSync(join(assets, i + name.slice(name.lastIndexOf('.'))), bytes);
    return bytes;
  });
  const stale = brotliCompressSync('stale');
  writeFileSync(join(assets, 'stale.js'), stale);
  writeFileSync(native, Buffer.concat(encoded));
  checkEmbedded(native, root, hashes);
  writeFileSync(native, Buffer.concat([...encoded, stale]));
  assert.throws(() => checkEmbedded(native, root, hashes), /unexpected embedded/);
  writeFileSync(native, Buffer.concat(encoded.slice(0, -1)));
  assert.throws(() => checkEmbedded(native, root, hashes), /missing embedded/);
});

for (const selected of [[], ids]) {
  test('installed launch checks the registered data and the visible page for ' + selected.length + ' exams', context => {
    const { catalogue } = fixture(context, selected);
    const expected = expectedPage(catalogue);
    const lines = selected.length ? [
      'Practice Exam', text.homePrivacy, text.homeStorage, 'Available practice exams', text.examsLead,
      ...[3, 1].flatMap(n => ['Practice Exam ' + n, '60 multiple-choice questions and a written section', 'Choose', 'Not started']),
      text.filesHeading, text.filesLead, text.importAttempt,
    ] : ['Available practice exams', 'The exam catalogue could not be loaded.',
      'The exam catalogue is invalid at exams: the value is outside the allowed size or range.'];
    for (const [platform, origin] of [['linux', 'tauri://localhost'], ['win32', 'https://tauri.localhost']]) {
      const page = { title: 'Practice Exam', origin, items: selected, catalogue, lines, alerts: selected.length ? 0 : 1 };
      checkPage(page, platform, expected);
      const defects = [
        { title: 'wrong' }, { origin: 'http://localhost' }, { catalogue: null }, { items: ['fx-mini'] },
        { catalogue: { schema_version: 2, exams: [] } }, { lines: [] }, { lines: lines.slice(0, -1) },
        { lines: [...lines, 'Development fixtures'] }, { alerts: 1 - page.alerts },
      ];
      if (selected.length) defects.push(
        { items: selected.toReversed() }, { catalogue: { ...catalogue, exams: catalogue.exams.toReversed() } },
        { catalogue: { ...catalogue, exams: catalogue.exams.map(e => ({ ...e, hash: 'a'.repeat(64) })) } },
        { lines: lines.with(5, 'Practice Exam 1') }, { lines: lines.with(6, '8 questions') },
        { lines: lines.with(7, 'Loading') }, { lines: lines.with(8, 'Completed') },
      );
      for (const defect of defects) assert.throws(() => checkPage({ ...page, ...defect }, platform, expected));
    }
  });
}

test('Mac text evidence requires the entire ordered list, including every count and action', {
  skip: process.platform !== 'darwin',
}, context => {
  const { root, catalogue } = fixture(context, ['exam-3', 'exam-1', 'exam-4', 'exam-2', 'exam-5']);
  const probe = join(root, 'match');
  const source = fileURLToPath(new URL('./mac-launch.swift', import.meta.url));
  execFileSync('xcrun', ['swiftc', '-D', 'TEST_MATCHER', source, '-o', probe]);
  const check = (lines, samples, expected) => {
    const input = JSON.stringify(samples.map(sample => sample.join('\n')));
    const output = execFileSync(probe, [root, 'test', ...lines], { input, encoding: 'utf8' });
    assert.deepEqual(output.trim().split('\n'), expected.map(String));
  };
  const { lines } = expectedPage(catalogue);
  check(lines, [lines, lines.with(6, lines[7]).with(7, lines[6]), [], lines.slice(0, 17),
    lines.with(5, lines[9]).with(9, lines[5]), lines.with(6, '8 questions'), lines.with(7, ''),
    [...lines, ...lines.slice(5, 9)]], [true, true, false, false, false, false, false, false]);
  const empty = expectedPage({ schema_version: 1, exams: [] }).lines;
  check(empty, [empty, [], empty.slice(0, 2), lines], [true, false, false, false]);
});

test('wait for the first paint and fail a persistently blank release despite a complete DOM', async context => {
  const { root, catalogue } = fixture(context, ids);
  const expected = expectedPage(catalogue);
  const blank = fakePng({ blank: true });
  const painted = fakePng({ blank: false });
  const frames = [blank, painted];
  const client = {
    execute: async () => ({ ...expected, origin: 'tauri://localhost' }),
    screenshot: async () => frames.shift() ?? blank,
  };
  await verifyWindow(client, 'deb', root, 'linux', expected);
  assert.deepEqual(readFileSync(join(root, 'deb-window.png')), painted);
  let now = Date.now();
  context.mock.method(Date, 'now', () => now += 16_000);
  await assert.rejects(verifyWindow(client, 'appimage', root, 'linux', expected), /blank release window/);
  assert.deepEqual(readFileSync(join(root, 'appimage-window.png')), blank);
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
