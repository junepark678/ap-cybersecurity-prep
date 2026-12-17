import type { Page } from '@playwright/test';
import { buildSync } from 'esbuild';
import { readFileSync } from 'node:fs';
import { expect, test } from '../fixtures.ts';
import { installedExams } from '../../scripts/read-package.ts';
import type {} from './storage-page.ts';

// Run the actual adapter and engine with the built exam scripts, using the
// page's CSP and real storage area. No global or test hook enters dist/.
async function install(page: Page) {
  const body = buildSync({
    define: (await installedExams()).define,
    entryPoints: ['e2e/support/storage-page.ts'], write: false, bundle: true, format: 'iife', target: 'es2020'
  }).outputFiles[0].text;
  await page.route('**/__storage__.js', route => route.fulfill({ contentType: 'text/javascript', body }));
  await page.addScriptTag({ url: new URL('__storage__.js', page.url()).href });
  await page.evaluate(async () => { await window.sitting; });
}

export async function exerciseStorage(page: Page, appUrl: string) {
  const context = page.context();
  const answers: string[] = [];
  context.on('request', req => { if (req.url().includes('.answers.js')) answers.push(req.url()); });
  await test.step('blocked storage still completes fx-mini in memory', async () => {
    const blocked = await context.newPage();
    await blocked.addInitScript(() => Object.defineProperty(window, 'localStorage', {
      get() { throw new DOMException('blocked', 'SecurityError'); }
    }));
    await blocked.goto(appUrl);
    await install(blocked);
    expect(await blocked.evaluate(async () => {
      const { start, send, end, saves, engine, statuses } = await window.sitting;
      const id = start();
      end();
      send({ type: 'skipBreak' });
      end();
      send({ type: 'exitToHome' });
      return [statuses[0], statuses[statuses.length - 1], saves.resume(id).ok, engine.getState().phase.kind];
    })).toEqual(['unavailable', 'unavailable', true, 'finished']);
    await blocked.close();
  });
  await install(page);
  const id = await page.evaluate(async () => {
    const { start, send } = await window.sitting;
    const id = start();
    send({ type: 'selectOption', question: 1, option: 'B' });
    send({ type: 'next' });
    return id;
  });
  await test.step('visibility loss flushes an edit immediately and reload restores it', async () => {
    expect(await page.evaluate(async id => {
      const { send, saves } = await window.sitting;
      send({ type: 'setMarked', question: 1, marked: true });
      const before = saves.read(id)?.attempt.questions[1].marked;
      Object.defineProperty(document, 'hidden', { configurable: true, value: true });
      document.dispatchEvent(new Event('visibilitychange'));
      Reflect.deleteProperty(document, 'hidden');
      return [before, saves.read(id)?.attempt.questions[1].marked];
    }, id)).toEqual([false, true]);
    await page.reload();
    await install(page);
    expect(await page.evaluate(async id => {
      const { saves, engine } = await window.sitting;
      return [saves.resume(id).ok, engine.getState().attempt?.questions[1]];
    }, id)).toEqual([true, { selected: 'B', eliminated: [], marked: true }]);
  });
  await test.step('two windows yield and continue from the newest save', async () => {
    const second = await context.newPage();
    await second.goto(appUrl);
    await install(second);
    await second.evaluate(async id => {
      const { saves, send } = await window.sitting;
      if (!saves.resume(id).ok) throw new Error('Unable to resume in second window');
      send({ type: 'selectOption', question: 1, option: 'C' });
      send({ type: 'next' });
    }, id);
    const readOnly = (target: Page) => target.evaluate(async () => (await window.sitting).engine.getState().readOnly);
    await expect.poll(() => readOnly(page)).toBe(true);
    expect(await page.evaluate(async () => {
      const { statuses, engine, saves } = await window.sitting;
      return [statuses[statuses.length - 1], engine.dispatch({ type: 'clearOption', question: 1 }),
        saves.continueHere(), engine.getState().attempt?.questions[1].selected, engine.getState().readOnly];
    })).toEqual(['superseded', { ok: false, reason: 'readOnly' }, { ok: true }, 'C', false]);
    await expect.poll(() => readOnly(second)).toBe(true);
    await second.close();
  });
  await test.step('download one attempt and import the selected file after reset', async () => {
    const download = page.waitForEvent('download');
    const expected = await page.evaluate(async id => {
      const { send, engine, saves, downloadAttempt } = await window.sitting;
      send({ type: 'exitToHome', confirmed: true });
      downloadAttempt(saves.exportAttempt(id)!);
      return engine.snapshot();
    }, id);
    const file = await download;
    const buffer = readFileSync(await file.path());
    expect(JSON.parse(buffer.toString())).toMatchObject({ revision: expect.any(Number), snapshot: expected });
    await page.evaluate(async id => {
      const { saves } = await window.sitting;
      if (!saves.reset(id).ok || saves.read(id)) throw new Error('Unable to reset');
      const input = document.createElement('input');
      input.type = 'file';
      // Home has its own import input (#90); this one is the test entry's.
      input.id = 'e2e-import';
      document.body.append(input);
    }, id);
    const input = page.locator('#e2e-import');
    await input.setInputFiles({ name: file.suggestedFilename(), mimeType: 'application/json', buffer });
    expect(await input.evaluate(async element => {
      const { saves } = await window.sitting;
      const result = saves.importAttempt(await (element as HTMLInputElement).files![0].text());
      return result.ok ? saves.read(result.id) : result.message;
    })).toEqual(expected);
  });
  await test.step('check revision order and finished judgments without requesting answers', async () => {
    expect(await page.evaluate(async id => {
      const { saves, end, send } = await window.sitting;
      const duplicate = saves.importAttempt(saves.exportAttempt(id)!);
      if (!saves.resume(id).ok) throw new Error('Cannot resume the imported file');
      end();
      send({ type: 'skipBreak' });
      end();
      send({ type: 'exitToHome' });
      const finished = JSON.parse(saves.exportAttempt(id)!);
      const result = finished.results;
      function decide(criterion: string) {
        const candidate = structuredClone(finished);
        candidate.revision++;
        candidate.results.decisions[criterion] = candidate.snapshot.attempt.decisions[criterion] = 1;
        const decision = saves.importAttempt(JSON.stringify(candidate));
        return 'replace' in decision ? decision.replace().ok : decision;
      }
      return [duplicate, result, decide('A.fake'), decide('A.a-r1'), saves.read(id)?.attempt.decisions];
    }, id)).toEqual([
      { ok: false, message: 'attemptRevision' }, { decisions: {} },
      { ok: false, message: 'attemptInvalid' }, true, { 'A.a-r1': 1 }
    ]);
  });
  expect(answers).toEqual([]);
}
