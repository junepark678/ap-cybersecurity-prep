import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { brotliCompressSync } from 'node:zlib';
import { fakePng } from '../../desktop-smoke/fake-app.mjs';
import { text } from '../../src/text/catalogue.ts';
import { releasedIds } from '../released.ts';
import { checksums, one } from './install.mjs';
import { checkCatalogue, checkEmbedded, checkPackedNotices, checkPage, expectedPage, verifyWindow } from './release.mjs';
import { catalogueScript } from '../plan-catalogue.mjs';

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
  writeFileSync(file, catalogueScript(catalogue, []));
  const check = async () => checkCatalogue(dist, await releasedIds(root), { packages, figures });
  return { root, dist, file, manifest, catalogue, figures, packages, check };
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

test('the Trainer bank is part of the embedded inventory where the tree carries it', async context => {
  const { dist, check } = fixture(context, []);
  assert.deepEqual(Object.keys((await check()).hashes), ['app.js', 'exams/catalog.js']);
  mkdirSync(join(dist, 'trainer/packs'), { recursive: true });
  writeFileSync(join(dist, 'trainer/packs/bc-u3-chain.js'), '/* synthetic pack */');
  assert.ok((await check()).hashes['trainer/packs/bc-u3-chain.js']);
});

test('the scripts of the Licences page are part of the embedded inventory', async context => {
  const { dist, check } = fixture(context, []);
  mkdirSync(join(dist, 'licences'));
  writeFileSync(join(dist, 'licences/index.js'), '/* synthetic list */');
  assert.deepEqual(Object.keys((await check()).hashes), ['app.js', 'exams/catalog.js', 'licences/index.js']);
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
    writeFileSync(file, catalogueScript({ ...catalogue, exams }, []));
    await assert.rejects(check, /differs from compiled/);
  }
  writeFileSync(file, catalogueScript(catalogue, []));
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

test('release catalogue includes staged plan assets and rejects missing or malformed plan assets', async context => {
  const { root, dist, file, catalogue, packages } = fixture(context, ids);
  const sourceDirectory = join(root, 'staged-plan');
  mkdirSync(join(sourceDirectory, 'questions'), { recursive: true });
  const relative = 'bc-1/questions/mcq-a.js';
  const asset = Buffer.from('plan question asset');
  mkdirSync(join(dist, 'exams/bc-1/questions'), { recursive: true });
  writeFileSync(join(sourceDirectory, 'questions/mcq-a.js'), asset);
  writeFileSync(join(dist, 'exams', relative), asset);
  const plan = { id: 'calculus-bc/may-2027/bc-1', title: 'BC form', number: 1, sections: 4,
    program_title: 'Calculus BC', sourceDirectory };
  const publicPlan = { id: plan.id, title: plan.title, number: 1, sections: 4, program_title: plan.program_title };
  const goodCatalogue = catalogueScript(catalogue, [publicPlan]);
  writeFileSync(file, goodCatalogue);
  const check = () => checkCatalogue(dist, ids, { packages, figures: new Map(), releasePlans: [plan], planCatalogue: [publicPlan] });
  const good = await check();
  assert.deepEqual(good.planCatalogue, [publicPlan]);
  writeFileSync(join(dist, 'exams', relative), Buffer.from('malformed plan asset'));
  await assert.rejects(check, /wrong release plan asset/);
  rmSync(join(dist, 'exams', relative));
  await assert.rejects(check, /missing release files/);
  writeFileSync(join(dist, 'exams', relative), asset);
  writeFileSync(file, goodCatalogue.replace('BC form', 'Malformed'));
  await assert.rejects(check, /differs from compiled inputs/);
  writeFileSync(file, goodCatalogue);
  writeFileSync(join(sourceDirectory, 'questions/mcq-a.js'), Buffer.from('staged corruption'));
  await assert.rejects(check, /wrong release plan asset/);
});

test('program smoke checks the selected choices and exact five visible cards for every program', async context => {
  const legacy = ['exam-1', 'exam-2', 'exam-3', 'exam-4', 'exam-5'].map((id, index) => ({
    id, title: `Practice Exam ${index + 1}`, question_count: 60,
  }));
  const plans = ['calculus-bc', 'sat'].flatMap(program => Array.from({ length: 5 }, (_, index) => ({
    id: `${program}/${program === 'sat' ? '1' : 'may-2027'}/${program === 'sat' ? 'sat' : 'bc'}-${index + 1}`,
    title: `${program} ${index + 1}`, number: index + 1, sections: 4,
    program_title: program === 'sat' ? 'Reading, Writing and Math' : 'Calculus BC',
  })));
  const catalogue = { schema_version: 1, exams: legacy };
  const expected = expectedPage(catalogue, plans);
  const page = { title: expected.title, origin: 'tauri://localhost', catalogue, planCatalogue: plans,
    items: expected.items, programs: expected.programs, activeProgram: expected.activeProgram,
    visibleCards: expected.visibleCards, lines: expected.lines, alerts: 0 };
  checkPage(page, expected);
  const label = page.lines.indexOf('Program');
  assert.ok(label >= 0);
  checkPage({ ...page, lines: page.lines.toSpliced(label, 2, 'ProgramCybersecurity') }, expected);
  for (const defect of [
    { lines: page.lines.toSpliced(label, 2, 'ProgramCalculus BC') },
    { lines: page.lines.toSpliced(label, 1) },
    { programs: page.programs.toReversed() }, { programs: page.programs.map((p, i) => ({ ...p, checked: i === 1 })) },
    { activeProgram: 'calculus-bc' }, { visibleCards: page.visibleCards.toReversed() },
    { visibleCards: page.visibleCards.slice(1) }, { visibleCards: page.visibleCards.map((card, i) => i ? card : { ...card, id: 'exam-99' }) },
  ]) assert.throws(() => checkPage({ ...page, ...defect }, expected));
  const root = mkdtempSync(join(tmpdir(), 'program smoke '));
  context.after(() => rmSync(root, { recursive: true, force: true }));
  const selected = [];
  let id = expected.activeProgram;
  const client = {
    execute: async source => {
      if (source.includes('radio.click()')) {
        id = JSON.parse(source.match(/el.value === ("[^"]+")/)[1]);
        return;
      }
      assert.ok(source.startsWith('return '), 'WebDriver must return the rendered page');
      selected.push(id);
      return { ...page, activeProgram: id, programs: page.programs.map(item => ({ ...item, checked: item.id === id })),
        items: expected.programCards[id].map(card => card.id), visibleCards: expected.programCards[id] };
    },
    screenshot: async () => fakePng({ blank: false }),
  };
  await verifyWindow(client, 'linux', root, expected);
  assert.deepEqual(selected, ['cyber', 'calculus-bc', 'sat', 'cyber']);
});

for (const selected of [[], ids]) {
  test('installed launch checks the registered data and the visible page for ' + selected.length + ' exams', context => {
    const { catalogue } = fixture(context, selected);
    const expected = expectedPage(catalogue);
    const lines = selected.length ? [
      'Practice Exam', text.homePrivacy, text.homeStorage,
      'Trainer', 'Short sets on the skills that need work.', 'Open the Trainer', 'Available practice exams', text.examsLead,
      ...[3, 1].flatMap(n => ['Practice Exam ' + n, '60 multiple-choice questions and a written section', 'Choose', 'Not started']),
      text.filesHeading, text.filesLead, text.importAttempt,
    ] : ['Available practice exams', 'The exam catalogue could not be loaded.',
      'The exam catalogue is invalid at exams: the value is outside the allowed size or range.'];
    const page = { title: 'Practice Exam', origin: 'tauri://localhost', items: selected, catalogue, lines, alerts: selected.length ? 0 : 1 };
    checkPage(page, expected);
    const defects = [
      { title: 'wrong' }, { origin: 'http://localhost' }, { catalogue: null }, { items: ['fx-mini'] },
      { catalogue: { schema_version: 2, exams: [] } }, { lines: [] }, { lines: lines.slice(0, -1) },
      { lines: [...lines, 'Development fixtures'] }, { alerts: 1 - page.alerts },
    ];
    if (selected.length) defects.push(
      { items: selected.toReversed() }, { catalogue: { ...catalogue, exams: catalogue.exams.toReversed() } },
      { catalogue: { ...catalogue, exams: catalogue.exams.map(e => ({ ...e, hash: 'a'.repeat(64) })) } },
      { lines: lines.toSpliced(3, 3) }, { lines: lines.with(8, 'Practice Exam 1') }, { lines: lines.with(9, '8 questions') },
      { lines: lines.with(10, 'Loading') }, { lines: lines.with(11, 'Completed') },
    );
    for (const defect of defects) assert.throws(() => checkPage({ ...page, ...defect }, expected));
  });
}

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
  await verifyWindow(client, 'appimage', root, expected);
  assert.deepEqual(readFileSync(join(root, 'appimage-window.png')), painted);
  let now = Date.now();
  context.mock.method(Date, 'now', () => now += 16_000);
  await assert.rejects(verifyWindow(client, 'appimage', root, expected), /blank release window/);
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
