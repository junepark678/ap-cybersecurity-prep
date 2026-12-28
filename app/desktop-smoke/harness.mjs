// The real `ctx` of checks.mjs: tauri-driver, the app, the profile and the OS.
//
// Everything that touches a process, a socket or a folder lives here, so the
// checks stay platform-neutral and can be tested against a stand-in.

import { execFile } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { lstatSync, mkdirSync, readFileSync, readdirSync, realpathSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

import { checkpoint, EXPORT_NAME } from './checks.mjs';
import { killLeftovers, launchSecond, startDriver } from './driver.mjs';
import { appFoldersIn, assertIsolated, createProfile, realDataRoot, DEV_IDENTIFIER, RELEASE_IDENTIFIER } from './profile.mjs';
import { externalSockets, listeningSockets, processesWithToken } from './procfs.mjs';
import * as probes from './probes.mjs';
import { startSentinel } from './sentinel.mjs';
import { KEYS } from './webdriver.mjs';

const run = promisify(execFile);
const sleep = (ms) => new Promise((resolveSleep) => setTimeout(resolveSleep, ms));

const KEY_NAMES = {
  Control: KEYS.CONTROL,
  Alt: KEYS.ALT,
  Shift: KEYS.SHIFT,
  Meta: KEYS.META,
  Tab: KEYS.TAB,
  Escape: KEYS.ESCAPE,
  Enter: KEYS.ENTER,
  ...Object.fromEntries(Array.from({ length: 12 }, (_, index) => [`F${index + 1}`, KEYS[`F${index + 1}`]])),
};

export async function which(tool) {
  try {
    const { stdout } = await run('sh', ['-c', 'command -v "$1"', 'sh', tool]);
    return stdout.split(/\r?\n/)[0].trim() || null;
  } catch {
    return null;
  }
}

// Compile once, only when a Linux drop check runs. The source process and its
// temporary binary belong to the isolated smoke profile, outside the app.
async function buildDropSource(profile) {
  const source = fileURLToPath(new URL('./drop-source.c', import.meta.url));
  const binary = join(profile.logs, 'drop-source');
  const options = { env: profile.env, timeout: 30_000 };
  const { stdout } = await run('pkg-config', ['--cflags', '--libs', 'gtk+-3.0', 'x11', 'xtst'], options);
  await run('cc', ['-std=c11', '-Wall', source, '-o', binary, ...stdout.trim().split(/\s+/)], options);
  return binary;
}

/** The page probes as async methods bound to whatever session is current. */
function makePage(getClient) {
  const page = {};
  for (const [name, fn] of Object.entries(probes)) {
    page[name] = async (...args) => {
      const script = `
        var done = arguments[arguments.length - 1];
        var args = Array.prototype.slice.call(arguments, 0, -1);
        try {
          Promise.resolve((${fn.toString()}).apply(null, args)).then(
            function (value) { done({ value: value === undefined ? null : value }); },
            function (error) { done({ error: String((error && error.stack) || error) }); });
        } catch (error) { done({ error: String((error && error.stack) || error) }); }`;
      const reply = await getClient().executeAsync(script, args, { timeoutMs: 125_000 });
      if (reply && reply.error) throw new Error(`probe ${name} failed in the page: ${reply.error}`);
      return reply.value;
    };
  }
  return page;
}

/**
 * Confirm that the expected export remains the same file. `fs` is replaceable for tests only.
 * The shell stages each export in a `.practice-export-*` directory inside Downloads and removes it as
 * soon as the file has its public name, so an entry can vanish between the listing and the lstat (#308).
 */
export function trackDownloads(dir, fs = { lstatSync, readdirSync }) {
  const smokeId = randomUUID();
  const existing = new Set(fs.readdirSync(dir));
  const owned = new Map();

  function fingerprint(name, text) {
    const path = join(dir, name);
    const file = lstatSync(path, { bigint: true, throwIfNoEntry: false });
    if (!file?.isFile() || file.ino === 0n || file.nlink !== 1n || file.size !== BigInt(Buffer.byteLength(text))) return null;
    if (!readFileSync(path).equals(Buffer.from(text))) return null;
    return [file.dev, file.ino, file.birthtimeNs, file.ctimeNs, file.mtimeNs].join(':');
  }

  return {
    smokeId,
    list: () => fs.readdirSync(dir)
      .filter((name) => !existing.has(name))
      .flatMap((name) => {
        const entry = fs.lstatSync(join(dir, name), { throwIfNoEntry: false });
        return entry ? [{ name, size: entry.size }] : [];
      })
      .sort((left, right) => left.name.localeCompare(right.name)),
    verifyExport(name, text) {
      if (existing.has(name) || !EXPORT_NAME.test(name) || JSON.parse(text).smokeId !== smokeId) return false;
      const identity = fingerprint(name, text);
      if (!identity) return false;
      const previous = owned.get(name);
      if (previous) return previous.identity === identity && previous.text === text;
      owned.set(name, { identity, text });
      return true;
    },
  };
}

/**
 * Build everything a run needs. Nothing starts until `start()`.
 *
 * @param {object} config
 * @param {string} config.appPath absolute path of the development build's binary
 * @param {string} config.driverBin `tauri-driver`
 * @param {string} [config.nativeDriver]
 * @param {string} config.token unique run token
 * @param {string} [config.identifier]
 * @param {string} [config.logDir] folder kept after the run for driver logs and screenshots
 */
export async function createHarness(config) {
  const platform = process.platform;
  const identifier = config.identifier ?? DEV_IDENTIFIER;
  const profile = createProfile({ identifier, token: config.token, platform });
  assertIsolated(profile);
  const realBefore = appFoldersIn(realDataRoot());
  const downloads = trackDownloads(profile.downloads);
  const inbox = join(profile.root, 'inbox');
  mkdirSync(inbox, { recursive: true });
  const appReal = realpathSync(config.appPath);
  const appDir = config.appDir && realpathSync(config.appDir);
  const isMain = appDir
    ? entry => entry.exe === join(appDir, 'lib/ld-musl-x86_64.so.1') &&
        entry.cmdline.includes(join(appDir, 'usr/bin/practice-exam'))
    : entry => entry.exe === appReal;

  const sentinel = await startSentinel();
  const xdotool = process.env.DISPLAY ? await which('xdotool') : null;
  const state = { driver: null, client: null, launches: 0 };

  const ctx = {
    platform,
    options: {
      title: 'Practice Exam',
      expectedOrigin: 'tauri://localhost',
      entryUrl: 'tauri://localhost/',
      killLossMs: config.killLossMs ?? 1500,
    },
    sleep,
    now: () => Date.now(),
    memo: {},
    ledger: [],
    notes: [],
    note: (text) => ctx.notes.push(text),
    sentinel: { url: sentinel.url, count: () => sentinel.count(), hits: sentinel.hits },
  };
  ctx.page = makePage(() => state.client);

  const prepare = async () => {
    // The page must be settled before the first probe: the catalogue script has run and the app has rendered.
    const end = Date.now() + 15_000;
    for (;;) {
      const identity = await ctx.page.identity();
      if (identity.readyState === 'complete') break;
      if (Date.now() > end) throw new Error('the page did not finish loading in 15 s');
      await sleep(100);
    }
    await ctx.page.installViolationLog();
    await ctx.page.installMarker(`marker-${config.token}-${state.launches}`);
  };

  async function open() {
    state.launches += 1;
    ctx.memo = {};
    state.driver = await startDriver({
      driverBin: config.driverBin,
      nativeDriver: config.nativeDriver,
      webKitDriver: Boolean(appDir),
      env: appDir ? { ...profile.env, TAURI_WEBVIEW_AUTOMATION: 'true' } : profile.env,
      logDir: config.logDir,
      label: `tauri-driver-${state.launches}`,
    });
    state.client = state.driver.client;
    const options = appDir ? { 'webkitgtk:browserOptions': { binary: config.appPath, args: [] } }
      : { browserName: 'wry', 'tauri:options': { application: config.appPath } };
    await state.client.newSession(options, { timeoutMs: 90_000 });
    await state.client.setTimeouts({ script: 120_000, pageLoad: 60_000, implicit: 0 });
    await prepare();
  }

  function appIsRunning() {
    return processesWithToken(config.token).some(isMain);
  }

  async function waitForNoApp(timeoutMs = 8000) {
    const end = Date.now() + timeoutMs;
    while (Date.now() < end) {
      if (!appIsRunning()) return true;
      await sleep(100);
    }
    return false;
  }

  async function close() {
    if (state.client?.sessionId) await state.client.deleteSession().catch(() => {});
    await state.driver?.stop();
    state.client = null;
    state.driver = null;
  }

  ctx.recover = async () => {
    try {
      await state.client.navigate(ctx.options.entryUrl);
    } catch {
      // the driver may refuse to leave an error page; the readiness poll below decides
    }
    await sleep(300);
    await prepare();
  };
  ctx.recoverIfReplaced = async () => {
    const marker = await ctx.page.readMarker().catch(() => ({ alive: false }));
    if (!marker.alive) await ctx.recover();
  };

  ctx.drive = {
    focusHome: async () => state.client.clickElement(await state.client.css('.Home__title')),
    chord: (...names) => state.client.pressChord(...names.map((name) => KEY_NAMES[name] ?? name)),
    getRect: () => state.client.getWindowRect(),
    setRect: (rect) => state.client.setWindowRect(rect),
    handles: () => state.client.windowHandles(),
    clickSelector: async (selector) => state.client.clickElement(await state.client.css(selector)),
    elementRect: async (selector) => state.client.elementRect(await state.client.css(selector)),
    sendKeysTo: async (selector, text) => state.client.sendKeys(await state.client.css(selector), text),
    clickAt: async (x, y) => {
      await state.client.performActions([{ type: 'pointer', id: 'smoke-mouse', parameters: { pointerType: 'mouse' }, actions: [
        { type: 'pointerMove', origin: 'viewport', x: Math.round(x), y: Math.round(y) },
        { type: 'pointerDown', button: 0 }, { type: 'pointerUp', button: 0 },
      ] }]);
      await state.client.releaseActions();
    },
    screenshot: () => state.client.screenshot(),
  };

  const appProcesses = () => processesWithToken(config.token);
  const mainProcesses = () => appProcesses().filter(isMain);

  async function windowIds() {
    const main = mainProcesses()[0];
    if (!xdotool || !main) return [];
    try {
      const { stdout } = await run(xdotool, ['search', '--pid', String(main.pid), '--onlyvisible', '--name', '.']);
      return stdout.split('\n').filter(Boolean);
    } catch {
      return [];
    }
  }

  ctx.app = {
    mainProcesses,
    canCheckInstances: () => true,
    canKill: () => true,
    canSendOsKeys: () => xdotool !== null,
    async nativeTitle() {
      if (!xdotool) return null;
      for (const id of await windowIds()) {
        try {
          const { stdout } = await run(xdotool, ['getwindowname', id]);
          if (stdout.trim()) return stdout.trim();
        } catch {
          // try the next window
        }
      }
      return null;
    },
    async dropUrl(href) {
      state.dropSource ??= config.dropSource ?? buildDropSource(profile);
      const binary = await state.dropSource;
      const { x, y, width, height } = await ctx.drive.getRect();
      const target = [Math.round(x + width / 2), Math.round(y + height / 2)];
      await run(binary, [...target.map(String), href], { env: profile.env, timeout: 8000 });
    },
    async sendOsKey(spec) {
      const [id] = await windowIds();
      if (!id) throw new Error('no visible app window found for an OS-level key');
      await run(xdotool, ['windowfocus', '--sync', id]).catch(() => {});
      await run(xdotool, ['key', '--clearmodifiers', spec]);
    },
    async externalSockets() {
      return externalSockets(appProcesses().map((entry) => entry.pid));
    },
    async driverListeners() {
      return listeningSockets(appProcesses().map((entry) => entry.pid));
    },
    secondLaunch: () => launchSecond({ appPath: config.appPath, env: profile.env }),
  };

  ctx.session = {
    async relaunch() {
      await checkpoint(ctx, 'before relaunch');
      await close();
      if (!(await waitForNoApp())) throw new Error('the app did not exit after its session was closed');
      await open();
    },
    /**
     * Terminate the app as `mode` says, then start it again over the same profile.
     * Returns the time of the signal, or null when no app process was found.
     */
    async crash(mode, beforeKill) {
      await checkpoint(ctx, 'before crash');
      const main = mainProcesses()[0];
      if (!main) return null;
      const helpers = appProcesses().filter((entry) => entry.pid !== main.pid && entry.ppid === main.pid);
      await beforeKill();
      const at = Date.now();
      if (mode === 'sigterm') process.kill(main.pid, 'SIGTERM');
      else {
        process.kill(main.pid, 'SIGKILL');
        if (mode === 'sigkill-tree') for (const helper of helpers) {
          try {
            process.kill(helper.pid, 'SIGKILL');
          } catch {
            // already gone
          }
        }
      }
      const end = Date.now() + 10_000;
      while (Date.now() < end && mainProcesses().length > 0) await sleep(50);
      await close();
      await killLeftovers(config.token);
      await sleep(500);
      await open();
      return at;
    },
  };

  const walk = (dir, out = []) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const full = join(dir, entry.name);
      if (entry.isDirectory()) walk(full, out);
      else out.push(full);
    }
    return out;
  };
  ctx.downloads = {
    dir: profile.downloads,
    smokeId: downloads.smokeId,
    list: downloads.list,
    verifyExport: downloads.verifyExport,
    read: async (name) => readFileSync(join(profile.downloads, name)),
    pathOf: (name) => join(profile.downloads, name),
    async place(name, text) {
      const path = join(inbox, name);
      writeFileSync(path, text);
      return path;
    },
    async remove(name) {
      rmSync(join(inbox, name), { force: true });
    },
    /** Files outside Downloads and the webview's own folders: a hostile name must never produce one. */
    async strays() {
      const own = [profile.downloads, join(profile.home, '.local'), join(profile.home, '.cache'), join(profile.home, '.config'), profile.runtime, profile.logs, inbox];
      return walk(profile.root).filter((file) => !own.some((dir) => file.startsWith(`${dir}/`)));
    },
  };

  ctx.profile = {
    async facts() {
      const folder = profile.dataFolder;
      let bytes = 0;
      let fileExists = false;
      try {
        bytes = statSync(profile.localStorageFile).size;
        fileExists = true;
      } catch {
        // reported below
      }
      let devExists = false;
      try {
        devExists = statSync(folder).isDirectory();
      } catch {
        // reported below
      }
      const here = appFoldersIn(profile.data);
      const realNow = appFoldersIn(realDataRoot());
      return {
        devFolder: folder,
        devFolderExists: devExists,
        localStorageFile: profile.localStorageFile,
        localStorageFileExists: fileExists,
        localStorageBytes: bytes,
        releaseFolders: here.filter((name) => name !== DEV_IDENTIFIER),
        realProfileChanges: realNow.filter((name) => !realBefore.includes(name)),
      };
    },
  };

  return {
    ctx,
    profile,
    sentinel,
    async start() {
      await open();
      return state.client.capabilities;
    },
    /** Close the session, stop everything, and report what teardown found. */
    async stop({ keepProfile = false } = {}) {
      const report = { leftovers: [], profileRemoved: false, realProfileChanges: [], driverLog: '' };
      try {
        await close();
      } catch (error) {
        report.closeError = String(error);
      }
      await waitForNoApp(5000);
      report.leftovers = await killLeftovers(config.token);
      await sentinel.close();
      report.realProfileChanges = appFoldersIn(realDataRoot()).filter((name) => !realBefore.includes(name));
      if (!keepProfile) {
        profile.cleanup();
        try {
          statSync(profile.root);
        } catch {
          report.profileRemoved = true;
        }
      } else {
        report.profileKept = profile.root;
      }
      return report;
    },
    async engine() {
      try {
        return (await ctx.page.identity()).userAgent;
      } catch {
        return null;
      }
    },
    resolvedApp: appReal,
    releaseIdentifier: RELEASE_IDENTIFIER,
    resolve,
  };
}
