import { spawn } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { afterEach, beforeEach, expect, test } from 'vitest';

const helper = pathToFileURL(join(import.meta.dirname, '..', 'e2e', 'support', 'trainer-bank.ts')).href;
let work: string;

beforeEach(() => {
  work = mkdtempSync(join(tmpdir(), 'apcy-bank-'));
  // In the place of `uv run apcy trainer compile ... -o <dir>`: slow enough for another worker to ask meanwhile.
  writeFileSync(join(work, 'uv'), '#!/bin/sh\necho "$*" >> "$(dirname "$0")/log"\nsleep 1\nfor out; do :; done\nmkdir -p "$out/packs"\n');
  chmodSync(join(work, 'uv'), 0o755);
  mkdirSync(join(work, 'out')); // the run's directory, which the global setup makes
});
afterEach(() => rmSync(work, { recursive: true, force: true }));

/** Run the bank helper in a separate process, as in global setup and Playwright workers. */
const worker = (env: Record<string, string> = {}, action = "process.stdout.write(m.releaseBank(['sat-rw']))") => new Promise<string>((done, failed) => {
  const code = `import(${JSON.stringify(helper)}).then(m => { ${action} })`;
  const child = spawn(process.execPath, ['-e', code], {
    env: { ...process.env, UV_BIN: join(work, 'uv'), APCY_E2E_OUT: join(work, 'out'), APCY_E2E_RUN_ID: 'run', APCY_E2E_BANKS: '', ...env }
  });
  let text = '';
  let errors = '';
  child.stdout.on('data', data => { text += data; });
  child.stderr.on('data', data => { errors += data; });
  child.on('close', status => (status === 0 ? done(text) : failed(new Error(errors))));
});
const compiled = () => readFileSync(join(work, 'log'), 'utf8').trim().split('\n').length;

test('workers that ask at once share one compile, and one that asks later finds the bank', async () => {
  const [first, second] = await Promise.all([worker(), worker()]);
  expect(await worker()).toBe(first);
  expect(second).toBe(first);
  expect(compiled()).toBe(1);
  expect(readdirSync(join(work, 'out'))).toEqual(['trainer-bank-sat-rw-run']);
}, 30_000);

test('a bank that is handed in is used as it is', async () => {
  const handed = join(work, 'banks', 'trainer-bank-sat-rw');
  mkdirSync(handed, { recursive: true });
  expect(await worker({ APCY_E2E_BANKS: join(work, 'banks') })).toBe(handed);
  expect(() => compiled()).toThrow('ENOENT');
}, 30_000);

test('full setup prepares all three banks for workers without a compiler', async () => {
  await worker({}, 'm.prepareTrainerBanks()');
  expect(compiled()).toBe(3);
  await worker({ UV_BIN: join(work, 'missing') }, `
    m.releaseBank();
    m.releaseBank(['cy', 'sat-rw', 'sat-math']);
    m.releaseBank(['sat-rw']);
  `);
}, 30_000);
