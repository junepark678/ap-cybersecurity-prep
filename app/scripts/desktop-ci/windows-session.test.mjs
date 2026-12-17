import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { RELEASE_IDENTIFIER } from '../../desktop-smoke/profile.mjs';
import { WebDriverClient, WebDriverError } from '../../desktop-smoke/webdriver.mjs';
import { catalogue, expected, verifyWindow } from './release.mjs';
import { launchWindows } from './windows-session.mjs';

// Keep expected failure reports out of the real Windows job's diagnostics.
test.beforeEach(t => { t.mock.method(console, 'error', () => {}); });

const page = { title: 'Practice Exam', origin: 'https://tauri.localhost', items: 0, catalogue, lines: expected };
const webview = `
  const port = Number(process.argv[1]);
  require('node:http').createServer((request, response) => {
    if (request.url !== '/json/list') return response.writeHead(404).end();
    response.end(JSON.stringify([{ type: 'page', url: 'https://tauri.localhost/' }]));
  }).listen(port, '127.0.0.1');
`;

// Exercise the real loopback target probe, WebDriver serialization and release
// assertions. Stand in for the two Windows programs and OS process inspection.
function fixture(context, { program = webview, window = page } = {}) {
  const root = mkdtempSync(join(tmpdir(), 'nsis session '));
  const application = join(root, 'practice-exam.exe');
  const nativeDriver = join(root, 'msedgedriver.exe');
  writeFileSync(application, '');
  writeFileSync(nativeDriver, '');
  const env = { LOCALAPPDATA: root, APCY_EDGE_DRIVER: nativeDriver, WebView2_User_Data_Folder: 'other' };
  const events = [];
  const client = new WebDriverClient('http://127.0.0.1:4444', {
    async fetch(url, request) {
      const path = new URL(url).pathname;
      if (path === '/status') return Response.json({ value: { ready: true, build: { version: '158' } } });
      events.push(request.method + ' ' + path);
      if (path === '/session') {
        assert.deepEqual(JSON.parse(request.body), {
          capabilities: { alwaysMatch: {
            browserName: 'webview2', 'ms:edgeOptions': { debuggerAddress: '127.0.0.1:' + port },
          } },
        });
        return Response.json({ value: { sessionId: 'one', capabilities: { browserVersion: '158' } } });
      }
      if (path.endsWith('/execute/sync')) return Response.json({ value: window });
      if (path.endsWith('/screenshot')) return Response.json({ value: Buffer.from('image').toString('base64') });
      if (path === '/session/one' && request.method === 'DELETE') return Response.json({ value: null });
      throw new Error('unexpected command ' + path);
    },
  });
  let child, port;
  const options = {
    env, startupMs: 5000,
    async start(config) {
      assert.equal(config.driverBin, 'tauri-driver');
      assert.equal(config.nativeDriver, nativeDriver);
      assert.equal(config.env.WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS, undefined);
      events.push('driver');
      return { client, pid: 123, async stop() { events.push('stop driver'); } };
    },
    spawnApp(file, args, config) {
      assert.equal(file, application);
      assert.deepEqual(args, []);
      assert.notEqual(config.env, env);
      assert.equal(config.env.WebView2_User_Data_Folder, undefined);
      const flags = config.env.WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS;
      assert.match(flags, /^--remote-debugging-address=127\.0\.0\.1 --remote-debugging-port=\d+$/);
      port = Number(flags.split('=').at(-1));
      events.push('launch');
      child = spawn(process.execPath, ['-e', program, String(port)], { stdio: 'ignore' });
      return child;
    },
    async inspect(pid, debugPort) {
      assert.equal(pid, child.pid);
      assert.equal(debugPort, port);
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
    launch: () => launchWindows(application, root, driver => verifyWindow(driver, 'nsis', root, 'win32'), options),
    report: () => JSON.parse(readFileSync(join(root, 'nsis-session.json'))),
  };
}

test('launch the installed exe once, attach only after ownership, verify the release and close both trees', async t => {
  const { launch, report, root, events } = fixture(t);
  await launch();
  assert.deepEqual(events, [
    'driver', 'launch', 'inspect', 'POST /session', 'inspect', 'POST /session/one/execute/sync',
    'GET /session/one/screenshot', 'DELETE /session/one', 'stop app', 'stop driver',
  ]);
  assert.equal(report().browserPid, 456);
  assert.equal(report().driverVersion, '158');
  assert.equal(report().browserVersion, '158');
  assert.deepEqual(report().errors, []);
  assert.deepEqual(JSON.parse(readFileSync(join(root, 'nsis-page.json'))), page);
  assert.equal(readFileSync(join(root, 'nsis-window.png'), 'utf8'), 'image');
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

test('refuse an existing release profile before starting anything', async t => {
  const { root, launch, events } = fixture(t);
  mkdirSync(join(root, RELEASE_IDENTIFIER));
  await assert.rejects(launch, /existing release profile/);
  assert.deepEqual(events, []);
  assert.ok(existsSync(join(root, RELEASE_IDENTIFIER)));
});

test('an early app exit fails before attachment and records the exit code', async t => {
  const { launch, report, events } = fixture(t, { program: 'process.exit(7)' });
  await assert.rejects(launch, /exited early \(7\)/);
  assert.equal(report().appExitBeforeCleanup, 7);
  assert.equal(report().phases.at(-1).name, 'webview');
  assert.deepEqual(events, ['driver', 'launch', 'stop app', 'stop driver']);
});

test('a live executable with the wrong target cannot qualify', async t => {
  const { launch, options, events } = fixture(t, { program: webview.replace('tauri.localhost', 'wrong.localhost') });
  options.startupMs = 500;
  await assert.rejects(launch, /WebView2 did not expose the release page/);
  assert.deepEqual(events, ['driver', 'launch', 'stop app', 'stop driver']);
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

test('Windows rejects a real Node listener and tears down its process', { skip: process.platform !== 'win32' }, async t => {
  const { launch, options, events } = fixture(t);
  delete options.inspect;
  delete options.stop;
  await assert.rejects(launch, /loopback listener/);
  assert.deepEqual(events, ['driver', 'launch', 'stop driver']);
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
  assert.deepEqual(events, ['driver', 'launch', 'inspect', 'timeout', 'stop app', 'stop driver']);
  assert.equal(report().phases.at(-1).name, 'session');
  assert.deepEqual(report().errors, [{ code: 'timeout', message: timeout.message }]);
  assert.deepEqual(JSON.parse(console.error.mock.calls[0].arguments[1]), report());
  assert.equal(existsSync(join(root, 'nsis-page.json')), false);
});

test('wrong installed content still fails and cleanup failures preserve the original error', async t => {
  const { launch, client, events, report } = fixture(t, { window: { ...page, lines: [...expected, 'extra'] } });
  client.deleteSession = async () => { throw new Error('cannot close session'); };
  await assert.rejects(launch, AggregateError);
  assert.match(report().errors[0].message, /wrong or missing visible release content/);
  assert.equal(report().errors[1].message, 'cannot close session');
  assert.deepEqual(events.slice(-2), ['stop app', 'stop driver']);
});
