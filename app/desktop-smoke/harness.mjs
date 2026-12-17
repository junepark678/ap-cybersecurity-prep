// The real `ctx` of checks.mjs: tauri-driver, the app, the profile and the OS.
//
// Everything that touches a process, a socket or a folder lives here, so the
// checks stay platform-neutral and can be tested against a stand-in.

import { execFile } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { lstatSync, mkdirSync, readFileSync, readdirSync, realpathSync, rmSync, statSync, unlinkSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

import { checkpoint, EXPORT_NAME } from './checks.mjs';
import { findWindowsApp, killLeftovers, launchSecond, startDriver } from './driver.mjs';
import { appFoldersIn, assertIsolated, createProfile, createSharedProfile, realDataRoot, DEV_IDENTIFIER, RELEASE_IDENTIFIER } from './profile.mjs';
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
    const { stdout } =
      process.platform === 'win32' ? await run('where', [tool]) : await run('sh', ['-c', `command -v ${tool}`]);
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

/** A shared Downloads folder can change independently of the smoke, even after verification. */
export function trackDownloads(dir) {
  const smokeId = randomUUID();
  const existing = new Set(readdirSync(dir));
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
    list: () => readdirSync(dir)
      .filter((name) => !existing.has(name))
      .map((name) => ({ name, size: lstatSync(join(dir, name)).size }))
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
    cleanup() {
      for (const [name, { text, identity }] of owned) {
        if (fingerprint(name, text) === identity) unlinkSync(join(dir, name));
      }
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
  const linux = platform === 'linux';
  const profile = linux
    ? createProfile({ identifier, token: config.token, platform })
    : createSharedProfile({ identifier, token: config.token, acknowledged: Boolean(config.sharedProfile), resetDevData: Boolean(config.resetDevProfile) });
  assertIsolated(profile);
  const realBefore = linux ? appFoldersIn(realDataRoot()) : [];
  const downloads = trackDownloads(profile.downloads);
  const inbox = linux ? join(profile.root, 'inbox') : profile.inbox;
  mkdirSync(inbox, { recursive: true });
  const appReal = realpathSync(config.appPath);

  const sentinel = await startSentinel();
  const xdotool = platform === 'linux' && process.env.DISPLAY ? await which('xdotool') : null;
  const state = { driver: null, client: null, launches: 0, windowsAppPid: null };

  const ctx = {
    platform,
    options: {
      title: 'Practice Exam',
      expectedOrigin: platform === 'win32' ? 'https://tauri.localhost' : 'tauri://localhost',
      entryUrl: platform === 'win32' ? 'https://tauri.localhost/' : 'tauri://localhost/',
      killLossMs: config.killLossMs ?? 1500,
      appExportSelector: config.appExportSelector ?? null,
      appImportSelector: config.appImportSelector ?? null,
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
      env: profile.env,
      logDir: config.logDir,
      label: `tauri-driver-${state.launches}`,
    });
    state.client = state.driver.client;
    await state.client.newSession({ browserName: 'wry', 'tauri:options': { application: config.appPath } }, { timeoutMs: 90_000 });
    if (!linux) state.windowsAppPid = await findWindowsApp(state.driver, appReal);
    await state.client.setTimeouts({ script: 120_000, pageLoad: 60_000, implicit: 0 });
    await prepare();
  }

  // Windows teardown targets only the spawned driver tree. The observed app PID is
  // for waiting and reporting only, never a reason to kill an orphan or a reused PID.
  function appIsRunning() {
    if (linux) return processesWithToken(config.token).some((entry) => entry.exe === appReal);
    if (!state.windowsAppPid) return false;
    try {
      process.kill(state.windowsAppPid, 0);
      return true;
    } catch (error) {
      if (error.code !== 'ESRCH') return true;
      state.windowsAppPid = null;
      return false;
    }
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
    chord: (...names) => state.client.pressChord(...names.map((name) => KEY_NAMES[name] ?? name)),
    getRect: () => state.client.getWindowRect(),
    setRect: (rect) => state.client.setWindowRect(rect),
    handles: () => state.client.windowHandles(),
    clickSelector: async (selector) => state.client.clickElement(await state.client.css(selector)),
    sendKeysTo: async (selector, text) => state.client.sendKeys(await state.client.css(selector), text),
    screenshot: () => state.client.screenshot(),
  };

  const appProcesses = () => (linux ? processesWithToken(config.token) : []);
  const mainProcesses = () => appProcesses().filter((entry) => entry.exe === appReal);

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
    canCheckInstances: () => linux,
    canKill: () => linux,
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
      state.dropSource ??= buildDropSource(profile);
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
      return linux ? externalSockets(appProcesses().map((entry) => entry.pid)) : null;
    },
    async driverListeners() {
      return linux ? listeningSockets(appProcesses().map((entry) => entry.pid)) : null;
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
      if (!linux) return [];
      const own = [profile.downloads, join(profile.home, '.local'), join(profile.home, '.cache'), join(profile.home, '.config'), profile.runtime, profile.logs, inbox];
      return walk(profile.root).filter((file) => !own.some((dir) => file.startsWith(`${dir}/`)));
    },
  };

  ctx.profile = {
    async facts() {
      if (!linux) return null;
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
      const exited = await waitForNoApp(5000);
      if (linux) report.leftovers = await killLeftovers(config.token);
      else if (!exited) report.leftovers.push({ pid: state.windowsAppPid, exe: appReal });
      await sentinel.close();
      report.realProfileChanges = appFoldersIn(realDataRoot()).filter((name) => !realBefore.includes(name));
      if (profile.shared) downloads.cleanup();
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
