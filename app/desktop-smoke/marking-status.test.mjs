import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { JSDOM } from 'jsdom';

const observer = readFileSync(new URL('../src-tauri/src/marking-status.js', import.meta.url), 'utf8');
const saving = 'Saving your judgment. The totals come back once it is saved.';
const progress = '15/16 criteria judged overall.';
const complete = '16/16 criteria judged overall. Every criterion is judged.';
const results = '<section class="PlanResults"><p role="status" data-figure="saving"></p><input type="radio"></section>';

function setup(t, url = 'tauri://localhost/', withChannel = true) {
  const { window } = new JSDOM('<main id="app"><p role="status" data-figure="saving">Other status</p></main>',
    { url, runScripts: 'outside-only' });
  t.after(() => window.close());
  const sent = [];
  if (withChannel) window.webkit = { messageHandlers: { markingStatus: { postMessage: message => sent.push(message) } } };
  const root = window.document.querySelector('#app');
  const mount = () => {
    root.insertAdjacentHTML('beforeend', results);
    return root.querySelector('.PlanResults');
  };
  return { run: () => window.eval(observer), root, mount, sent };
}

test('observes only the current results status and leaves the marking radio focused', async t => {
  const { run, root, mount, sent } = setup(t);
  run();
  assert.deepEqual(sent, []);
  const section = mount();
  const status = section.querySelector('[role=status]');
  const radio = section.querySelector('input');
  radio.focus();
  await Promise.resolve();
  assert.equal(status.hidden, true);
  assert.equal(root.querySelector(':scope > [role=status]').hidden, false);
  assert.deepEqual(sent, [':']);

  status.textContent = saving;
  await Promise.resolve();
  root.querySelector(':scope > [role=status]').textContent = 'Unrelated update';
  section.append('Another results change');
  status.textContent = saving;
  await Promise.resolve();
  assert.deepEqual(sent, [':', `:${saving}`]);

  status.firstChild.data = progress;
  await Promise.resolve();
  status.textContent = saving;
  await Promise.resolve();
  status.textContent = complete;
  await Promise.resolve();
  assert.equal(root.ownerDocument.activeElement, radio);
  assert.deepEqual(sent, [':', `:${saving}`, `:${progress}`, `:${saving}`, `:${complete}`]);

  status.firstChild.data = saving;
  section.remove();
  await Promise.resolve();
  assert.equal(sent.at(-1), '');
  assert.equal(sent.length, 6);
  const reopened = mount();
  await Promise.resolve();
  assert.equal(reopened.querySelector('p').hidden, true);
  assert.equal(sent.at(-1), ':');
});

test('a failed save announces the recovery advice until a retry succeeds', async t => {
  const { run, mount, sent } = setup(t);
  const section = mount();
  const status = section.querySelector('p');
  const radio = section.querySelector('input');
  radio.focus();
  run();
  status.textContent = saving;
  await Promise.resolve();
  const warning = 'Could not save this attempt. Accepted edits are held in this window. Retry saving or export a copy.';
  status.textContent = '';
  status.dataset.saveError = warning;
  await Promise.resolve();
  assert.deepEqual(sent, [':', `:${saving}`, `:${warning}`]);
  delete status.dataset.saveError;
  await Promise.resolve();
  assert.equal(sent.at(-1), ':');
  status.textContent = progress;
  await Promise.resolve();
  assert.equal(sent.at(-1), `:${progress}`);
  assert.equal(radio.ownerDocument.activeElement, radio);
});

test('the browser and other documents retain the DOM status', async t => {
  for (const [url, withChannel] of [['tauri://localhost/', false], ['tauri://localhost/?other', true], ['https://localhost/', true]]) {
    const { run, mount, sent } = setup(t, url, withChannel);
    const section = mount();
    run();
    const status = section.querySelector('p');
    status.textContent = saving;
    await Promise.resolve();
    assert.equal(status.hidden, false);
    assert.deepEqual(sent, []);
  }
});
