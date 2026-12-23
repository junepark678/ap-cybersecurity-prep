// Full native WebKit sitting for the released BC-1 practice plan.
import assert from 'node:assert/strict';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { startDriver } from './driver.mjs';

const examId = 'calculus-bc/may-2027/bc-1';
const modules = [
  { id: 'mcq-a', count: 29, calculator: false, kind: 'choice' },
  { id: 'mcq-b', count: 13, calculator: true, kind: 'choice' },
  { id: 'frq-a', count: 2, calculator: true, kind: 'paper' },
  { id: 'frq-b', count: 4, calculator: false, kind: 'paper' },
];
const out = '/evidence';
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const log = (label, data = {}) => console.log(new Date().toISOString(), label, JSON.stringify(data));
const manifest = JSON.parse(readFileSync('/test-plan/candidate.json', 'utf8'));
const candidate = manifest.plans?.find(plan => plan.id === examId);
assert(candidate?.exam_hash, `Candidate manifest has no ${examId} plan`);
mkdirSync(out, { recursive: true });
assert(!existsSync(`${out}/native.json`), 'Use a fresh evidence directory');
const runner = await startDriver({ driverBin: '/kit/webdriver', webKitDriver: true, logDir: out,
  env: { ...process.env, TAURI_WEBVIEW_AUTOMATION: 'true' } });
const client = runner.client;
const js = (fn, ...args) => client.execute(`return (${fn.toString()})(...arguments)`, args);
const wait = async (fn, label, timeout = 12000) => {
  const deadline = Date.now() + timeout;
  do { const value = await fn(); if (value) return value; await sleep(50); } while (Date.now() < deadline);
  throw new Error(`Timed out: ${label}`);
};
const absent = error => {
  if (['no such element', 'stale element reference'].includes(error.code) || error.message.includes('Could not parse element info')) return null;
  throw error;
};
const css = selector => wait(async () => {
  const present = await js(s => !!document.querySelector(s), selector).catch(error =>
    error.message.includes('Could not parse script result') ? false : Promise.reject(error));
  return present && client.css(selector).catch(absent);
}, selector);
const click = async selector => client.clickElement(await css(selector));
const clickButton = async name => {
  const selector = await wait(() => js(text => {
    const button = [...document.querySelectorAll('button')].find(node =>
      (node.textContent.trim() === text || node.getAttribute('aria-label') === text) && node.getClientRects().length && !node.disabled);
    if (!button) return null;
    button.dataset.smokeTarget = 'yes';
    return 'button[data-smoke-target=yes]';
  }, name), `button ${name}`);
  try { await click(selector); }
  finally { await js(s => document.querySelector(s)?.removeAttribute('data-smoke-target'), selector); }
};
const snapshot = () => js(id => {
  const key = Object.keys(localStorage).find(k => k.startsWith('apcy:v2:attempt:') &&
    JSON.parse(localStorage.getItem(k)).snapshot.examId === id);
  return key ? JSON.parse(localStorage.getItem(key)) : null;
}, examId);
const endSection = async () => {
  await click('.Pill--question');
  await clickButton('Go to Review Page');
  await clickButton('Next');
  await click('[role=dialog] label:has(input[type=checkbox])');
  await clickButton('End Section');
};
const checkCalculator = async available => {
  const present = await js(() => !![...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Calculator' && b.getClientRects().length));
  assert.equal(present, available, `calculator policy expected ${available ? 'enabled' : 'off'}`);
  if (available) {
    await clickButton('Calculator');
    await css('.Calc[data-mode=graphing]');
    await clickButton('Close calculator');
  }
};
let timings = {};
const started = Date.now();
try {
  await client.newSession({ 'webkitgtk:browserOptions': { binary: process.argv[2], args: [] } });
  await client.setTimeouts({ script: 10000, pageLoad: 30000, implicit: 0 });
  await css('.Home');
  const identity = await js(() => ({ href: location.href,
    plans: window.APCY_DATA?.planCatalogue?.map(item => ({ id: item.id, title: item.title, hash: item.hash })) }));
  assert.equal(identity.href, 'tauri://localhost/');
  const listed = identity.plans.find(plan => plan.id === examId);
  assert(listed, `Native catalogue missing ${examId}`);
  assert.equal(listed.hash, candidate.exam_hash, 'candidate and native catalogue hashes differ');
  await click('label:has(input[type=radio][value="calculus-bc"])');
  await click(`.ExamCard[data-exam="${examId}"] .ExamCard__head button`);
  await css('.Setup--plan');
  await clickButton('Begin');

  const presented = [], completed = [];
  let choiceCount = 0, paperCount = 0;
  for (const [mi, module] of modules.entries()) {
    if (mi === 2) await clickButton('Skip Break');
    const sectionStarted = Date.now();
    await clickButton('Start');
    await checkCalculator(module.calculator);
    for (let n = 1; n <= module.count; n++) {
      const itemId = `bc-1-${module.id}-q${String(n).padStart(2, '0')}`;
      await css(`.QuestionPane[data-item="${itemId}"]`);
      presented.push(itemId);
      if (module.kind === 'choice') {
        const target = `.QuestionPane [role=radio][data-option="A"]`;
        await js(s => document.querySelector(s).scrollIntoView({ block: 'center' }), target);
        await click(target);
        choiceCount++;
      } else paperCount++;
      if (mi === 0 && n === 2) {
        const before = await snapshot();
        assert.equal(before.snapshot.state.items[itemId].response, 'A');
        await client.refresh();
        await css('.Home');
        await click('label:has(input[type=radio][value="calculus-bc"])');
        await click('.ExamCard--plan [data-plan-attempt] button');
        await css(`.QuestionPane[data-item="${itemId}"] [role=radio][aria-checked=true][data-option="A"]`);
        const after = (await snapshot()).snapshot;
        assert.equal(after.id, before.snapshot.id);
        assert.deepEqual(after.state.items, before.snapshot.state.items);
      }
      if (n < module.count) await clickButton('Next');
    }
    await endSection();
    completed.push(module.id);
    timings[module.id] = Date.now() - sectionStarted;
  }
  await css('.PlanResults');
  await click('#plan-results-tab-mark');
  await css('.PlanMark');
  const questions = await js(() => [...document.querySelectorAll('[role=tab][id^="plan-mark-tab-"]')]
    .map(tab => tab.id.slice('plan-mark-tab-'.length)));
  assert.equal(questions.length, 6);
  let criterionCount = 0;
  for (let q = 0; q < questions.length; q++) {
    await click(`#plan-mark-tab-${questions[q]}`);
    await css(`[data-question="${questions[q]}"] [data-criterion]`);
    const count = await js(id => document.querySelectorAll(`[data-question="${id}"] [data-criterion]`).length, questions[q]);
    for (let i = 0; i < count; i++) {
      const selector = `[data-question="${questions[q]}"] [data-criterion]:nth-child(${i + 1})`;
      await click(`${selector} label:has(input[value="${(criterionCount++ % 2) ? 'not' : 'earned'}"])`);
    }
  }
  assert.equal(criterionCount, 54);
  await client.refresh();
  await css('.Home');
  await click('label:has(input[type=radio][value="calculus-bc"])');
  await click('.ExamCard--plan [data-plan-attempt] button');
  await css('.PlanResults');
  await click('#plan-results-tab-mark');
  await click('#plan-results-tab-summary');
  const figures = await js(() => [...document.querySelectorAll('[data-figure]')].map(e => [e.dataset.figure, e.textContent.trim()]));
  const figure = name => figures.find(([key]) => key === name)?.[1];
  assert.equal(figure('keyed-correct'), '11/42 correct');
  assert.equal(figure('rubric-points'), '27/54 points');
  assert.equal(figure('composite'), '38.1%');
  const saved = await snapshot();
  assert.equal(saved.snapshot.examHash, candidate.exam_hash);
  assert.equal(saved.snapshot.state.phase.kind, 'finished');
  assert.deepEqual(saved.snapshot.state.visited, modules.map(module => module.id));
  assert.deepEqual(saved.snapshot.state.locked, modules.map(module => module.id));
  assert.equal(choiceCount, 42);
  assert.equal(paperCount, 6);
  assert.equal(presented.length, 48);
  assert.deepEqual(completed, modules.map(module => module.id));
  writeFileSync(`${out}/native.json`, JSON.stringify({ examId, examHash: candidate.exam_hash, attemptId: saved.snapshot.id,
    timings: { startedAt: new Date(started).toISOString(), elapsedMs: Date.now() - started, sectionsMs: timings },
    result: { choiceCount, paperCount, presented: presented.length, completed, keyed: '11/42', rubric: '27/54', composite: '38.1%' },
    persistence: { refreshAtQuestion: true, refreshAfterScoring: true }, calculator: { policyChecked: true, modules: modules.map(m => [m.id, m.calculator]) },
    limitations: ['Timed sections were ended early; section deadline expiry was not exercised.', 'FRQ judgments follow a deterministic alternating self-scoring pattern.']
  }, null, 2) + '\n');
  log('PASS', { examId, examHash: candidate.exam_hash, result: '11/42, 27/54, 38.1%' });
} catch (error) {
  console.error(error);
  if (client.sessionId) try {
    writeFileSync(`${out}/failure-dom.json`, JSON.stringify(await js(() => ({ body: document.body.innerText.slice(0, 8000), buttons: [...document.querySelectorAll('button')].map(b => b.textContent.trim()) })), null, 2));
  } catch {}
  process.exitCode = 1;
} finally {
  if (client.sessionId) await client.deleteSession().catch(error => console.warn('Session ended', error));
  await runner.stop();
}
