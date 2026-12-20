// The W3C client against a fake WebDriver server over real loopback HTTP.
// Run with `node --test desktop-smoke/`.

import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { test } from 'node:test';

import { ELEMENT_KEY, KEYS, WebDriverClient, WebDriverError, isLoopbackHost, keyChord, unwrap } from './webdriver.mjs';

/** A server whose behaviour is a function of (method, path, body); every request is recorded. */
async function fakeDriver(handler) {
  const seen = [];
  const server = createServer((request, response) => {
    const chunks = [];
    request.on('data', (chunk) => chunks.push(chunk));
    request.on('end', async () => {
      const text = Buffer.concat(chunks).toString('utf8');
      const body = text ? JSON.parse(text) : undefined;
      seen.push({ method: request.method, path: request.url, body, type: request.headers['content-type'] });
      const reply = await handler(request.method, request.url, body);
      response.writeHead(reply.status ?? 200, { 'content-type': 'application/json' });
      response.end(reply.raw ?? JSON.stringify({ value: reply.value ?? null }));
    });
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  return {
    url: `http://127.0.0.1:${server.address().port}`,
    seen,
    close: () =>
      new Promise((resolve) => {
        server.close(() => resolve());
        server.closeAllConnections();
      }),
  };
}

const SESSION = 'abc123';
const standard = (method, path, body) => {
  if (method === 'POST' && path === '/session') return { value: { sessionId: SESSION, capabilities: { browserName: 'wry' } } };
  if (method === 'GET' && path === '/status') return { value: { ready: true } };
  if (path === `/session/${SESSION}/title`) return { value: 'Practice Exam' };
  if (path === `/session/${SESSION}/execute/sync`) return { value: { echoed: body } };
  if (path === `/session/${SESSION}/element`) return { value: { [ELEMENT_KEY]: 'el-1' } };
  if (path === `/session/${SESSION}/elements`) return { value: [{ [ELEMENT_KEY]: 'el-1' }, { [ELEMENT_KEY]: 'el-2' }] };
  if (path === `/session/${SESSION}/screenshot`) return { value: Buffer.from('PNGDATA').toString('base64') };
  if (method === 'DELETE' && path === `/session/${SESSION}`) return { value: null };
  if (path.startsWith(`/session/${SESSION}/`)) return { value: null };
  return { status: 404, value: { error: 'unknown command', message: `no ${method} ${path}` } };
};

test('only loopback HTTP drivers are accepted', () => {
  for (const url of ['http://127.0.0.1:4444', 'http://localhost:1', 'http://[::1]:9']) assert.doesNotThrow(() => new WebDriverClient(url), url);
  for (const url of ['http://example.com:4444', 'http://10.0.0.5:4444', 'https://127.0.0.1:4444', 'http://0.0.0.0:1', 'http://127.0.0.1.evil.test:1']) {
    assert.throws(() => new WebDriverClient(url), (error) => error instanceof WebDriverError && error.code === 'insecure driver url', url);
  }
  assert.equal(isLoopbackHost('LOCALHOST'), true);
  assert.equal(isLoopbackHost('8.8.8.8'), false);
});

test('new session sends alwaysMatch, keeps the id and addresses later requests with it', async () => {
  const driver = await fakeDriver(standard);
  try {
    const client = new WebDriverClient(driver.url);
    const value = await client.newSession({ browserName: 'wry', 'tauri:options': { application: '/x/app' } });
    assert.equal(client.sessionId, SESSION);
    assert.deepEqual(value.capabilities, { browserName: 'wry' });
    assert.deepEqual(driver.seen[0].body, { capabilities: { alwaysMatch: { browserName: 'wry', 'tauri:options': { application: '/x/app' } } } });
    assert.match(driver.seen[0].type, /^application\/json/);
    assert.equal(await client.title(), 'Practice Exam');
    assert.equal(driver.seen.at(-1).path, `/session/${SESSION}/title`);
    await client.deleteSession();
    assert.equal(client.sessionId, null);
    assert.deepEqual(driver.seen.at(-1), { method: 'DELETE', path: `/session/${SESSION}`, body: undefined, type: undefined });
    await assert.rejects(client.title(), (error) => error.code === 'invalid session id');
    await client.deleteSession(); // a second delete is a no-op
  } finally {
    await driver.close();
  }
});

test('execute passes the script and arguments and returns the value', async () => {
  const driver = await fakeDriver(standard);
  try {
    const client = new WebDriverClient(driver.url);
    await client.newSession({});
    const value = await client.execute('return arguments[0]', [{ a: 1 }, 'two']);
    assert.deepEqual(value, { echoed: { script: 'return arguments[0]', args: [{ a: 1 }, 'two'] } });
    await client.executeAsync('done()', [1]);
    assert.equal(driver.seen.at(-1).path, `/session/${SESSION}/execute/async`);
  } finally {
    await driver.close();
  }
});

test('protocol errors keep the W3C error code, message and status', async () => {
  const driver = await fakeDriver((method, path) => {
    if (path === '/session') return { value: { sessionId: SESSION, capabilities: {} } };
    if (path.endsWith('/element')) return { status: 404, value: { error: 'no such element', message: 'nothing matches #x', stacktrace: 'at fn' } };
    if (path.endsWith('/title')) return { status: 200, value: { error: 'javascript error', message: 'boom' } };
    return { raw: 'not json at all', status: 502 };
  });
  try {
    const client = new WebDriverClient(driver.url);
    await client.newSession({});
    await assert.rejects(client.css('#x'), (error) => {
      assert.ok(error instanceof WebDriverError);
      assert.equal(error.code, 'no such element');
      assert.equal(error.status, 404);
      assert.match(error.message, /nothing matches #x/);
      assert.equal(error.remote, 'at fn');
      return true;
    });
    await assert.rejects(client.title(), (error) => error.code === 'javascript error' && error.status === 200);
    await assert.rejects(client.currentUrl(), (error) => error.code === 'invalid response' && /not JSON/.test(error.message));
  } finally {
    await driver.close();
  }
});

test('unwrap rejects bodies without a value member and non-object bodies', () => {
  assert.equal(unwrap(200, '{"value":3}'), 3);
  assert.throws(() => unwrap(200, '{"nope":1}'), (error) => error.code === 'invalid response');
  assert.throws(() => unwrap(200, 'null'), (error) => error.code === 'invalid response');
  assert.throws(() => unwrap(500, '{"value":null}'), (error) => error.status === 500);
});

test('a slow driver times out and a closed port is unreachable', async () => {
  const driver = await fakeDriver(async (method, path) => {
    if (path === '/session') return { value: { sessionId: SESSION, capabilities: {} } };
    await new Promise((resolve) => setTimeout(resolve, 400));
    return { value: 'late' };
  });
  const client = new WebDriverClient(driver.url, { requestTimeoutMs: 100 });
  try {
    await client.newSession({});
    await assert.rejects(client.title(), (error) => error.code === 'timeout' && /exceeded 100 ms/.test(error.message));
  } finally {
    await driver.close();
  }
  await assert.rejects(client.status(), (error) => error.code === 'unreachable');
});

test('waitReady polls until the driver answers, or gives up', async () => {
  let calls = 0;
  const driver = await fakeDriver((method, path) => {
    calls += 1;
    return calls < 3 ? { status: 503, value: { error: 'unknown error', message: 'starting' } } : { value: { ready: true } };
  });
  try {
    const client = new WebDriverClient(driver.url);
    assert.deepEqual(await client.waitReady(3000, 20), { ready: true });
    assert.ok(calls >= 3);
  } finally {
    await driver.close();
  }
  const down = new WebDriverClient('http://127.0.0.1:1');
  await assert.rejects(down.waitReady(200, 20), (error) => error.code === 'timeout' && /not ready/.test(error.message));
});

test('elements, keys, actions and screenshots', async () => {
  const driver = await fakeDriver(standard);
  try {
    const client = new WebDriverClient(driver.url);
    await client.newSession({});
    assert.equal(await client.css('#a'), 'el-1');
    assert.deepEqual(await client.findElements('css selector', 'li'), ['el-1', 'el-2']);
    assert.deepEqual(client.elementRef('el-1'), { [ELEMENT_KEY]: 'el-1' });
    await client.sendKeys('el-1', '/tmp/file.json');
    assert.deepEqual(driver.seen.at(-1).body, { text: '/tmp/file.json' });
    await client.pressChord(KEYS.CONTROL, KEYS.ALT, 't');
    const [perform, release] = driver.seen.slice(-2);
    assert.equal(perform.path, `/session/${SESSION}/actions`);
    assert.equal(perform.method, 'POST');
    assert.equal(release.method, 'DELETE');
    assert.deepEqual(perform.body.actions[0].actions.map((action) => `${action.type}:${action.value}`), [
      `keyDown:${KEYS.CONTROL}`,
      `keyDown:${KEYS.ALT}`,
      'keyDown:t',
      'keyUp:t',
      `keyUp:${KEYS.ALT}`,
      `keyUp:${KEYS.CONTROL}`,
    ]);
    assert.equal((await client.screenshot()).toString(), 'PNGDATA');
  } finally {
    await driver.close();
  }
});

test('keyChord presses in order and releases in reverse', () => {
  const [source] = keyChord('a', 'b');
  assert.equal(source.type, 'key');
  assert.deepEqual(source.actions.map((action) => `${action.type[3]}${action.value}`), ['Da', 'Db', 'Ub', 'Ua']);
});
