import assert from 'node:assert/strict';
import { existsSync, globSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { isDeepStrictEqual } from 'node:util';
import { brotliDecompressSync } from 'node:zlib';
import { contentStats, decodePng } from '../../desktop-smoke/png.mjs';
import { findDuplicateKey } from '../../src/content/strict-json.ts';
import { text, t } from '../../src/text/catalogue.ts';
import { trainerText } from '../../src/text/trainer.ts';
import { readHtml } from '../check-desktop-config.mjs';
import { sha256, walk } from '../check-no-python-files.mjs';
import { scriptJson } from '../plan-catalogue.mjs';

// Check the complete classic-script wrapper without executing release data.
function registration(bytes, key, expected) {
  const source = bytes.toString('utf8');
  const prefix = '(function(r){r' + key + '=JSON.parse(';
  const suffix = ');})(self.APCY_DATA=self.APCY_DATA||{});\n';
  assert.ok(source.startsWith(prefix) && source.endsWith(suffix), 'bad release registration ' + key);
  const json = JSON.parse(source.slice(prefix.length, -suffix.length));
  assert.equal(typeof json, 'string');
  assert.equal(findDuplicateKey(json), null, 'duplicate key in ' + key);
  assert.ok(isDeepStrictEqual(JSON.parse(json), expected), 'release data differs from compiled ' + key);
}

// The caller recompiles through the same ledger and page gates as build:release.
// Never take the expected order, titles or hashes from the tree under test.
export async function checkCatalogue(dist, ids, { packages, figures, releasePlans = [], planCatalogue: expectedPlans = releasePlans }) {
  assert.equal(readHtml(readFileSync(join(dist, 'index.html'), 'utf8')).title, text.windowTitle);
  assert.deepEqual(packages.map(pack => pack.exam), ids, 'release manifest order');
  const files = new Map();
  const exams = packages.map(({ answers, ...questions }, order) => {
    const { exam: id, title, exam_hash: hash, schema_version } = questions;
    const question_count = questions.section1.questions.length;
    assert.equal(question_count, 60);
    for (const [kind, payload] of Object.entries({ questions, answers })) {
      const key = '[' + JSON.stringify(id + '/' + kind) + ']';
      files.set(id + '.' + kind + '.js', bytes => registration(bytes, key,
        { format: 1, kind, exam_id: id, exam_hash: hash, schema_version, payload }));
    }
    return { id, title, order, hash, question_count,
      questions: 'exams/' + id + '.questions.js', answers: 'exams/' + id + '.answers.js' };
  });
  const catalogue = { schema_version: 1, exams };
  const planIds = releasePlans.map(plan => plan.id);
  assert.equal(new Set(planIds).size, planIds.length, 'duplicate compiled release plan id');
  for (const plan of releasePlans) {
    const form = plan.id.split('/').at(-1);
    assert.ok(plan.sourceDirectory, `compiled release plan ${plan.id} has no independent source directory`);
    const compiledFiles = await walk(plan.sourceDirectory, (name, _path, bytes) => {
      files.set(`${form}/${name}`, asset => assert.ok(asset.equals(bytes), `wrong release plan asset exams/${form}/${name}`));
    });
    assert.ok(Object.keys(compiledFiles).length > 0, `compiled release plan ${plan.id} has no assets`);
  }
  const expectedPlanIds = expectedPlans.map(plan => plan.id);
  assert.deepEqual(expectedPlanIds, planIds, 'release plan catalogue order');
  files.set('catalog.js', bytes => {
    const source = bytes.toString('utf8');
    const wrapper = '(function(r){r.catalog=JSON.parse(';
    const middle = ');';
    const tail = '})(self.APCY_DATA=self.APCY_DATA||{});\n';
    assert.ok(source.startsWith(wrapper) && source.endsWith(tail), 'bad catalogue registration');
    const rest = source.slice(wrapper.length, -tail.length);
    const split = rest.indexOf(middle);
    assert.notEqual(split, -1, 'catalogue registration is incomplete');
    const actual = JSON.parse(JSON.parse(rest.slice(0, split)));
    assert.ok(isDeepStrictEqual(actual, JSON.parse(scriptJson(catalogue))), 'legacy release catalogue differs from compiled inputs');
    const planSource = rest.slice(split + middle.length);
    if (expectedPlans.length) {
      assert.ok(planSource.startsWith('r.planCatalogue=JSON.parse(') && planSource.endsWith(');'), 'missing release plan catalogue');
      const encoded = planSource.slice('r.planCatalogue=JSON.parse('.length, -2);
      assert.ok(isDeepStrictEqual(JSON.parse(JSON.parse(encoded)), JSON.parse(scriptJson(expectedPlans))), 'release plan catalogue differs from compiled inputs');
    } else assert.equal(planSource, '', 'unexpected release plan catalogue');
  });
  for (const [name, figure] of figures) {
    files.set(name, bytes => assert.ok(bytes.equals(figure), 'wrong release figure ' + name));
  }
  const examFiles = await walk(join(dist, 'exams'), (name, file, bytes) => {
    assert.ok(files.has(name), 'unexpected release file ' + name);
    files.get(name)(bytes);
  });
  assert.deepEqual(Object.keys(examFiles).sort(), [...files.keys()].sort(), 'missing release files');
  const hashes = { 'app.js': sha256(readFileSync(join(dist, 'app.js'))) };
  for (const [name, hash] of Object.entries(examFiles)) hashes['exams/' + name] = hash;
  // The Trainer's scripts and figures are embedded too where the release carries it (#526), and those of its Licences page (#606).
  for (const folder of ['licences', 'trainer']) {
    if (!existsSync(join(dist, folder))) continue;
    for (const [name, hash] of Object.entries(await walk(join(dist, folder), () => {}))) hashes[`${folder}/${name}`] = hash;
  }
  return { catalogue, planCatalogue: expectedPlans, hashes };
}

// Tauri embeds Brotli streams. Match their decoded bytes to the verified files
// and their encoded bytes to the installed executable.
export function checkEmbedded(native, build, hashes) {
  const binary = readFileSync(native);
  const embedded = new Set();
  for (const file of globSync('practice-exam*/**/tauri-codegen-assets/*.{js,svg}', { cwd: build })) {
    const compressed = readFileSync(join(build, file));
    if (binary.includes(compressed)) embedded.add(sha256(brotliDecompressSync(compressed)));
  }
  for (const [name, hash] of Object.entries(hashes)) {
    assert.ok(embedded.has(hash), 'missing embedded release asset ' + name);
  }
  // The compiler can deduplicate figures used in more than one exam.
  assert.equal(embedded.size, new Set(Object.values(hashes)).size, 'unexpected embedded script or figure');
}

export function expectedPage(catalogue, plans = []) {
  const items = catalogue.exams.map(exam => exam.id);
  // The Trainer stands above the exams (#674).
  const top = [text.windowTitle, text.homePrivacy, text.homeStorage, trainerText.area, trainerText.homeLead, trainerText.homeOpen,
    text.heading, text.examsLead];
  // Home uses the form number, independently of the package title. An empty
  // registration has a specific detail that a missing script does not show.
  const lines = items.length ? [
    ...top,
    ...catalogue.exams.flatMap(exam => [
      t('practiceExamTitle', { number: Number(exam.id.slice('exam-'.length)) }),
      t('examQuestions', { count: exam.question_count }), text.choose, text.examNotStarted,
    ]),
    text.filesHeading, text.filesLead, text.importAttempt,
  ] : [text.heading, text.loadError, t('catalogueInvalid', { path: 'exams', reason: text.reasonSize })];
  const planItems = plans.map(plan => plan.id);
  const programRows = new Map();
  for (const exam of catalogue.exams) {
    const id = exam.program ?? 'cyber';
    const row = programRows.get(id) ?? { id, title: exam.program_title ?? text.programLegacy, items: [] };
    row.items.push(exam.id);
    programRows.set(id, row);
  }
  for (const plan of plans) {
    const [id] = plan.id.split('/');
    const row = programRows.get(id) ?? { id, title: plan.program_title ?? id, items: [] };
    row.items.push(plan.id);
    programRows.set(id, row);
  }
  const programs = [...programRows.values()];
  const mixed = programs.length > 1;
  const active = programs[0];
  const cardDetails = (program, allPlans) => program.items.map(id => {
    const exam = catalogue.exams.find(item => item.id === id);
    const plan = allPlans.find(item => item.id === id);
    const number = exam ? Number(id.slice('exam-'.length)) : plan?.number;
    return { id, title: number ? t('practiceExamTitle', { number }) : plan?.title,
      meta: exam ? t('examQuestions', { count: exam.question_count }) : plan?.sections === 1 ? text.planCardMetaOne : t('planCardMeta', { count: plan?.sections }),
      status: text.examNotStarted };
  });
  const radioChoices = programs.map(({ id, title }) => ({ id, title, checked: id === active?.id }));
  return {
    title: text.windowTitle, catalogue, planCatalogue: plans,
    items: mixed ? active.items : [...items, ...planItems],
    lines: mixed ? [...top,
      text.homeProgram, ...radioChoices.map(choice => choice.title), ...cardDetails(active, plans).flatMap(card =>
        [card.title, card.meta, text.choose, card.status]), text.filesHeading, text.filesLead, text.importAttempt] : lines,
    alerts: items.length || plans.length ? 0 : 1,
    ...(mixed ? { programs: radioChoices, activeProgram: active.id, visibleCards: cardDetails(active, plans),
      programCards: Object.fromEntries(programs.map(program => [program.id, cardDetails(program, plans)])) } : {}),
  };
}

// WebKitGTK can join the fieldset legend to its first radio label in innerText.
function visibleLines(page, expected) {
  const index = expected.lines.indexOf(text.homeProgram);
  const first = expected.programs?.[0]?.title;
  if (first && index >= 0 && page.lines[index] === text.homeProgram + first) {
    return page.lines.toSpliced(index, 1, text.homeProgram, first);
  }
  return page.lines;
}

export function checkPage(page, expected) {
  assert.equal(page.origin, 'tauri://localhost');
  assert.equal(page.title, expected.title);
  assert.deepEqual(page.catalogue, expected.catalogue);
  assert.deepEqual(page.planCatalogue ?? [], expected.planCatalogue ?? [], 'wrong release plan catalogue');
  assert.deepEqual(page.items, expected.items, 'wrong release cards or order');
  if (expected.programs) {
    assert.deepEqual(page.programs, expected.programs, 'wrong program radio choices');
    assert.equal(page.activeProgram, expected.activeProgram, 'wrong initially selected program');
    assert.deepEqual(page.visibleCards, expected.visibleCards, 'wrong initial visible cards');
  }
  assert.equal(page.alerts, expected.alerts);
  assert.deepEqual(visibleLines(page, expected), expected.lines, 'wrong or missing visible release content');
}

// WebDriver executes this in the installed app. Nothing is injected at build time.
function readPage() {
  const main = document.querySelector('main');
  const visible = node => node?.getClientRects().length &&
    node.checkVisibility?.({ checkOpacity: true, checkVisibilityCSS: true }) !== false;
  return {
    title: document.title, origin: self.origin, catalogue: self.APCY_DATA?.catalog,
    planCatalogue: self.APCY_DATA?.planCatalogue ?? [],
    programs: Array.from(document.querySelectorAll('input[name="home-program"]'), input => ({
      id: input.value, title: input.labels?.[0]?.innerText.trim(), checked: input.checked,
    })),
    activeProgram: document.querySelector('input[name="home-program"]:checked')?.value ?? null,
    visibleCards: Array.from(document.querySelectorAll('.ExamList li')).filter(card =>
      ['.ExamCard__title', '.ExamCard__meta', 'button:enabled', '.ExamCard__status']
        .every(selector => visible(card.querySelector(selector)))).map(card => ({
      id: card.dataset.exam, title: card.querySelector('.ExamCard__title').innerText.trim(),
      meta: card.querySelector('.ExamCard__meta').innerText.trim(),
      status: card.querySelector('.ExamCard__status').innerText.trim(),
    })),
    items: Array.from(document.querySelectorAll('.ExamList li'), card =>
      card.dataset.status === 'notStarted' &&
        ['.ExamCard__title', '.ExamCard__meta', 'button:enabled', '.ExamCard__status']
          .every(selector => visible(card.querySelector(selector))) ? card.dataset.exam : null),
    alerts: document.querySelectorAll('[role="alert"]').length,
    lines: visible(main)
      ? document.body.innerText.split(/\n+/).map(line => line.trim()).filter(Boolean) : [],
  };
}

export async function verifyWindow(client, format, evidence, expected) {
  const deadline = Date.now() + 15_000;
  let page, png, painted;
  do {
    page = await client.execute('return (' + readPage.toString() + ')()');
    // WebKitGTK can already return the complete DOM before the first paint.
    // Use the development smoke's content thresholds for the captured frame.
    png = await client.screenshot();
    const stats = contentStats(decodePng(png));
    painted = stats.colours >= 4 && stats.foregroundRatio > 0.001;
    if (painted && visibleLines(page, expected).length >= expected.lines.length) break;
    await delay(200);
  } while (Date.now() < deadline);
  writeFileSync(join(evidence, format + '-window.png'), png);
  writeFileSync(join(evidence, format + '-page.json'), JSON.stringify(page, null, 2) + '\n');
  checkPage(page, expected);
  if (expected.programCards) {
    // The WebDriver script that clicks the radio returns before Preact commits the next list.
    // Read the cards in a separate command so the check sees the selected program's render.
    const others = expected.programs.filter(item => item.id !== expected.activeProgram);
    for (const id of [...others.map(item => item.id), expected.activeProgram]) {
      await client.execute(`const radio = Array.from(document.querySelectorAll('input[name="home-program"]'))
        .find(el => el.value === ${JSON.stringify(id)});
        if (!radio) throw new Error('missing program control');
        radio.click();`);
      page = await client.execute('return (' + readPage.toString() + ')()');
      assert.equal(page.activeProgram, id, 'program selection did not update');
      assert.deepEqual(page.items, expected.programCards[id].map(card => card.id), `wrong visible card ids for ${id}`);
      assert.deepEqual(page.visibleCards, expected.programCards[id], `wrong visible cards for ${id}`);
      assert.equal(page.alerts, 0);
    }
    checkPage(page, expected);
  }
  assert.ok(painted, 'blank release window');
}

export function checkPackedNotices(combined, rust, installed) {
  assert.ok(rust.trim() && combined.endsWith(rust), 'Rust notices missing from release content');
  assert.ok(readFileSync(installed).equals(Buffer.from(combined)), 'installed licence notices differ');
}
