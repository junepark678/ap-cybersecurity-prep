import assert from 'node:assert/strict';
import { execFile, spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, writeFileSync } from 'node:fs';
import { isAbsolute, join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { promisify } from 'node:util';
import { freePort, startDriver, windowsKillArgs } from '../../desktop-smoke/driver.mjs';
import { RELEASE_IDENTIFIER } from '../../desktop-smoke/profile.mjs';

const run = promisify(execFile);
const commandOptions = { windowsHide: true, timeout: 10_000 };

function running(app) {
  return app.exitCode === null && app.signalCode === null;
}

function requireRunning(app) {
  assert.ok(running(app), 'installed app exited early (' + (app.exitCode ?? app.signalCode) + ')');
}

async function stopApp(app) {
  if (!running(app)) return;
  // The app is a sibling of tauri-driver in attach mode. Only target our live child tree.
  let failure;
  try {
    await run('taskkill.exe', windowsKillArgs(app.pid), commandOptions);
  } catch (error) {
    if (!running(app)) return;
    failure = error;
    app.kill();
  }
  if (running(app)) await once(app, 'exit', { signal: AbortSignal.timeout(5000) });
  if (failure) throw failure;
}

// A free port can be claimed between allocation and launch. Require a loopback
// listener owned by the WebView2 browser of this particular installed process.
async function inspectListener(pid, port) {
  const command = `
    $ErrorActionPreference = 'Stop'
    $listeners = Get-NetTCPConnection -State Listen -LocalPort ${port}
    $children = Get-CimInstance Win32_Process -Filter "Name = 'msedgewebview2.exe' AND ParentProcessId = ${pid}"
    @{
      listeners = @($listeners | Select-Object LocalAddress,OwningProcess)
      browsers = @($children | ForEach-Object ProcessId)
    } | ConvertTo-Json -Compress`;
  const { stdout } = await run('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', command], commandOptions);
  return JSON.parse(stdout);
}

function browserPid({ listeners, browsers }) {
  const pid = listeners.find(row => row.LocalAddress === '127.0.0.1')?.OwningProcess;
  const local = listeners.every(row => row.OwningProcess === pid && ['127.0.0.1', '::1'].includes(row.LocalAddress));
  assert.ok(Number.isSafeInteger(pid) && pid > 0 && browsers.includes(pid) && local,
    'expected a loopback listener owned by the installed WebView2 app');
  return pid;
}

async function waitForPage(app, address, timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  let reason = 'no reply';
  do {
    requireRunning(app);
    try {
      const reply = await fetch('http://' + address + '/json/list', {
        redirect: 'error', signal: AbortSignal.timeout(1500),
      });
      const targets = await reply.json();
      if (reply.ok && targets.some(target => target.url === 'https://tauri.localhost/')) return;
      reason = 'HTTP ' + reply.status + ', missing release target';
    } catch (error) {
      reason = error.cause?.code ?? error.name;
    }
    await delay(200);
  } while (Date.now() < deadline);
  throw new Error(`WebView2 did not expose the release page within ${timeoutMs} ms (${reason})`);
}

// Use WebView2's attach flow so a stalled POST /session cannot hide whether
// the installed exe started, created a browser and loaded its own entry URL.
export async function launchWindows(application, evidence, verifyWindow, {
  env = process.env, start = startDriver, spawnApp = spawn, inspect = inspectListener, stop = stopApp,
  startupMs = 60_000,
} = {}) {
  const started = Date.now();
  const profile = env.LOCALAPPDATA && join(env.LOCALAPPDATA, RELEASE_IDENTIFIER);
  const report = { application, nativeDriver: env.APCY_EDGE_DRIVER, startupMs, sessionMs: 90_000, phases: [] };
  const phase = name => report.phases.push({ name, elapsedMs: Date.now() - started });
  const errors = [];
  let driver, app;
  try {
    phase('preflight');
    assert.ok(isAbsolute(application) && existsSync(application), 'missing installed executable');
    assert.ok(profile && isAbsolute(profile), 'missing LOCALAPPDATA');
    assert.ok(!existsSync(profile), 'refusing an existing release profile');
    assert.ok(report.nativeDriver && isAbsolute(report.nativeDriver) && existsSync(report.nativeDriver),
      'missing matched EdgeDriver from edge-driver.ps1');
    phase('driver');
    driver = await start({
      driverBin: 'tauri-driver', nativeDriver: report.nativeDriver, env, logDir: evidence, label: 'nsis-driver',
    });
    report.driverPid = driver.pid;
    const { client } = driver;
    const status = await client.status();
    report.driverVersion = status.build?.version;
    assert.equal(status.ready, true, 'EdgeDriver is not ready for a new session');
    const port = await freePort();
    const debuggerAddress = '127.0.0.1:' + port;
    report.debuggerAddress = debuggerAddress;
    phase('launch');
    // Inherited WebView2 overrides can redirect the profile or pause script execution.
    const appEnv = Object.fromEntries(Object.entries(env).filter(([key]) => !/^WEBVIEW2_/i.test(key)));
    appEnv.WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS =
      '--remote-debugging-address=127.0.0.1 --remote-debugging-port=' + port;
    app = spawnApp(application, [], { stdio: 'ignore', env: appEnv });
    await once(app, 'spawn');
    report.appPid = app.pid;
    phase('webview');
    await waitForPage(app, debuggerAddress, startupMs);
    phase('ownership');
    report.listener = await inspect(app.pid, port);
    report.browserPid = browserPid(report.listener);
    requireRunning(app);
    phase('session');
    // tauri:options would ask EdgeDriver to launch a second copy of the app.
    await client.newSession({
      browserName: 'webview2', 'ms:edgeOptions': { debuggerAddress },
    }, { timeoutMs: report.sessionMs });
    report.browserVersion = client.capabilities.browserVersion;
    assert.equal(browserPid(await inspect(app.pid, port)), report.browserPid, 'WebView2 changed during attachment');
    requireRunning(app);
    phase('window');
    await verifyWindow(client);
    requireRunning(app);
    phase('teardown');
  } catch (error) {
    errors.push(error);
  } finally {
    if (app) {
      report.appExitBeforeCleanup = app.exitCode ?? app.signalCode;
      report.releaseProfileCreated = existsSync(profile);
    }
    if (driver?.client.sessionId) await driver.client.deleteSession().catch(error => errors.push(error));
    if (app?.pid) await stop(app).catch(error => errors.push(error));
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
