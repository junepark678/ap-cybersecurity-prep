import assert from 'node:assert/strict';
import { execFileSync, spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fakePng } from '../../desktop-smoke/fake-app.mjs';
import { RELEASE_IDENTIFIER } from '../../desktop-smoke/profile.mjs';
import { WebDriverClient, WebDriverError } from '../../desktop-smoke/webdriver.mjs';
import { expectedPage, verifyWindow } from './release.mjs';
import { launchWindows } from './windows-session.mjs';

// Keep expected failure reports out of the real Windows job's diagnostics.
test.beforeEach(t => { t.mock.method(console, 'error', () => {}); });

const expected = expectedPage({ schema_version: 1, exams: [] });
const page = { ...expected, origin: 'https://tauri.localhost' };
const screenshot = fakePng({ blank: false });
const publishPort = `
  function publish(port) {
    const fs = require('node:fs');
    const dir = require('node:path').dirname(process.env.MARKER);
    fs.mkdirSync(dir + '/Default', { recursive: true });
    fs.writeFileSync(process.env.MARKER, port + '\\r\\n/devtools/browser/private-endpoint');
  }
`;
const servePage = onListen => `
  const server = require('node:http').createServer((request, response) => {
    if (request.url !== '/json/list') return response.writeHead(404).end();
    response.end(JSON.stringify([{ type: 'page', url: 'https://tauri.localhost/' }]));
  }).listen(0, '127.0.0.1', () => { ${onListen} });
`;
const webview = servePage('publish(server.address().port); ready();');

// Exercise the real loopback target probe, WebDriver serialization and release
// assertions. Stand in for the two Windows programs and OS process inspection.
function fixture(context, { program = webview, window = page, handshake = '12345 12288 8192' } = {}) {
  const root = mkdtempSync(join(tmpdir(), 'nsis session '));
  const application = join(root, 'practice-exam.exe');
  const nativeDriver = join(root, 'msedgedriver.exe');
  writeFileSync(application, '');
  writeFileSync(nativeDriver, '');
  const marker = join(root, RELEASE_IDENTIFIER, 'EBWebView', 'DevToolsActivePort');
  const publishedPort = () => Number(readFileSync(marker, 'utf8').split('\n')[0]);
  const env = { LOCALAPPDATA: root, APCY_EDGE_DRIVER: nativeDriver, WebView2_User_Data_Folder: 'other',
    WebView2_Additional_Browser_Arguments: '--remote-debugging-port=9222', MARKER: marker };
  const events = [];
  const client = new WebDriverClient('http://127.0.0.1:4444', {
    async fetch(url, request) {
      const path = new URL(url).pathname;
      if (path === '/status') return Response.json({ value: { ready: true, build: { version: '158' } } });
      events.push(request.method + ' ' + path);
      if (path === '/session') {
        assert.deepEqual(JSON.parse(request.body), {
          capabilities: { alwaysMatch: {
            browserName: 'webview2', 'ms:edgeOptions': { debuggerAddress: '127.0.0.1:' + publishedPort() },
          } },
        });
        return Response.json({ value: { sessionId: 'one', capabilities: { browserVersion: '158' } } });
      }
      if (path.endsWith('/execute/sync')) return Response.json({ value: window });
      if (path.endsWith('/screenshot')) return Response.json({ value: screenshot.toString('base64') });
      if (path === '/session/one' && request.method === 'DELETE') return Response.json({ value: null });
      throw new Error('unexpected command ' + path);
    },
  });
  let child;
  const options = {
    env, startupMs: 5000,
    async start(config) {
      assert.equal(config.driverBin, 'tauri-driver');
      assert.equal(config.nativeDriver, nativeDriver);
      assert.equal(config.env.WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS, undefined);
      events.push('driver');
      return { client, pid: 123, async stop() { events.push('stop driver'); } };
    },
    async spawnApp(file, appEnv, work) {
      assert.equal(file, application);
      assert.notEqual(appEnv, env);
      assert.deepEqual(Object.keys(appEnv).filter(key => /^WEBVIEW2_/i.test(key)), ['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS']);
      assert.equal(appEnv.WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS,
        '--remote-debugging-address=127.0.0.1 --remote-debugging-port=0');
      context.after(() => assert.ok(!existsSync(work)));
      events.push('launch');
      // Start each scenario's short timeout only once its filesystem state is
      // observable. Slow profile creation must not turn an invalid port into ENOENT.
      const ready = `function ready() { console.log(${JSON.stringify(handshake)}); }\n`;
      child = spawn(process.execPath, ['-e', ready + publishPort + program], {
        stdio: ['ignore', 'pipe', 'ignore'], env: { ...process.env, ...appEnv },
      });
      await once(child, 'spawn');
      return child;
    },
    async inspect(pid, debugPort, diagnostics) {
      assert.equal(pid, 12345);
      if (diagnostics) {
        events.push('diagnostics');
        return { browsers: [], listeners: [], browserListeningPorts: [], portFlagSeen: false };
      }
      assert.equal(debugPort, publishedPort());
      events.push('inspect');
      return { listeners: [{ LocalAddress: '127.0.0.1', OwningProcess: 456 }], browsers: [456] };
    },
    async stop(app) {
      assert.equal(app, child);
      events.push('stop app');
      if (app.exitCode !== null || app.signalCode !== null) return;
      const exited = once(app, 'exit');
      app.kill();
      await exited;
    },
  };
  context.after(() => {
    child?.kill();
    rmSync(root, { recursive: true, force: true });
  });
  return {
    options, root, events, client,
    launch: (exe = application) => launchWindows(exe, root, driver => verifyWindow(driver, 'nsis', root, 'win32', expected), options),
    report: () => JSON.parse(readFileSync(join(root, 'nsis-session.json'))),
  };
}

test('launch the installed exe once, attach only after ownership, verify the release and close both trees', async t => {
  const { launch, report, root, events } = fixture(t);
  await launch();
  assert.deepEqual(events, [
    'driver', 'launch', 'inspect', 'inspect', 'POST /session', 'inspect', 'POST /session/one/execute/sync',
    'GET /session/one/screenshot', 'DELETE /session/one', 'stop app', 'stop driver',
  ]);
  assert.equal(report().browserPid, 456);
  assert.equal(report().appPid, 12345);
  assert.equal(report().launcherIntegrity, 12288);
  assert.equal(report().appIntegrity, 8192);
  assert.equal(report().activePortFileCreated, true);
  assert.ok(!JSON.stringify(report()).includes('private-endpoint'));
  assert.equal(report().driverVersion, '158');
  assert.equal(report().browserVersion, '158');
  assert.deepEqual(report().errors, []);
  assert.deepEqual(JSON.parse(readFileSync(join(root, 'nsis-page.json'))), page);
  assert.deepEqual(readFileSync(join(root, 'nsis-window.png')), screenshot);
});

test('require the matched EdgeDriver and a ready server before launch', async t => {
  const missing = fixture(t);
  delete missing.options.env.APCY_EDGE_DRIVER;
  await assert.rejects(missing.launch, /missing matched EdgeDriver/);
  assert.deepEqual(missing.events, []);
  const busy = fixture(t);
  busy.client.status = async () => ({ ready: false });
  await assert.rejects(busy.launch, /not ready/);
  assert.deepEqual(busy.events, ['driver', 'stop driver']);
});

test('a valid WebView2 marker may arrive after the launcher handshake', async t => {
  const program = 'ready();' + servePage('setTimeout(() => publish(server.address().port), 250);');
  const { launch, report } = fixture(t, { program });
  await launch();
  assert.equal(report().activePortFileCreated, true);
  assert.deepEqual(report().errors, []);
});

test('refuse an existing release profile before starting anything', async t => {
  const { root, launch, events } = fixture(t);
  mkdirSync(join(root, RELEASE_IDENTIFIER));
  await assert.rejects(launch, /existing release profile/);
  assert.deepEqual(events, []);
  assert.ok(existsSync(join(root, RELEASE_IDENTIFIER)));
});

test('an early app exit fails before attachment and records the exit code', async t => {
  const { launch, report, events } = fixture(t, { program: 'ready(); process.exit(7)' });
  await assert.rejects(launch, /exited early \(7\)/);
  assert.equal(report().appExitBeforeCleanup, 7);
  assert.equal(report().phases.at(-1).name, 'listener');
  assert.deepEqual(events, ['driver', 'launch', 'stop app', 'stop driver']);
});

test('launcher errors fail closed without a second launch at elevated integrity', async t => {
  const { launch, report, events } = fixture(t, { handshake: 'error restrict 5', program: 'ready();' });
  await assert.rejects(launch, /Windows launcher error restrict 5/);
  assert.equal(report().phases.at(-1).name, 'launch');
  assert.deepEqual(events, ['driver', 'launch', 'stop app', 'stop driver']);
  const elevated = fixture(t, { handshake: '12345 12288 12288' });
  await assert.rejects(elevated.launch, /standard integrity/);
  assert.deepEqual(elevated.events, events);
});

test('a live host can create the release folder without ever starting a WebView2 browser', async t => {
  const program = `
    require('node:fs').mkdirSync(require('node:path').resolve(process.env.MARKER, '../..'));
    ready();
    setInterval(() => {}, 1000);
  `;
  const { launch, report, events, options } = fixture(t, { program });
  options.startupMs = 400;
  await assert.rejects(launch, /DevToolsActivePort \(ENOENT\)/);
  assert.equal(report().releaseProfileCreated, true);
  assert.equal(report().webViewProfileCreated, false);
  assert.equal(report().activePortFileCreated, false);
  assert.deepEqual(report().diagnostics.browsers, []);
  assert.deepEqual(events, ['driver', 'launch', 'diagnostics', 'stop app', 'stop driver']);
});

test('invalid ports never select an endpoint, and diagnostic failures preserve the original error', async t => {
  for (const port of ['0', '65536', '1234/private']) {
    const { launch, report, events, options, root } = fixture(t, {
      program: `publish('${port}'); ready(); setInterval(() => {}, 1000);`,
    });
    options.startupMs = 400;
    options.inspect = async () => { throw new Error('private diagnostic data'); };
    await assert.rejects(launch, /DevToolsActivePort \(invalid\)/);
    assert.equal(report().debuggerAddress, undefined);
    assert.equal(report().defaultProfileCreated, true);
    assert.equal(report().activePortFileCreated, true);
    assert.deepEqual(report().diagnostics, { unavailable: true });
    assert.ok(!JSON.stringify(report()).includes('private'));
    assert.ok(!readFileSync(join(root, 'nsis-session.json'), 'utf8').includes('nsis session '));
    assert.deepEqual(events, ['driver', 'launch', 'stop app', 'stop driver']);
  }
});

test('a live executable with the wrong target cannot qualify', async t => {
  const { launch, options, events } = fixture(t, { program: webview.replace('tauri.localhost', 'wrong.localhost') });
  options.startupMs = 500;
  await assert.rejects(launch, /WebView2 did not expose the release page/);
  assert.deepEqual(events, ['driver', 'launch', 'inspect', 'diagnostics', 'stop app', 'stop driver']);
});

for (const [name, address, owner] of [['foreign owner', '127.0.0.1', 999], ['wildcard', '0.0.0.0', 456]]) {
  test('refuse a WebView2 endpoint with ' + name, async t => {
    const { launch, options, events, report } = fixture(t);
    options.inspect = async () => ({ listeners: [{ LocalAddress: address, OwningProcess: owner }], browsers: [456] });
    await assert.rejects(launch, /loopback listener/);
    assert.equal(report().phases.at(-1).name, 'ownership');
    assert.deepEqual(events, ['driver', 'launch', 'stop app', 'stop driver']);
  });
}

test('a process change during attachment invalidates the session before reading the page', async t => {
  const { launch, options, client, events } = fixture(t);
  options.inspect = async () => {
    const pid = client.sessionId ? 789 : 456;
    return { listeners: [{ LocalAddress: '127.0.0.1', OwningProcess: pid }], browsers: [pid] };
  };
  await assert.rejects(launch, /WebView2 changed/);
  assert.deepEqual(events, ['driver', 'launch', 'POST /session', 'DELETE /session/one', 'stop app', 'stop driver']);
});

test('ownership is checked again between discovery and attachment', async t => {
  const { launch, options, events } = fixture(t);
  let count = 0;
  options.inspect = async () => {
    const pid = ++count === 1 ? 456 : 789;
    return { listeners: [{ LocalAddress: '127.0.0.1', OwningProcess: pid }], browsers: [pid] };
  };
  await assert.rejects(launch, /WebView2 changed before attachment/);
  assert.deepEqual(events, ['driver', 'launch', 'stop app', 'stop driver']);
});

test('inspect only the app browser, relevant sockets and policy indicators without dumping private data', {
  skip: process.platform !== 'win32' && spawnSync('pwsh', ['-Version']).status !== 0,
}, () => {
  const command = `
    function Get-CimInstance {
      param($ClassName, $Filter)
      if ($Filter -ne "Name = 'msedgewebview2.exe' AND ParentProcessId = 12345") { throw 'wrong filter' }
      [pscustomobject]@{ ProcessId=456; CommandLine="private --remote-debugging-port=0 private" }
    }
    function Get-NetTCPConnection {
      param($State)
      [pscustomobject]@{ LocalAddress='127.0.0.1'; LocalPort=4567; OwningProcess=456 }
      [pscustomobject]@{ LocalAddress='192.0.2.4'; LocalPort=4321; OwningProcess=888 }
      [pscustomobject]@{ LocalAddress='127.0.0.1'; LocalPort=9876; OwningProcess=777 }
    }
    function Get-Item {
      param($LiteralPath, $ErrorAction)
      if ($LiteralPath -eq 'HKLM:\\Software\\Policies\\Microsoft\\Edge') {
        $key = [pscustomobject]@{}
        $key | Add-Member ScriptMethod GetValue { if ($args[0] -eq 'RemoteDebuggingAllowed') { 0 } }
        $key
      }
      if ($LiteralPath -eq 'HKCU:\\Software\\Policies\\Microsoft\\Edge\\WebView2\\UserDataFolder') {
        $key = [pscustomobject]@{}
        $key | Add-Member ScriptMethod GetValueNames { 'practice-exam.exe', 'private' }
        $key
      }
    }
    & ./windows-inspect.ps1 -AppPid 12345 -Port 4321 -Diagnostics
  `;
  const output = execFileSync('pwsh', ['-NoProfile', '-NonInteractive', '-Command', command], {
    cwd: import.meta.dirname, encoding: 'utf8',
  });
  assert.deepEqual(JSON.parse(output), {
    browsers: [456], browserListeningPorts: [4567], portFlagSeen: true,
    listeners: [{ LocalAddress: 'non-loopback', OwningProcess: 888 }],
    policies: [
      { hive: 'HKLM', debugBlocked: true, devToolsBlocked: false, webViewOverrides: [] },
      { hive: 'HKCU', debugBlocked: false, devToolsBlocked: false, webViewOverrides: ['UserDataFolder'] },
    ],
  });
});

// The native launcher performs its own handshake. Its preload runs without
// the ready() callback provided by the simulated launcher.
const nativePreload = `
    if (process.env.WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS !==
        '--remote-debugging-address=127.0.0.1 --remote-debugging-port=0') process.exit(7);
  ` + publishPort + servePage('publish(server.address().port);');

test('the native preload serves a page without a simulated launcher', async t => {
  const root = mkdtempSync(join(tmpdir(), 'native preload '));
  const marker = join(root, 'DevToolsActivePort');
  const preload = join(root, 'fake.cjs');
  writeFileSync(preload, nativePreload);
  const child = spawn(process.execPath, ['--require', preload, '-e', ''], {
    env: { ...process.env, MARKER: marker,
      WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS: '--remote-debugging-address=127.0.0.1 --remote-debugging-port=0' },
  });
  t.after(async () => {
    if (child.exitCode === null && child.signalCode === null) {
      const closed = once(child, 'close');
      child.kill();
      await closed;
    }
    rmSync(root, { recursive: true, force: true });
  });
  await t.waitFor(() => assert.match(readFileSync(marker, 'utf8'), /^\d+\r\n\/devtools\//), { timeout: 10_000 });
  const port = Number(readFileSync(marker, 'utf8').split('\n')[0]);
  const response = await fetch('http://127.0.0.1:' + port + '/json/list');
  assert.deepEqual(await response.json(), [{ type: 'page', url: 'https://tauri.localhost/' }]);
});

test('Windows launches a real standard integrity child, rejects its Node listener and stops the tree', {
  skip: process.platform !== 'win32',
}, async t => {
  const { launch, options, events, root, report } = fixture(t);
  const preload = join(root, 'fake.cjs');
  writeFileSync(preload, nativePreload);
  options.env = { ...process.env, ...options.env, NODE_OPTIONS: '--require="' + preload.replaceAll('\\', '/') + '"' };
  options.startupMs = 15_000;
  delete options.spawnApp;
  delete options.inspect;
  delete options.stop;
  await assert.rejects(() => launch(process.execPath), /loopback listener/);
  const { appPid, launcherPid, appIntegrity, listener, diagnostics } = report();
  assert.notEqual(appPid, launcherPid);
  assert.equal(appIntegrity, 8192);
  assert.equal(listener.listeners[0].OwningProcess, appPid);
  assert.deepEqual(diagnostics.browsers, []);
  await t.waitFor(() => assert.throws(() => process.kill(appPid, 0), { code: 'ESRCH' }), { timeout: 5000 });
  assert.deepEqual(events, ['driver', 'stop driver']);
});

test('a session timeout is diagnosed, cleaned up and rethrown without retry or page evidence', async t => {
  const { launch, client, events, report, root } = fixture(t);
  const timeout = new WebDriverError('timeout', 'POST /session exceeded 90000 ms');
  client.newSession = async (_, options) => {
    assert.equal(options.timeoutMs, 90_000);
    events.push('timeout');
    throw timeout;
  };
  await assert.rejects(launch, error => error === timeout);
  assert.deepEqual(events, ['driver', 'launch', 'inspect', 'inspect', 'timeout', 'stop app', 'stop driver']);
  assert.equal(report().phases.at(-1).name, 'session');
  assert.deepEqual(report().errors, [{ code: 'timeout', message: timeout.message }]);
  assert.deepEqual(JSON.parse(console.error.mock.calls[0].arguments[1]), report());
  assert.equal(existsSync(join(root, 'nsis-page.json')), false);
});

test('wrong installed content still fails and cleanup failures preserve the original error', async t => {
  const { launch, client, events, report } = fixture(t, { window: { ...page, lines: [...expected.lines, 'extra'] } });
  client.deleteSession = async () => { throw new Error('cannot close session'); };
  await assert.rejects(launch, AggregateError);
  assert.match(report().errors[0].message, /wrong or missing visible release content/);
  assert.equal(report().errors[1].message, 'cannot close session');
  assert.deepEqual(events.slice(-2), ['stop app', 'stop driver']);
});
