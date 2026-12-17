import assert from 'node:assert/strict';
import { execFile, spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { basename, dirname, isAbsolute, join } from 'node:path';
import { createInterface } from 'node:readline';
import { setTimeout as delay } from 'node:timers/promises';
import { promisify } from 'node:util';
import { startDriver } from '../../desktop-smoke/driver.mjs';
import { RELEASE_IDENTIFIER } from '../../desktop-smoke/profile.mjs';

const run = promisify(execFile);
const commandOptions = { windowsHide: true, timeout: 10_000 };

function running(launcher) {
  return launcher.exitCode === null && launcher.signalCode === null;
}

function requireRunning(launcher) {
  assert.ok(running(launcher), 'installed app exited early (' + (launcher.exitCode ?? launcher.signalCode) + ')');
}

async function stopApp(launcher) {
  if (!running(launcher)) return;
  // The live child owns the only handle to its kill-on-close Windows job.
  const exited = once(launcher, 'exit', { signal: AbortSignal.timeout(5000) });
  launcher.kill();
  await exited;
}

// Build outside both the installed tree and uploaded evidence. The launcher
// waits on the installed process handle, so teardown targets its live tree.
async function spawnInstalled(application, env, work) {
  const launcher = join(work, 'windows-launch.exe');
  const clang = join(process.env.ProgramFiles, 'LLVM', 'bin', 'clang.exe');
  await run(clang, [join(import.meta.dirname, 'windows-launch.c'), '-o', launcher, '-fuse-ld=lld', '-ladvapi32'],
    { ...commandOptions, cwd: work, timeout: 30_000 });
  const child = spawn(launcher, [application], {
    cwd: dirname(application), windowsHide: true, stdio: ['ignore', 'pipe', 'ignore'], env,
  });
  await once(child, 'spawn');
  return child;
}

async function readLaunch(launcher) {
  const lines = createInterface({ input: launcher.stdout, signal: AbortSignal.timeout(10_000) });
  for await (const line of lines) {
    if (/^error [a-z]+ \d+$/.test(line)) throw new Error('Windows launcher ' + line);
    assert.match(line, /^[1-9]\d* \d+ \d+$/, 'invalid Windows launcher response');
    const [appPid, launcherIntegrity, appIntegrity] = line.split(' ').map(Number);
    assert.ok(appIntegrity <= 8192, 'expected a standard integrity WebView2 host');
    return { appPid, launcherIntegrity, appIntegrity };
  }
  throw new Error('Windows launcher did not report the installed process');
}

async function inspectListener(pid, port, diagnostics = false) {
  const args = ['-NoProfile', '-NonInteractive', '-File', join(import.meta.dirname, 'windows-inspect.ps1'),
    '-AppPid', String(pid), '-Port', String(port), ...(diagnostics ? ['-Diagnostics'] : [])];
  const { stdout } = await run('pwsh.exe', args, commandOptions);
  return JSON.parse(stdout);
}

function browserPid({ listeners, browsers }) {
  const pid = listeners.find(row => row.LocalAddress === '127.0.0.1')?.OwningProcess;
  const local = listeners.every(row => row.OwningProcess === pid && ['127.0.0.1', '::1'].includes(row.LocalAddress));
  assert.ok(Number.isSafeInteger(pid) && pid > 0 && browsers.includes(pid) && local,
    'expected a loopback listener owned by the installed WebView2 app');
  return pid;
}

// WebView2 binds its own port and publishes it in the fresh user data folder.
// Never use or log the WebSocket endpoint on the second line.
async function waitForPort(launcher, webview, deadline) {
  const marker = join(webview, 'DevToolsActivePort');
  let reason = 'missing';
  do {
    requireRunning(launcher);
    try {
      const port = Number(readFileSync(marker, 'utf8').match(/^([1-9]\d{0,4})\r?\n/)?.[1]);
      if (port <= 65535) return port;
      reason = 'invalid';
    } catch (error) {
      reason = error.code;
    }
    await delay(200);
  } while (Date.now() < deadline);
  throw new Error('WebView2 did not publish a valid DevToolsActivePort (' + reason + ')');
}

async function waitForPage(launcher, address, deadline) {
  let reason = 'no reply';
  while (Date.now() < deadline) {
    requireRunning(launcher);
    try {
      const reply = await fetch('http://' + address + '/json/list', {
        redirect: 'error', signal: AbortSignal.timeout(Math.max(1, Math.min(1500, deadline - Date.now()))),
      });
      const targets = await reply.json();
      if (reply.ok && targets.some(target => target.type === 'page' && target.url === 'https://tauri.localhost/')) return;
      reason = 'HTTP ' + reply.status + ', missing release target';
    } catch (error) {
      reason = error.cause?.code ?? error.name;
    }
    await delay(200);
  }
  throw new Error(`WebView2 did not expose the release page within the startup budget (${reason})`);
}

// Use WebView2's attach flow so a stalled POST /session cannot hide whether
// the installed exe started, created a browser and loaded its own entry URL.
export async function launchWindows(application, evidence, verifyWindow, {
  env = process.env, start = startDriver, spawnApp = spawnInstalled, inspect = inspectListener, stop = stopApp,
  startupMs = 60_000,
} = {}) {
  const started = Date.now();
  const profile = env.LOCALAPPDATA && join(env.LOCALAPPDATA, RELEASE_IDENTIFIER);
  const webview = profile && join(profile, 'EBWebView');
  const nativeDriver = env.APCY_EDGE_DRIVER;
  const report = { application: basename(application), nativeDriver: nativeDriver && basename(nativeDriver),
    startupMs, sessionMs: 90_000, phases: [] };
  const phase = name => report.phases.push({ name, elapsedMs: Date.now() - started });
  const errors = [];
  let driver, launcher, work, port;
  try {
    phase('preflight');
    assert.ok(isAbsolute(application) && existsSync(application), 'missing installed executable');
    assert.ok(profile && isAbsolute(profile), 'missing LOCALAPPDATA');
    assert.ok(!existsSync(profile), 'refusing an existing release profile');
    assert.ok(nativeDriver && isAbsolute(nativeDriver) && existsSync(nativeDriver),
      'missing matched EdgeDriver from edge-driver.ps1');
    phase('driver');
    driver = await start({
      driverBin: 'tauri-driver', nativeDriver, env, logDir: evidence, label: 'nsis-driver',
    });
    report.driverPid = driver.pid;
    const { client } = driver;
    const status = await client.status();
    report.driverVersion = status.build?.version;
    assert.equal(status.ready, true, 'EdgeDriver is not ready for a new session');
    phase('launch');
    // Inherited WebView2 overrides can redirect the profile or pause script execution.
    const appEnv = Object.fromEntries(Object.entries(env).filter(([key]) => !/^WEBVIEW2_/i.test(key)));
    appEnv.WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS =
      '--remote-debugging-address=127.0.0.1 --remote-debugging-port=0';
    work = mkdtempSync(join(tmpdir(), 'nsis-launch-'));
    launcher = await spawnApp(application, appEnv, work);
    report.launcherPid = launcher.pid;
    Object.assign(report, await readLaunch(launcher));
    const deadline = Date.now() + startupMs;
    phase('listener');
    port = await waitForPort(launcher, webview, deadline);
    const debuggerAddress = '127.0.0.1:' + port;
    report.debuggerAddress = debuggerAddress;
    phase('ownership');
    report.listener = await inspect(report.appPid, port);
    report.browserPid = browserPid(report.listener);
    phase('webview');
    await waitForPage(launcher, debuggerAddress, deadline);
    requireRunning(launcher);
    assert.equal(browserPid(await inspect(report.appPid, port)), report.browserPid, 'WebView2 changed before attachment');
    requireRunning(launcher);
    phase('session');
    // tauri:options would ask EdgeDriver to launch a second copy of the app.
    await client.newSession({
      browserName: 'webview2', 'ms:edgeOptions': { debuggerAddress },
    }, { timeoutMs: report.sessionMs });
    report.browserVersion = client.capabilities.browserVersion;
    assert.equal(browserPid(await inspect(report.appPid, port)), report.browserPid, 'WebView2 changed during attachment');
    requireRunning(launcher);
    phase('window');
    await verifyWindow(client);
    requireRunning(launcher);
    phase('teardown');
  } catch (error) {
    errors.push(error);
    if (report.appPid && running(launcher) && ['listener', 'ownership', 'webview'].includes(report.phases.at(-1).name)) {
      report.diagnostics = await inspect(report.appPid, port ?? 0, true).catch(() => ({ unavailable: true }));
    }
  } finally {
    if (launcher) {
      report.appExitBeforeCleanup = launcher.exitCode ?? launcher.signalCode;
      report.releaseProfileCreated = existsSync(profile);
      report.webViewProfileCreated = existsSync(webview);
      report.defaultProfileCreated = existsSync(join(webview, 'Default'));
      report.activePortFileCreated = existsSync(join(webview, 'DevToolsActivePort'));
    }
    if (driver?.client.sessionId) await driver.client.deleteSession().catch(error => errors.push(error));
    if (launcher?.pid) await stop(launcher).catch(error => errors.push(error));
    if (work) await rm(work, { recursive: true, force: true }).catch(error => errors.push(error));
    if (driver) await driver.stop().catch(error => errors.push(error));
    report.elapsedMs = Date.now() - started;
    report.errors = errors.map(error => ({ code: error.code, message: error.message.slice(0, 2000) }));
    try {
      writeFileSync(join(evidence, 'nsis-session.json'), JSON.stringify(report, null, 2) + '\n', { flag: 'wx' });
    } catch (error) {
      errors.push(error);
    }
    if (errors.length) console.error('NSIS launch failed', JSON.stringify(report));
  }
  if (errors.length === 1) throw errors[0];
  if (errors.length) throw new AggregateError(errors, 'installed Windows launch or cleanup failed');
}
