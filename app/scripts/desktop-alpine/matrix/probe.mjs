// Launch-matrix probe for the Alpine-built AppImage (#132). Runs inside one
// clean container with a display already up (see host.sh) and writes
// /out/result.json. Nothing here is shipped.
//
// Phase A drives the AppImage as a user would: start it, wait for the window
// and the first painted frame, look at its processes, close it with the window
// manager's close request. Phases B and C attach WebKitWebDriver (the same
// WebKitGTK build, from the test kit) for the facts only the page can report:
// origin, catalogue, storage across a relaunch, keys typed at the X server
// reaching an input, and an export landing in Downloads. Phase D is a user's
// launch again: a mouse click on the import button must bring up GTK's file
// chooser, drawn, with the app still running (X11 hosts only). Phase E seeds a
// finished attempt through WebDriver, then clicks "Print summary" as a user:
// GTK's print dialog must be drawn, close on Escape with the page answering
// again, and, accepted as it opens, print a PDF summary into Downloads (X11
// hosts, dev content). The AppDir path variants also read Home through
// WebDriver using the same extracted launcher as Phase A.

import { spawn, spawnSync } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, readlinkSync, rmSync, statSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { deflateSync } from 'node:zlib';
import { decodePng } from '/smoke/png.mjs';
import { WebDriverClient } from '/smoke/webdriver.mjs';
import { awaitExport, list as listDownloads } from './export-check.mjs';
import { collisionBytes, collisionNames, judgeCollision, judgePrint, pdfPages, SUMMARY_NAME } from './print-check.mjs';
import { finishedAttempt } from './seed-attempt.mjs';

const env = process.env;
const APPIMAGE = env.APPIMAGE_FILE;
const KIT = env.KIT ?? '/kit';
const OUT = env.OUT ?? '/out';
const SESSION = env.SESSION_KIND ?? 'x11';   // x11 | wayland
const RENDERER = env.PRACTICE_EXAM_RENDERER ?? '';
const TITLE = 'Practice Exam';
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const now = () => Number(process.hrtime.bigint() / 1000000n);

const result = { distro: env.DISTRO, session: SESSION, renderer: RENDERER || 'default', checks: {}, timings: {}, notes: [] };
const check = (name, pass, detail) => {
  result.checks[name] = { pass: Boolean(pass), ...(detail === undefined ? {} : { detail }) };
  console.log(`${pass ? 'ok  ' : 'FAIL'} ${name}${detail === undefined ? '' : ' ' + JSON.stringify(detail)}`);
};
const run = (command, args, options = {}) => spawnSync(command, args, { encoding: 'utf8', ...options });

// -- pictures -------------------------------------------------------------------------------

function crcTable() {
  const table = new Int32Array(256);
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c;
  }
  return table;
}
const CRC = crcTable();
function crc32(buffer) {
  let c = -1;
  for (const byte of buffer) c = CRC[(c ^ byte) & 0xff] ^ (c >>> 8);
  return (c ^ -1) >>> 0;
}
function encodePng({ width, height, data }) {   // data: RGB rows
  const chunk = (type, body) => {
    const head = Buffer.alloc(8);
    head.writeUInt32BE(body.length, 0);
    head.write(type, 4, 'latin1');
    const tail = Buffer.alloc(4);
    tail.writeUInt32BE(crc32(Buffer.concat([head.subarray(4), body])), 0);
    return Buffer.concat([head, body, tail]);
  };
  const header = Buffer.alloc(13);
  header.writeUInt32BE(width, 0);
  header.writeUInt32BE(height, 4);
  header[8] = 8; header[9] = 2;
  const raw = Buffer.alloc((width * 3 + 1) * height);
  for (let y = 0; y < height; y += 1) data.copy(raw, y * (width * 3 + 1) + 1, y * width * 3, (y + 1) * width * 3);
  return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', header), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}
function decodeXwd(buffer) {
  const field = (index) => buffer.readUInt32BE(index * 4);
  const headerSize = field(0);
  const [width, height, byteOrder, bitsPerPixel, bytesPerLine, colours] = [field(4), field(5), field(7), field(11), field(12), field(19)];
  // The pixel size is bits_per_pixel; bytes_per_line is only the row stride
  // (Debian's Xvfb writes 3-byte pixels in 4-byte-per-pixel rows).
  const size = bitsPerPixel / 8;
  if (field(1) !== 7 || (size !== 4 && size !== 3)) throw new Error('unsupported xwd file');
  const start = headerSize + colours * 12;
  const data = Buffer.alloc(width * height * 3);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const at = start + y * bytesPerLine + x * size;
      const [r, g, b] = byteOrder === 0 ? [buffer[at + 2], buffer[at + 1], buffer[at]] : [buffer[at + size - 3], buffer[at + size - 2], buffer[at + size - 1]];
      data.set([r, g, b], (y * width + x) * 3);
    }
  }
  return { width, height, data };
}
function crop(image, { x, y, width, height }) {
  const data = Buffer.alloc(width * height * 3);
  for (let row = 0; row < height; row += 1) {
    image.data.copy(data, row * width * 3, ((y + row) * image.width + x) * 3, ((y + row) * image.width + x + width) * 3);
  }
  return { width, height, data };
}
function stats(image) {
  const counts = new Map();
  for (let i = 0; i < image.width * image.height; i += 1) {
    const key = (image.data[i * 3] << 16) | (image.data[i * 3 + 1] << 8) | image.data[i * 3 + 2];
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  let top = 0;
  for (const count of counts.values()) top = Math.max(top, count);
  return { colours: counts.size, foreground: Number((1 - top / (image.width * image.height)).toFixed(4)) };
}

// -- the display ----------------------------------------------------------------------------

const x11 = {
  window() {
    const found = run(`${KIT}/run`, ['xclose', '-q', TITLE]);
    if (found.status !== 0) return null;
    const match = /^(0x[0-9a-f]+) (\d+)x(\d+)\+(-?\d+)\+(-?\d+)/.exec(found.stdout);
    return match ? { id: match[1], width: Number(match[2]), height: Number(match[3]), x: Number(match[4]), y: Number(match[5]) } : null;
  },
  shot() {
    const file = path.join(OUT, '.shot.xwd');
    if (run('xwd', ['-root', '-silent', '-out', file]).status !== 0) throw new Error('xwd failed');
    return decodeXwd(readFileSync(file));
  },
  names(window) {
    return run('xprop', ['-id', window.id, 'WM_NAME', '_NET_WM_NAME', 'WM_CLASS']).stdout.trim().split('\n');
  },
  focus(window) {
    run('xdotool', ['mousemove', String(window.x + 40), String(window.y + 40)]);
    run('xdotool', ['windowfocus', '--sync', window.id]);
  },
  type(text) { return run('xdotool', ['type', '--delay', '40', text]).status === 0; },
  close() { return run(`${KIT}/run`, ['xclose', TITLE]).status === 0; },
};
// On a Wayland compositor the script named by WAYLAND_TOOLS supplies the same
// four operations (see plasma.sh); typing goes through WebDriver there.
const wayland = {
  tool(...args) { return run(env.WAYLAND_TOOLS, args); },
  window() {
    const found = this.tool('window', TITLE);
    if (found.status !== 0) return null;
    const match = /^(\S+) (\d+)x(\d+)\+(-?\d+)\+(-?\d+) (\d+)x(\d+) (\S*)/.exec(found.stdout.trim());
    return match ? { id: match[1], width: Number(match[2]), height: Number(match[3]), x: Number(match[4]), y: Number(match[5]),
      frame: `${match[6]}x${match[7]}`, class: match[8] } : null;
  },
  shot() {
    const file = path.join(OUT, '.shot.png');
    const made = this.tool('shot', file);
    if (made.status !== 0) throw new Error('screenshot failed: ' + made.stderr);
    const image = decodePng(readFileSync(file));
    const data = Buffer.alloc(image.width * image.height * 3);
    for (let i = 0; i < image.width * image.height; i += 1) image.data.copy(data, i * 3, i * image.channels, i * image.channels + 3);
    return { width: image.width, height: image.height, data };
  },
  names(window) { return [this.tool('names', window.id).stdout.trim()]; },
  focus() {},
  type() { return false; },
  close() { return this.tool('close', TITLE).status === 0; },
};
const display = SESSION === 'wayland' ? wayland : x11;

// -- processes ------------------------------------------------------------------------------

function appProcesses() {
  const list = [];
  for (const entry of readdirSync('/proc')) {
    if (!/^\d+$/.test(entry)) continue;
    try {
      const exe = readlinkSync(`/proc/${entry}/exe`);
      const cmdline = readFileSync(`/proc/${entry}/cmdline`, 'latin1').split('\0');
      if (!/\/lib\/ld-musl-x86_64\.so\.1$/.test(exe) || !cmdline.includes('--preload')) continue;
      list.push({ pid: Number(entry), exe, comm: readFileSync(`/proc/${entry}/comm`, 'utf8').trim(), root: exe.replace(/\/lib\/ld-musl-x86_64\.so\.1$/, ''), cmdline });
    } catch { /* gone, or not ours */ }
  }
  return list;
}
function leftovers() {
  const list = [];
  for (const entry of readdirSync('/proc')) {
    if (!/^\d+$/.test(entry)) continue;
    try {
      const exe = readlinkSync(`/proc/${entry}/exe`);
      if (/appimage_extracted|\.AppImage$|ld-musl/.test(exe) && !exe.startsWith(KIT)) list.push(exe);
    } catch { /* gone */ }
  }
  return list;
}
// Every file a process has mapped: anything executable, or any ELF, must live in the AppDir.
function mapsAudit(processes) {
  const foreign = new Set();
  const data = new Set();
  let mapped = 0;
  let rssKib = 0;
  for (const proc of processes) {
    let maps;
    try {
      maps = readFileSync(`/proc/${proc.pid}/maps`, 'utf8');
      rssKib += Number(/VmRSS:\s+(\d+)/.exec(readFileSync(`/proc/${proc.pid}/status`, 'utf8'))?.[1] ?? 0);
    } catch { continue; }
    for (const line of maps.split('\n')) {
      const [, permissions, file] = /^\S+ +(\S+) +\S+ +\S+ +\S+ +(.*)$/.exec(line) ?? [];
      if (!file) continue;
      if (!file.startsWith('/') || file.startsWith('/memfd:') || file.startsWith('/dev/') || file.startsWith('/SYSV') || file.endsWith(' (deleted)')) continue;
      mapped += 1;
      if (file.startsWith(proc.root + '/')) continue;
      if (permissions.includes('x') || /\.so(\.|$)/.test(file)) foreign.add(`${proc.comm}: ${file}`);
      else data.add(file);
    }
  }
  return { processes: processes.map((p) => p.comm).sort(), mappedFiles: mapped, foreignCode: [...foreign].sort(), hostData: [...data].sort(), rssMib: Math.round(rssKib / 1024) };
}

async function waitFor(what, test, timeoutMs, stepMs = 100) {
  const end = now() + timeoutMs;
  for (;;) {
    const value = await test();
    if (value) return value;
    if (now() > end) throw new Error(`timed out waiting for ${what}`);
    await sleep(stepMs);
  }
}
async function waitGone(child, timeoutMs) {
  if (child.exitCode !== null || child.signalCode !== null) return child.exitCode;
  return new Promise((resolve) => {
    const timer = setTimeout(() => resolve(undefined), timeoutMs);
    child.once('exit', (code) => { clearTimeout(timer); resolve(code); });
  });
}
const extractions = () => readdirSync(env.TMPDIR ?? '/tmp').filter((name) => name.startsWith('appimage_extracted_'));

// -- phase A: as a user ---------------------------------------------------------------------

async function userLaunch() {
  const log = path.join(OUT, 'app-a.log');
  const started = now();
  const appDir = env.LAUNCH_APPDIR;
  const child = spawn(appDir ? path.join(appDir, 'AppRun') : APPIMAGE, appDir ? [] : ['--appimage-extract-and-run'], {
    env: { ...env, APCY_RELOCATE_DEBUG: '1' },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  const chunks = [];
  child.stdout.on('data', (chunk) => chunks.push(chunk));
  child.stderr.on('data', (chunk) => chunks.push(chunk));
  try {
    const window = await waitFor('the window', () => display.window(), 120_000);
    result.timings.windowMs = now() - started;
    let image;
    let painted;
    await waitFor('a painted page', () => {
      image = display.shot();
      painted = stats(crop(image, window));
      // A release can have a sparse Home screen. The WebDriver phase checks its exact contents.
      return env.CONTENT === 'release' ? painted.colours > 8 && painted.foreground > 0.003 : painted.colours > 50 && painted.foreground > 0.02;
    }, 60_000, 150);
    result.timings.paintedMs = now() - started;
    check('window: appears with the configured size', window.width === 1280 && window.height === 768, window);
    const names = display.names(window);
    check('window: title is Practice Exam', names.some((line) => line.includes(`"${TITLE}"`) || line === TITLE), names);
    check('page: painted (screen capture)', true, painted);
    await sleep(1500);
    image = display.shot();
    writeFileSync(path.join(OUT, 'screen-a.png'), encodePng(image));
    result.paint = stats(crop(image, window));

    const processes = appProcesses();
    const audit = mapsAudit(processes);
    result.processes = audit;
    result.appDir = processes[0]?.root;
    if (appDir) check('processes: launched from the requested AppDir', processes.length >= 3 && processes.every(proc => proc.root === appDir), result.appDir);
    check('processes: program and both WebKit helpers run through the bundled loader',
      ['practice-exam', 'WebKitNetworkPr', 'WebKitWebProces'].every((name) => audit.processes.includes(name)), audit.processes);
    check('processes: no host library or executable code is mapped', audit.foreignCode.length === 0 && audit.mappedFiles > 100,
      { mappedFiles: audit.mappedFiles, foreign: audit.foreignCode });
    result.llvmpipeThreads = processes.map((proc) => {
      let count = 0;
      try { for (const task of readdirSync(`/proc/${proc.pid}/task`)) if (readFileSync(`/proc/${proc.pid}/task/${task}/comm`, 'utf8').includes('llvmpipe')) count += 1; } catch { /* gone */ }
      return `${proc.comm}:${count}`;
    });
    const environ = readFileSync(`/proc/${processes.find((p) => p.comm === 'practice-exam').pid}/environ`, 'latin1').split('\0');
    check('environment: no LD_LIBRARY_PATH or LD_PRELOAD is exported', !environ.some((line) => /^LD_(LIBRARY_PATH|PRELOAD)=/.test(line)));

    check('close: window close request is accepted', display.close());
    const code = await waitGone(child, 20_000);
    check('close: exits 0', code === 0, { code });
    await sleep(1000);
    check('close: no process is left', leftovers().length === 0, leftovers());
    // The pinned type-2 runtime keeps its --appimage-extract-and-run folder; recorded, not judged.
    result.extractionLeftBehind = extractions();
    const size = run('du', ['-sm', result.appDir]);
    result.extractedMib = size.status === 0 ? Number(size.stdout.split('\t')[0]) : null;
  } finally {
    if (child.exitCode === null) child.kill('SIGKILL');
    writeFileSync(log, Buffer.concat(chunks));
    const text = Buffer.concat(chunks).toString('utf8');
    result.refusedHostModules = [...new Set(text.split('\n').filter((line) => line.includes('libapcy-relocate.so: refusing')))];
    result.stderrLines = text.split('\n').filter(Boolean).length;
  }
}

// -- phases B and C: through WebDriver --------------------------------------------------------

async function driven(label, body) {
  const binary = env.LAUNCH_APPDIR ? path.join(env.LAUNCH_APPDIR, 'AppRun') : APPIMAGE;
  const port = 4444 + Math.floor(Math.random() * 500);
  const driverLog = [];
  const driver = spawn(`${KIT}/run`, ['WebKitWebDriver', `--port=${port}`, '--host=127.0.0.1'], {
    env: { ...env, TAURI_WEBVIEW_AUTOMATION: 'true', APPIMAGE_EXTRACT_AND_RUN: '1' },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  driver.stdout.on('data', (chunk) => driverLog.push(chunk));
  driver.stderr.on('data', (chunk) => driverLog.push(chunk));
  const client = new WebDriverClient(`http://127.0.0.1:${port}`);
  try {
    await client.waitReady(20_000);
    const started = now();
    await client.newSession({ 'webkitgtk:browserOptions': { binary, args: [] } }, { timeoutMs: 180_000 });
    result.timings[`${label}SessionMs`] = now() - started;
    await client.setTimeouts({ script: 30_000, pageLoad: 60_000, implicit: 0 });
    await waitFor('the page to load', async () => (await client.execute('return document.readyState')) === 'complete', 30_000);
    await body(client);
    // Close the way a user does; the driver then finds its browser gone.
    const closed = display.close();
    await waitFor('the app to exit', () => appProcesses().length === 0, 20_000).catch(() => {});
    check(`${label}: closes on the window close request`, closed && appProcesses().length === 0);
    await client.deleteSession({ timeoutMs: 5000 }).catch(() => {});
  } finally {
    driver.kill('SIGTERM');
    await waitGone(driver, 5000);
    for (const proc of appProcesses()) { try { process.kill(proc.pid, 'SIGKILL'); } catch { /* gone */ } }
    writeFileSync(path.join(OUT, `driver-${label}.log`), Buffer.concat(driverLog));
  }
}

const token = randomUUID();
const downloads = path.join(env.HOME, 'Downloads');

let importButton = null;   // where "Import an attempt file" sits once the page is scrolled to its end

async function catalogueSession(client) {
  if (env.CONTENT === 'release') {
    try {
      if (!env.EXPECTED_RELEASE) throw new Error('missing EXPECTED_RELEASE for the release launch');
      const { verifyWindow } = await import('/source/app/scripts/desktop-ci/release.mjs');
      const { expected } = JSON.parse(readFileSync(env.EXPECTED_RELEASE, 'utf8'));
      await verifyWindow(client, 'appimage', OUT, expected);
      check('page: the packaged release catalogue and rendered content match', true);
    } catch (error) {
      check('page: the packaged release catalogue and rendered content match', false, error.message);
    }
  } else {
    const titles = await client.execute(`return Array.from(document.querySelectorAll('.ExamList .ExamCard__title'), card => card.innerText)`);
    check('page: both fixture exams are listed', titles.length === 2 &&
      titles[0] === 'Fixture exam, mini' && titles[1] === 'Fixture exam, full', titles);
  }
}

async function firstSession(client) {
  importButton = await client.execute(`const button = document.querySelector('input[type=file]')?.previousElementSibling;
    if (!button) return null;
    scrollTo(0, document.documentElement.scrollHeight);
    const r = button.getBoundingClientRect();
    scrollTo(0, 0);
    return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), label: button.textContent.trim() }`);
  const page = await client.execute(`return {
    href: location.href, origin: self.origin, secure: isSecureContext, title: document.title,
    agent: navigator.userAgent, width: innerWidth, height: innerHeight,
    fonts: [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family + ' ' + f.weight + ' ' + f.style),
  }`);
  result.page = { href: page.href, origin: page.origin, agent: page.agent, inner: `${page.width}x${page.height}`, fontsLoaded: page.fonts.length };
  check('page: origin is tauri://localhost', page.origin === 'tauri://localhost' && page.href === 'tauri://localhost/', { href: page.href, origin: page.origin });
  check('page: secure context', page.secure === true);
  check('page: document title is Practice Exam', page.title === TITLE, page.title);
  await catalogueSession(client);
  check('page: vendored fonts are loaded', page.fonts.length > 0, page.fonts);

  // Keys typed at the display server (xdotool, XTEST) must reach a focused field.
  await client.execute(`const field = document.createElement('input'); field.id = 'apcy-matrix-field';
    field.setAttribute('aria-label', 'matrix'); document.body.prepend(field); field.focus(); return document.activeElement === field;`);
  const window = display.window();
  display.focus(window);
  await sleep(300);
  if (display.type('alpine 3.25 ok')) {
    const typed = await waitFor('typed text', async () => {
      const value = await client.execute(`return document.getElementById('apcy-matrix-field').value`);
      return value === 'alpine 3.25 ok' ? value : null;
    }, 8000).catch(async () => client.execute(`return document.getElementById('apcy-matrix-field').value`));
    check('keyboard: keys typed at the X server reach the page', typed === 'alpine 3.25 ok', { typed });
  } else {
    const field = await client.findElement('css selector', '#apcy-matrix-field');
    await client.sendKeys(field, 'alpine 3.25 ok');
    const typed = await client.execute(`return document.getElementById('apcy-matrix-field').value`);
    check('keyboard: WebDriver keys reach the page (no display-level injection on this session)', typed === 'alpine 3.25 ok', { typed });
  }
  writeFileSync(path.join(OUT, 'screen-b.png'), encodePng(display.shot()));
  await client.execute(`document.getElementById('apcy-matrix-field').remove()`);

  // Storage: written now, read after the relaunch.
  const stored = await client.execute(`localStorage.setItem('apcy-matrix:token', arguments[0]); return localStorage.getItem('apcy-matrix:token');`, [token]);
  check('storage: localStorage accepts a write', stored === token);

  // Export: the shell's download hook saves a marked own-origin blob into Downloads. Its staging
  // directory comes and goes while Downloads is read; export-check.mjs allows for that (#308).
  const before = listDownloads(downloads);
  const payload = JSON.stringify({ matrix: token });
  await client.execute(`const blob = new Blob([arguments[0]], { type: 'application/json' });
    const link = document.createElement('a'); link.href = URL.createObjectURL(blob) + '#attempt-export';
    link.download = 'ignored-name.json'; document.body.append(link); link.click(); link.remove();`, [payload]);
  // The check polls Downloads for its whole two-second settling interval, which also lets the engine
  // commit localStorage before the close.
  const exported = await awaitExport({ dir: downloads, before, payload, settleMs: 2000 });
  if (!exported.pass) {
    // On a miss the bytes that did arrive are the evidence, so keep them.
    const folder = path.join(OUT, 'export-miss');
    mkdirSync(folder, { recursive: true });
    for (const entry of exported.entries) if (entry.kind === 'file') writeFileSync(path.join(folder, entry.name), entry.bytes);
  }
  check('export: exactly one file with the exported bytes appears in Downloads, never with other bytes, and nothing is left behind',
    exported.pass, { downloads, payload, ...exported.detail });
}

async function secondSession(client) {
  const value = await client.execute(`return localStorage.getItem('apcy-matrix:token')`);
  check('storage: the value survives a relaunch', value === token, { expected: token, value });
  const data = path.join(env.HOME, '.local/share');
  result.dataFolders = existsSync(data) ? readdirSync(data) : [];
}

// -- phase D: GTK's own dialog, as a user -----------------------------------------------------
// The import button opens GTK's file chooser. GTK draws its icons through
// gdk-pixbuf, the MIME database and the bundled image loader programs, and it
// aborts the whole app when one of them is missing.

async function fileChooser() {
  if (SESSION !== 'x11' || !importButton) {
    result.notes.push(importButton ? 'file chooser not opened: no pointer input on this session' : 'file chooser not opened: this page has no import button');
    return;
  }
  const child = spawn(APPIMAGE, ['--appimage-extract-and-run'], { env, stdio: ['ignore', 'pipe', 'pipe'] });
  const chunks = [];
  child.stdout.on('data', (chunk) => chunks.push(chunk));
  child.stderr.on('data', (chunk) => chunks.push(chunk));
  try {
    const window = await waitFor('the window', () => display.window(), 120_000);
    await sleep(3000);
    display.focus(window);
    run('xdotool', ['mousemove', String(window.x + 640), String(window.y + 300)]);
    run('xdotool', ['key', 'End']);
    run('xdotool', ['click', '--repeat', '40', '--delay', '5', '5']);
    await sleep(1200);
    run('xdotool', ['mousemove', String(window.x + importButton.x), String(window.y + importButton.y), 'click', '1']);
    const dialog = await waitFor('the file chooser', () => {
      const found = run('xdotool', ['search', '--name', '^Select File$']).stdout.trim();
      return found ? found.split('\n').pop() : null;
    }, 15_000).catch(() => null);
    await sleep(2500);
    const alive = child.exitCode === null;
    check('dialog: the import button opens the file chooser and the app keeps running', Boolean(dialog) && alive,
      { button: importButton, dialog, alive, exit: child.exitCode, signal: child.signalCode });
    let drawn = null;
    if (dialog && alive) {
      const shell = run('xdotool', ['getwindowgeometry', '--shell', dialog]).stdout;
      const field = (name) => Number(new RegExp(`${name}=(-?\\d+)`).exec(shell)?.[1]);
      const image = display.shot();
      writeFileSync(path.join(OUT, 'screen-d.png'), encodePng(image));
      const area = { x: Math.max(0, field('X')), y: Math.max(0, field('Y')), width: field('WIDTH'), height: field('HEIGHT') };
      area.width = Math.min(area.width, image.width - area.x);
      area.height = Math.min(area.height, image.height - area.y);
      drawn = stats(crop(image, area));
      result.imageLoaders = appProcesses().map((proc) => proc.comm).filter((name) => name.startsWith('glycin'));
    }
    check('dialog: the file chooser is drawn', Boolean(drawn) && drawn.colours > 20 && drawn.foreground > 0.002, drawn);
    run('xdotool', ['key', 'Escape']);
    await sleep(800);
    display.close();
    const code = await waitGone(child, 20_000);
    check('dialog: the app closes normally afterwards', code === 0, { code });
  } finally {
    if (child.exitCode === null) child.kill('SIGKILL');
    for (const proc of appProcesses()) { try { process.kill(proc.pid, 'SIGKILL'); } catch { /* gone */ } }
    writeFileSync(path.join(OUT, 'app-d.log'), Buffer.concat(chunks));
  }
}

// -- phase E: printing, as a user (#307) ------------------------------------------------------
// "Print summary" calls window.print(). WebKitGTK answers with GTK's print dialog, run in a nested
// main loop while the page waits for it, so the page is still until the dialog closes. Under
// WebDriver no dialog opens at all, so a WebDriver session only seeds a finished attempt and finds
// the buttons; a user's launch then clicks them. The dialog is judged from its own window: on hosts
// whose Xvfb offers GLX, GTK draws on a GLX visual that is not the root window's, and `xwd -root`
// then shows such a window black although the server holds its pixels. That is what made the
// spike's dialog look unpainted.

let printSpots = null;   // Results on Home, then Print summary and Return to Home on Results

async function seedSession(client) {
  const attempt = await finishedAttempt();
  await client.execute(`localStorage.setItem(arguments[0], arguments[1]); setTimeout(() => location.reload(), 0); return true`, [attempt.key, attempt.value]);
  const centre = `const r = b.getBoundingClientRect(); return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2), visible: r.bottom <= innerHeight && r.top >= 0 };`;
  const find = `const b = [...document.querySelectorAll('[data-attempt="${attempt.id}"] button')].find((x) => /^Results/.test(x.getAttribute('aria-label') ?? x.textContent));`;
  const results = await waitFor('the seeded attempt on Home', () => client.execute(`scrollTo(0, 0); ${find} if (!b) return null; ${centre}`).catch(() => null), 30_000);
  await client.execute(`${find} b.click(); return true`);
  const button = (label) => `const b = [...document.querySelectorAll('button')].find((x) => x.textContent.trim() === '${label}'); if (!b) return null; ${centre}`;
  const print = await waitFor('Print summary', () => client.execute(button('Print summary')), 15_000);
  const home = await client.execute(button('Return to Home'));
  printSpots = { results, print, home };
  check('print: a finished attempt is seeded and its Results page has Print summary', [results, print, home].every((spot) => spot?.visible), printSpots);
  await client.execute(button('Return to Home').replace('if (!b) return null;', 'if (!b) return null; b.click();'));
  await sleep(2000);   // let the engine commit localStorage before the close
}

function windowShot(id) {
  const file = path.join(OUT, '.window.xwd');
  if (run('xwd', ['-id', id, '-silent', '-out', file]).status !== 0) throw new Error('xwd -id failed');
  return decodeXwd(readFileSync(file));
}
function geometry(id) {
  const shell = run('xdotool', ['getwindowgeometry', '--shell', id]).stdout;
  const field = (name) => Number(new RegExp(`${name}=(-?\\d+)`).exec(shell)?.[1]);
  return { x: field('X'), y: field('Y'), width: field('WIDTH'), height: field('HEIGHT') };
}
const digest = (image) => createHash('sha256').update(image.data).digest('hex');

async function printDialog() {
  if (SESSION !== 'x11' || !printSpots) {
    result.notes.push(printSpots ? 'print dialog not opened: no pointer input on this session' : 'print dialog not opened: no seeded attempt with this content');
    return;
  }
  // Left to itself, GTK's "Print to File" writes output.pdf to the working directory. The shell presets
  // it to a practice-summary PDF in Downloads instead (#307), so the app runs from an empty directory
  // that must stay empty.
  const work = mkdtempSync(path.join(env.TMPDIR ?? '/tmp', 'apcy-print-'));
  const child = spawn(APPIMAGE, ['--appimage-extract-and-run'], { env, cwd: work, stdio: ['ignore', 'pipe', 'pipe'] });
  const chunks = [];
  child.stdout.on('data', (chunk) => chunks.push(chunk));
  child.stderr.on('data', (chunk) => chunks.push(chunk));
  const findDialog = () => run('xdotool', ['search', '--onlyvisible', '--name', '^Print$']).stdout.trim().split('\n').filter(Boolean).pop() ?? null;
  try {
    const window = await waitFor('the window', () => display.window(), 120_000);
    await sleep(3000);
    display.focus(window);
    const click = (x, y) => run('xdotool', ['mousemove', String(x), String(y), 'click', '1']);
    let opened = 0;
    const openDialog = async () => {
      opened = Date.now();
      click(window.x + printSpots.results.x, window.y + printSpots.results.y);
      await sleep(2500);
      click(window.x + printSpots.print.x, window.y + printSpots.print.y);
      const dialog = await waitFor('the print dialog', findDialog, 15_000).catch(() => null);
      await sleep(1500);
      return dialog;
    };

    // 1. Open, see it drawn, cancel, and the page answers again. Nothing is saved.
    const before = listDownloads(downloads);
    let dialog = await openDialog();
    check('print: "Print summary" opens GTK\'s print dialog and the app keeps running', Boolean(dialog) && child.exitCode === null,
      { dialog, exit: child.exitCode, signal: child.signalCode });
    let drawn = null;
    if (dialog) {
      const own = windowShot(dialog);
      writeFileSync(path.join(OUT, 'screen-e.png'), encodePng(own));
      drawn = { ...stats(own), size: `${own.width}x${own.height}` };
      const area = geometry(dialog);
      const screen = display.shot();
      area.width = Math.min(area.width, screen.width - area.x);
      area.height = Math.min(area.height, screen.height - area.y);
      result.printDialogRootCapture = stats(crop(screen, area));   // recorded, not judged (see above)
    }
    check('print: the dialog is drawn (its own window capture)', Boolean(drawn) && drawn.colours > 20 && drawn.foreground > 0.002, drawn);
    if (dialog) {
      run('xdotool', ['windowfocus', '--sync', dialog]);
      run('xdotool', ['key', 'Escape']);
    }
    const cancelled = dialog ? await waitFor('the dialog to close', () => !findDialog(), 10_000).then(() => true, () => false) : false;
    const page = digest(windowShot(window.id));
    click(window.x + printSpots.home.x, window.y + printSpots.home.y);
    const answered = await waitFor('the page to change', () => digest(windowShot(window.id)) !== page, 10_000).then(() => true, () => false);
    const afterCancel = { downloads: listDownloads(downloads).filter((name) => !before.includes(name)), work: readdirSync(work) };
    check('print: Escape closes the dialog, saves nothing, and the page answers a click again',
      cancelled && answered && child.exitCode === null && afterCancel.downloads.length === 0 && afterCancel.work.length === 0,
      { cancelled, answered, exit: child.exitCode, ...afterCancel });

    // 2. Accept the dialog as it opens: no printer or file is picked, only Print is pressed. Print to File
    //    must be preselected with a practice-summary PDF in Downloads, and that is where the file must land.
    //    While the dialog is open, a file takes the default name (whichever second was stamped): it must
    //    survive untouched and the PDF must take the next number. The output waits in a private stage.
    dialog = await openDialog();
    let pdf = null;
    const late = [];
    let staged = [];
    if (dialog) {
      staged = listDownloads(downloads).filter((name) => /^\.practice-print-[0-9a-f]{16}$/.test(name));
      for (const name of collisionNames(opened, Date.now())) {
        try {
          writeFileSync(path.join(downloads, name), collisionBytes(name), { flag: 'wx' });
          late.push(name);
        } catch { /* already taken: not ours to judge */ }
      }
      const area = geometry(dialog);
      click(area.x + area.width - 55, area.y + area.height - 30);
      pdf = await waitFor('a practice-summary PDF in Downloads', () => {
        for (const name of listDownloads(downloads)) {
          if (before.includes(name) || late.includes(name) || !SUMMARY_NAME.test(name)) continue;
          try {
            const bytes = readFileSync(path.join(downloads, name));
            if (pdfPages(bytes) > 0) return bytes;
          } catch { /* still being written */ }
        }
        return null;
      }, 30_000).catch(() => null);
    }
    const printed = Date.now();
    const closedAfterPrint = await waitFor('the dialog to close', () => !findDialog(), 10_000).then(() => true, () => false);
    const verdict = judgePrint({ before: [...before, ...late], after: listDownloads(downloads), work: readdirSync(work), pdf, opened, printed });
    if (pdf && verdict.name) writeFileSync(path.join(OUT, 'print-summary.pdf'), pdf);
    check('print: accepting the dialog as it opens saves one practice-summary PDF to Downloads, none to the working directory, and the app keeps running',
      Boolean(dialog) && verdict.ok && closedAfterPrint && child.exitCode === null,
      { dialog, ...verdict, closedAfterPrint, exit: child.exitCode });
    const readBack = (name) => {
      const file = path.join(downloads, name);
      try {
        const stat = lstatSync(file);
        if (stat.isSymbolicLink()) return { name, kind: 'link' };
        if (stat.isDirectory()) return { name, kind: 'directory' };
        return { name, kind: 'file', bytes: readFileSync(file) };
      } catch { return { name, kind: 'missing' }; }
    };
    const collision = judgeCollision({ name: verdict.name, files: late.map(readBack) });
    if (staged.length !== 1) collision.reasons.push(`expected one private print stage in Downloads while the dialog was open, found ${staged.length}`);
    check('print: a file created at the default name while the dialog is open survives untouched, and the PDF takes the next number',
      Boolean(dialog) && late.length > 0 && collision.ok && staged.length === 1,
      { late, staged, summary: verdict.name, ...collision });

    display.close();
    const code = await waitGone(child, 20_000);
    check('print: the app closes normally afterwards', code === 0, { code });
  } finally {
    if (child.exitCode === null) child.kill('SIGKILL');
    for (const proc of appProcesses()) { try { process.kill(proc.pid, 'SIGKILL'); } catch { /* gone */ } }
    writeFileSync(path.join(OUT, 'app-e.log'), Buffer.concat(chunks));
    rmSync(work, { recursive: true, force: true });
    rmSync(path.join(OUT, '.window.xwd'), { force: true });
  }
}

// -- main -----------------------------------------------------------------------------------

mkdirSync(OUT, { recursive: true });
result.appimage = { file: path.basename(APPIMAGE), bytes: statSync(APPIMAGE).size, sha256: createHash('sha256').update(readFileSync(APPIMAGE)).digest('hex') };
let failure = null;
try {
  await userLaunch();
  if (env.LAUNCH_APPDIR) {
    await driven('catalogue', catalogueSession);
  } else {
    await driven('first', firstSession);
    await driven('second', secondSession);
    await fileChooser();
    if (env.CONTENT === 'dev' && SESSION === 'x11') {
      await driven('third', seedSession);
      await printDialog();
    } else {
      result.notes.push(SESSION === 'x11' ? 'print dialog not opened: no seeded attempt with this content' : 'print dialog not opened: no pointer input on this session');
    }
  }
  await waitFor('the last processes to end', () => leftovers().length === 0, 5000).catch(() => {});
  check('end: no process is left', leftovers().length === 0, leftovers());
} catch (error) {
  failure = error;
  result.error = String(error?.stack ?? error);
  console.log('ERROR ' + result.error);
  try { writeFileSync(path.join(OUT, 'screen-error.png'), encodePng(display.shot())); } catch { /* no display */ }
}
result.passed = !failure && Object.values(result.checks).every((entry) => entry.pass);
writeFileSync(path.join(OUT, 'result.json'), JSON.stringify(result, null, 2) + '\n');
console.log(`${result.passed ? 'PASSED' : 'FAILED'} ${Object.values(result.checks).filter((e) => e.pass).length}/${Object.keys(result.checks).length} checks`);
process.exit(result.passed ? 0 : 1);
