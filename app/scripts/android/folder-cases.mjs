// Runs src/native/folder-cases.json, the cases the Linux side runs as Rust
// tests, on an emulator: the commands through the webview's debugging port,
// what another program does in the folder through adb.
//
// Usage: ANDROID_SERIAL=emulator-5554 node scripts/android/folder-cases.mjs FOLDER
// FOLDER is the folder's path on the emulator, such as
// /sdcard/Documents/apcy-cases. Install the app with `tools/android.sh dev`,
// open it and pick FOLDER first (trainer_folder_pick). Everything in FOLDER
// and the app's own trainer directory is deleted for each case, so FOLDER must
// lie in another folder and be named apcy-cases or apcy-test, with or without
// more after it. Run it a second time over '/sdcard/Documents/apcy-cases Prüfung':
// the space and the letter outside ASCII go into the id that the app makes to
// open a file by its path. Exit 0 when every case passes.

import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { posix, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

export const PACKAGE = 'dev.apcyprep.practice';
const quote = text => `'${text.replaceAll("'", "'\\''")}'`;
/** A folder the run may empty: below another one, and named as a test's. */
const TEST_FOLDER = /^\/sdcard\/(?:[^/]+\/)+apcy-(?:cases|test)(?:-[a-z0-9-]+)?(?: \p{L}+)?$/u;

/** The emulator `ANDROID_SERIAL` names, and the running app's page. */
export async function connect(serial = process.env.ANDROID_SERIAL) {
  if (!/^emulator-\d+$/.test(serial ?? '')) throw new Error('set ANDROID_SERIAL to an emulator');
  const sdk = process.env.ANDROID_HOME ?? `${process.env.HOME}/Android/Sdk`;
  const adb = (args, input) =>
    execFileSync(`${sdk}/platform-tools/adb`, ['-s', serial, ...args], { input, encoding: 'utf8', maxBuffer: 1 << 26 });
  const sh = (command, input) => adb(input === undefined ? ['shell', command] : ['exec-in', command], input);
  /** As the app itself, which the debug build allows. */
  const own = command => sh(`run-as ${PACKAGE} sh -c ${quote(command)}`);

  const pid = sh(`pidof ${PACKAGE}`).trim();
  const port = adb(['forward', 'tcp:0', `localabstract:webview_devtools_remote_${pid}`]).trim();
  const [page] = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const socket = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((open, fail) => { socket.onopen = open; socket.onerror = fail; });
  const waiting = new Map();
  let sent = 0;
  socket.onmessage = ({ data }) => {
    const message = JSON.parse(data);
    waiting.get(message.id)?.(message);
    waiting.delete(message.id);
  };
  socket.onclose = () => {
    for (const answer of waiting.values()) answer({ error: { message: 'the page went away' } });
    waiting.clear();
  };

  /** The value of `expression` in the page, awaited. */
  async function evaluate(expression) {
    // A closed socket takes a message and never answers.
    if (socket.readyState !== WebSocket.OPEN) throw new Error('the page went away');
    const id = ++sent;
    const reply = new Promise(answer => waiting.set(id, answer));
    socket.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression, awaitPromise: true, returnByValue: true } }));
    const { result, error } = await reply;
    if (error || result.exceptionDetails) throw new Error(JSON.stringify(error ?? result.exceptionDetails));
    return result.result.value;
  }
  /** `{ value }` of a command, or `{ error }` with what it rejected with. */
  const invoke = (command, args) => evaluate(
    `window.__TAURI_INTERNALS__.invoke(${JSON.stringify(command)}, ${JSON.stringify(args ?? {})})`
    + '.then(value => ({ value }), error => ({ error }))');
  const close = () => { socket.close(); adb(['forward', '--remove', `tcp:${port}`]); };
  return { adb, sh, own, pid, evaluate, invoke, close };
}

async function run(folder) {
  const table = JSON.parse(readFileSync(new URL('../../src/native/folder-cases.json', import.meta.url), 'utf8'));
  const app = await connect();
  const { sh, own, invoke } = app;
  const name = posix.basename(folder);
  const inside = path => quote(posix.join(folder, path));
  const failures = [];
  const now = () => Number(sh('date +%s').trim()) * 1000;

  for (const test of table.cases) {
    let at = 'setup';
    // Every file a case lists was written after this, by the emulator's clock.
    const started = now() - 2000;
    const expect = (got, want) => {
      if (!isDeepStrictEqual(got, want)) failures.push(`${test.name}, ${at}: got ${JSON.stringify(got)}, want ${JSON.stringify(want)}`);
    };
    sh(`rm -rf ${quote(folder)} && mkdir -p ${quote(folder)}`);
    own('rm -rf trainer');
    for (const [path, text] of Object.entries(test.files ?? {})) {
      sh(`mkdir -p ${inside(posix.dirname(path))}`);
      sh(`cat > ${inside(path)}`, text);
    }
    for (const path of test.dirs ?? []) sh(`mkdir -p ${inside(path)}`);
    expect(await invoke('trainer_private_replace', { path: 'trainer/device.json', text: JSON.stringify({ v: 1, dev: table.device }) }), { value: null });
    if (test.folder === 'gone') sh(`rm -rf ${quote(folder)}`);
    // Set aside rather than forgotten, which would give the grant back.
    if (test.folder === 'none') own('mv sync-folder sync-folder.aside');
    try {
      for (const [index, step] of test.steps.entries()) {
        at = `step ${index}`;
        if (step.status) {
          const { value, error } = await invoke('trainer_folder_status');
          expect({ state: value?.state, nested: value?.nested, marker: value?.marker, error }, { marker: false, ...step.status, error: undefined });
          expect(value?.label?.endsWith(name) ?? false, test.folder !== 'none');
        } else if ('file' in step) {
          const there = sh(`[ -f ${inside(step.file)} ] && echo yes || echo no`).trim() === 'yes';
          expect(there ? app.adb(['exec-out', `cat ${inside(step.file)}`]) : null, step.content);
        } else {
          const { value, error } = await invoke(`trainer_${step.call}`, step.args);
          if (error || step.error) expect(error?.code ?? error, step.error);
          else if (step.sizes) {
            const latest = now() + 2000;
            expect(Object.fromEntries(value.map(entry => [entry.path, entry.size])), step.sizes);
            expect(value.filter(entry => !(entry.mtime >= started && entry.mtime <= latest)), []);
          }
          else if (step.read) expect(value, step.read);
          else expect(value, step.returns ?? null);
        }
      }
    } finally {
      if (test.folder === 'none') own('mv sync-folder.aside sync-folder');
    }
    // The provider renames on a taken name: the only such files are the ones a case put there.
    const renamed = sh(`find ${quote(folder)} -name '* ([0-9]*)*' 2>/dev/null || true`).split('\n').filter(Boolean);
    at = 'names';
    expect(renamed.map(path => path.slice(folder.length + 1)).sort(), Object.keys(test.files ?? {}).filter(path => / \(\d+\)/.test(path)));
  }
  sh(`rm -rf ${quote(folder)} && mkdir -p ${quote(folder)}`);
  app.close();
  for (const failure of failures) console.error(`folder-cases: ${failure}`);
  console.log(`folder-cases: ${table.cases.length} cases, ${failures.length ? `${failures.length} failure(s)` : 'ok'}`);
  return failures.length ? 1 : 0;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const folder = process.argv[2]?.replace(/\/+$/, '') ?? '';
  if (!TEST_FOLDER.test(folder) || posix.normalize(folder) !== folder) {
    throw new Error('usage: node scripts/android/folder-cases.mjs /sdcard/Documents/apcy-cases (a test folder: it is emptied)');
  }
  process.exit(await run(folder));
}
