// Offline release fixture: complete the real legacy Cybersecurity exam-1 sitting in its AppImage.
import assert from 'node:assert/strict';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { startDriver } from './driver.mjs';

const out = '/evidence';
mkdirSync(out, { recursive: true });
assert(!readFileSyncSafe(`${out}/native.json`), 'Use a fresh evidence directory');
const readJson = path => JSON.parse(readFileSync(path, 'utf8'));
const manifest = readJson('/test-plan/candidate.json');
const candidate = manifest.legacy?.find(item => item.id === 'exam-1');
assert(candidate && /^[a-f0-9]{64}$/.test(candidate.exam_hash), 'candidate manifest must contain exam-1 hash');
const pack = readJson('/test-plan/exam-1/package.json');
assert.equal(pack.exam, 'exam-1');
assert.equal(pack.exam_hash, candidate.exam_hash, 'release package hash differs from candidate manifest');
assert.equal(pack.section1.questions.length, 60);
assert.equal(pack.answers.keys.length, 60);
const entries = ['A', 'B', 'C', 'D'];
const responses = Object.fromEntries(pack.section1.questions.map((q, i) => [q.number, entries[i % entries.length]]));
const rawScore = pack.answers.keys.reduce((n, row) => n + Number(responses[row.number] === row.key), 0);
const started = Date.now();
const timings = {};
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const runner = await startDriver({ driverBin: '/kit/webdriver', webKitDriver: true, logDir: out,
  env: { ...process.env, TAURI_WEBVIEW_AUTOMATION: 'true' } });
const client = runner.client;
const js = (fn, ...args) => client.execute('return (' + fn.toString() + ')(...arguments)', args);
const wait = async (fn, label, ms = 15000) => {
  const deadline = Date.now() + ms;
  do { const value = await fn(); if (value) return value; await sleep(50); } while (Date.now() < deadline);
  throw new Error(`Timed out: ${label}`);
};
const css = selector => wait(async () => await js(s => !!document.querySelector(s), selector) && client.css(selector), selector);
const click = async selector => client.clickElement(await css(selector));
const button = async label => {
  const selector = await wait(() => js(text => {
    const b = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === text && x.getClientRects().length && !x.disabled);
    if (!b) return null; b.dataset.nativeFixture = 'yes'; return 'button[data-native-fixture=yes]';
  }, label), `button ${label}`);
  try { await click(selector); } finally { await js(s => document.querySelector(s)?.removeAttribute('data-native-fixture'), selector); }
};
const answerChoice = async value => {
  const target = `[data-option="${value}"]`;
  await js(s => document.querySelector(s)?.scrollIntoView({ block: 'center' }), target);
  await click(target);
};
const attemptSnapshot = () => js(id => {
  for (const key of Object.keys(localStorage)) {
    try { const value = JSON.parse(localStorage.getItem(key)); if (value?.attempt?.examId === id || value?.snapshot?.attempt?.examId === id) return { key, value }; }
    catch {}
  }
  return null;
}, 'exam-1');

try {
  await client.newSession({ 'webkitgtk:browserOptions': { binary: process.argv[2], args: [] } });
  await client.setTimeouts({ script: 10000, pageLoad: 30000, implicit: 0 });
  await css('.Home');
  timings.homeMs = Date.now() - started;
  await click('[data-exam="exam-1"] button');
  await css('.Setup');
  const name = await css('input[name="studentName"]');
  await client.sendKeys(name, 'Native fixture');
  await click('input[name="timing"][value="untimed"]');
  await button('Begin');
  await css('.SectionIntro');
  await button('Start');
  const seen = [];
  for (const question of pack.section1.questions) {
    await css(`.QuestionPane[data-question="${question.number}"]`);
    seen.push(question.number);
    await answerChoice(responses[question.number]);
    await button('Next');
  }
  assert.equal(seen.length, 60);
  await css('.ReviewPage');
  await button('Next');
  await css('[role="dialog"]');
  await click('[role="dialog"] input[type="checkbox"]');
  await button('End Section');
  await css('.BreakScreen');
  await button('Skip Break');
  await css('.SectionIntro');
  await button('Start');
  const parts = [...new Set(pack.section2.parts.map(row => row.part))];
  for (const part of parts) {
    await css(`[data-part-section="${part}"]`);
    const editor = await css(`[data-part-section="${part}"] [contenteditable="true"]`);
    await client.sendKeys(editor, `Native fixture response ${part}`);
    if (part !== parts.at(-1)) await button('Next');
  }
  await button('Next');
  await css('.ReviewPage');
  await button('Next');
  await css('[role="dialog"]');
  await click('[role="dialog"] input[type="checkbox"]');
  await button('End Section');
  await css('.Completion');
  await wait(async () => (await attemptSnapshot())?.value, 'saved finished sitting');
  const before = await attemptSnapshot();
  const saved = before.value.snapshot ?? before.value;
  assert.equal(saved.attempt.examId, 'exam-1');
  assert.equal(saved.attempt.examHash, candidate.exam_hash);
  for (const [number, selected] of Object.entries(responses)) assert.equal(saved.attempt.questions[number].selected, selected);
  timings.sittingMs = Date.now() - started;
  await client.refresh();
  await css('.Home');
  const resumed = await attemptSnapshot();
  assert.deepEqual(resumed.value, before.value, 'saved record changed across reload');
  await click(`[data-attempt="${saved.attempt.id}"] button`);
  await css('.Results');
  const displayed = await js(() => document.querySelector('[data-figure="mcq-correct"]')?.textContent.trim());
  assert.equal(Number.parseInt(displayed, 10), rawScore, `raw score mismatch; UI displayed ${displayed}`);
  timings.resultsMs = Date.now() - started;
  writeFileSync(`${out}/native.json`, JSON.stringify({ examId: 'exam-1', examHash: candidate.exam_hash,
    timings, rawScore, displayedScore: displayed, results: await js(() => document.body.innerText.slice(0, 5000)),
    limitations: ['Section II responses are deterministic fixture text; legacy raw score comparison covers the independently keyed 60 multiple-choice questions.'] }, null, 2));
  console.log('PASS', JSON.stringify({ examId: 'exam-1', rawScore, displayed, timings }));
} finally {
  if (client.sessionId) await client.deleteSession().catch(() => {});
  await runner.stop();
}

function readFileSyncSafe(path) {
  try { return readFileSync(path); } catch (error) { if (error.code === 'ENOENT') return null; throw error; }
}
