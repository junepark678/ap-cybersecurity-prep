import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { globSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { isDeepStrictEqual } from 'node:util';
import { brotliDecompressSync } from 'node:zlib';
import { contentStats, decodePng } from '../../desktop-smoke/png.mjs';
import { findDuplicateKey } from '../../src/content/strict-json.ts';
import { text, t } from '../../src/text/catalogue.ts';
import { readHtml } from '../check-desktop-config.mjs';
import { sha256, walk } from '../check-no-python-files.mjs';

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
export async function checkCatalogue(dist, ids, { packages, figures }) {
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
  files.set('catalog.js', bytes => registration(bytes, '.catalog', catalogue));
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
  return { catalogue, hashes };
}

// Tauri embeds Brotli streams. Match their decoded bytes to the verified files
// and their encoded bytes to the installed executable, including each Mac slice.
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

export function expectedPage(catalogue) {
  const items = catalogue.exams.map(exam => exam.id);
  // Home uses the form number, independently of the package title. An empty
  // registration has a specific detail that a missing script does not show.
  const lines = items.length ? [
    text.windowTitle, text.homePrivacy, text.homeStorage, text.heading, text.examsLead,
    ...catalogue.exams.flatMap(exam => [
      t('practiceExamTitle', { number: Number(exam.id.slice('exam-'.length)) }),
      t('examQuestions', { count: exam.question_count }), text.choose, text.examNotStarted,
    ]),
    text.filesHeading, text.filesLead, text.importAttempt,
  ] : [text.heading, text.loadError, t('catalogueInvalid', { path: 'exams', reason: text.reasonSize })];
  return { title: text.windowTitle, catalogue, items, lines, alerts: items.length ? 0 : 1 };
}

export function checkPage(page, platform, expected) {
  assert.equal(page.origin, platform === 'win32' ? 'https://tauri.localhost' : 'tauri://localhost');
  assert.equal(page.title, expected.title);
  assert.deepEqual(page.catalogue, expected.catalogue);
  assert.deepEqual(page.items, expected.items, 'wrong release cards or order');
  assert.equal(page.alerts, expected.alerts);
  assert.deepEqual(page.lines, expected.lines, 'wrong or missing visible release content');
}

// WebDriver executes this in the installed app. Nothing is injected at build time.
function readPage() {
  const main = document.querySelector('main');
  const visible = node => node?.getClientRects().length &&
    node.checkVisibility?.({ checkOpacity: true, checkVisibilityCSS: true }) !== false;
  return {
    title: document.title, origin: self.origin, catalogue: self.APCY_DATA?.catalog,
    items: Array.from(document.querySelectorAll('.ExamList li'), card =>
      card.dataset.status === 'notStarted' &&
        ['.ExamCard__title', '.ExamCard__meta', 'button:enabled', '.ExamCard__status']
          .every(selector => visible(card.querySelector(selector))) ? card.dataset.exam : null),
    alerts: document.querySelectorAll('[role="alert"]').length,
    lines: visible(main)
      ? document.body.innerText.split(/\n+/).map(line => line.trim()).filter(Boolean) : [],
  };
}

export async function verifyWindow(client, format, evidence, platform, expected) {
  const deadline = Date.now() + 15_000;
  let page, png, painted;
  do {
    page = await client.execute('return (' + readPage.toString() + ')()');
    // WebKitGTK can already return the complete DOM before the first paint.
    // Use the development smoke's content thresholds for the captured frame.
    png = await client.screenshot();
    const stats = contentStats(decodePng(png));
    painted = stats.colours >= 4 && stats.foregroundRatio > 0.001;
    if (painted && page.lines.length >= expected.lines.length) break;
    await delay(200);
  } while (Date.now() < deadline);
  writeFileSync(join(evidence, format + '-window.png'), png);
  writeFileSync(join(evidence, format + '-page.json'), JSON.stringify(page, null, 2) + '\n');
  checkPage(page, platform, expected);
  assert.ok(painted, 'blank release window');
}

export async function launch(application, format, evidence, expected) {
  if (process.platform === 'win32') {
    const { launchWindows } = await import('./windows-session.mjs');
    return launchWindows(application, evidence, client => verifyWindow(client, format, evidence, 'win32', expected));
  }
  const { startDriver } = await import('../../desktop-smoke/driver.mjs');
  const { which } = await import('../../desktop-smoke/harness.mjs');
  const { createProfile, RELEASE_IDENTIFIER } = await import('../../desktop-smoke/profile.mjs');
  const nativeDriver = await which('WebKitWebDriver');
  assert.ok(nativeDriver, 'native webview driver missing');
  const profile = createProfile({
    identifier: RELEASE_IDENTIFIER, token: randomUUID(), requireDev: false,
  });
  let driver;
  try {
    driver = await startDriver({
      driverBin: 'tauri-driver', nativeDriver,
      env: profile.env, logDir: evidence, label: format + '-driver',
    });
    const { client } = driver;
    await client.newSession({ browserName: 'wry', 'tauri:options': { application } });
    await verifyWindow(client, format, evidence, process.platform, expected);
    await client.deleteSession();
  } finally {
    await driver?.stop();
    profile.cleanup();
  }
}

export function checkPackedNotices(combined, rust, installed) {
  assert.ok(rust.trim() && combined.endsWith(rust), 'Rust notices missing from release content');
  assert.ok(readFileSync(installed).equals(Buffer.from(combined)), 'installed licence notices differ');
}
