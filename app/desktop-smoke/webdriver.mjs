// A small W3C WebDriver client over `fetch` (ADR 0002 section 7). No dependency.
//
// It speaks to one driver (`tauri-driver`) on the loopback interface and nothing
// else: a URL whose host is not loopback is refused before any request is made.
// Every request carries a timeout, and every protocol error becomes a
// `WebDriverError` that keeps the W3C error code.

import { Buffer } from 'node:buffer';

/** The W3C element reference key. */
export const ELEMENT_KEY = 'element-6066-11e4-a52e-4f735466cecf';

/** WebDriver "normalised" key code points (W3C section 17.4.2). */
export const KEYS = Object.freeze({
  NULL: '',
  BACKSPACE: '',
  TAB: '',
  ENTER: '',
  SHIFT: '',
  CONTROL: '',
  ALT: '',
  ESCAPE: '',
  SPACE: '',
  END: '',
  HOME: '',
  ARROW_LEFT: '',
  ARROW_UP: '',
  ARROW_RIGHT: '',
  ARROW_DOWN: '',
  DELETE: '',
  F1: '',
  F2: '',
  F3: '',
  F4: '',
  F5: '',
  F6: '',
  F7: '',
  F8: '',
  F9: '',
  F10: '',
  F11: '',
  F12: '',
  META: '',
});

const LOOPBACK_HOSTS = new Set(['127.0.0.1', 'localhost', '[::1]', '::1']);

/** True when `host` (a URL host or bare address) is a loopback address. */
export function isLoopbackHost(host) {
  return LOOPBACK_HOSTS.has(String(host).toLowerCase());
}

export class WebDriverError extends Error {
  /**
   * @param {string} code W3C error code (`no such element`, `timeout`, ...) or a client code
   * @param {string} message
   * @param {{status?: number, stacktrace?: string}} [extra]
   */
  constructor(code, message, extra = {}) {
    super(`${code}: ${message}`);
    this.name = 'WebDriverError';
    this.code = code;
    this.status = extra.status ?? 0;
    this.remote = extra.stacktrace ?? '';
  }
}

/**
 * Parse a WebDriver response body. A valid reply is a JSON object whose `value`
 * member carries the result, or `{ error, message }` for a failure.
 */
export function unwrap(status, text) {
  let body;
  try {
    body = JSON.parse(text);
  } catch {
    throw new WebDriverError('invalid response', `HTTP ${status} body is not JSON: ${text.slice(0, 200)}`, { status });
  }
  if (body === null || typeof body !== 'object' || !('value' in body)) {
    throw new WebDriverError('invalid response', `HTTP ${status} body has no "value": ${text.slice(0, 200)}`, { status });
  }
  const { value } = body;
  if (status >= 400 || (value && typeof value === 'object' && typeof value.error === 'string')) {
    const error = value && typeof value === 'object' ? value : {};
    throw new WebDriverError(error.error ?? 'unknown error', error.message ?? `HTTP ${status}`, {
      status,
      stacktrace: error.stacktrace,
    });
  }
  return value;
}

/** A pointer or key action sequence for `performActions`. */
export function keyChord(...keys) {
  // Press every key in order, then release in reverse: a chord such as Ctrl+Shift+1.
  const actions = [
    ...keys.map((value) => ({ type: 'keyDown', value })),
    ...[...keys].reverse().map((value) => ({ type: 'keyUp', value })),
  ];
  return [{ type: 'key', id: 'keyboard', actions }];
}

export class WebDriverClient {
  /**
   * @param {string} baseUrl driver URL, for example `http://127.0.0.1:4444`
   * @param {{requestTimeoutMs?: number, fetch?: typeof fetch}} [options]
   */
  constructor(baseUrl, options = {}) {
    const url = new URL(baseUrl);
    if (url.protocol !== 'http:' || !isLoopbackHost(url.hostname)) {
      throw new WebDriverError('insecure driver url', `the smoke talks to a loopback HTTP driver only, got ${baseUrl}`);
    }
    this.base = `${url.protocol}//${url.host}`;
    this.requestTimeoutMs = options.requestTimeoutMs ?? 30_000;
    this.fetch = options.fetch ?? globalThis.fetch;
    this.sessionId = null;
    this.capabilities = null;
  }

  async request(method, path, body, { timeoutMs } = {}) {
    const signal = AbortSignal.timeout(timeoutMs ?? this.requestTimeoutMs);
    let response;
    try {
      response = await this.fetch(`${this.base}${path}`, {
        method,
        headers: body === undefined ? {} : { 'content-type': 'application/json; charset=utf-8' },
        body: body === undefined ? undefined : JSON.stringify(body),
        signal,
      });
    } catch (error) {
      if (signal.aborted) throw new WebDriverError('timeout', `${method} ${path} exceeded ${timeoutMs ?? this.requestTimeoutMs} ms`);
      throw new WebDriverError('unreachable', `${method} ${path}: ${error?.cause?.code ?? error?.message ?? error}`);
    }
    return unwrap(response.status, await response.text());
  }

  session(path = '') {
    if (!this.sessionId) throw new WebDriverError('invalid session id', 'no session is open');
    return `/session/${this.sessionId}${path}`;
  }

  // -- server -------------------------------------------------------------------------------

  async status() {
    return this.request('GET', '/status');
  }

  /** Poll `/status` until the driver answers, or throw after `timeoutMs`. */
  async waitReady(timeoutMs = 20_000, intervalMs = 100) {
    const end = Date.now() + timeoutMs;
    let last;
    while (Date.now() < end) {
      try {
        return await this.status();
      } catch (error) {
        last = error;
        await new Promise((resolve) => setTimeout(resolve, intervalMs));
      }
    }
    throw new WebDriverError('timeout', `driver not ready after ${timeoutMs} ms (${last?.message ?? 'no reply'})`);
  }

  // -- sessions -----------------------------------------------------------------------------

  /** Open a session. `alwaysMatch` is merged under `capabilities`. */
  async newSession(alwaysMatch, { timeoutMs = 60_000 } = {}) {
    const value = await this.request('POST', '/session', { capabilities: { alwaysMatch } }, { timeoutMs });
    if (!value?.sessionId) throw new WebDriverError('invalid response', 'new session returned no sessionId');
    this.sessionId = value.sessionId;
    this.capabilities = value.capabilities ?? {};
    return value;
  }

  async deleteSession({ timeoutMs = 15_000 } = {}) {
    if (!this.sessionId) return;
    const path = this.session();
    this.sessionId = null;
    await this.request('DELETE', path, undefined, { timeoutMs });
  }

  // -- navigation and document --------------------------------------------------------------

  async navigate(url) {
    return this.request('POST', this.session('/url'), { url });
  }
  async currentUrl() {
    return this.request('GET', this.session('/url'));
  }
  async title() {
    return this.request('GET', this.session('/title'));
  }
  async pageSource() {
    return this.request('GET', this.session('/source'));
  }
  async refresh() {
    return this.request('POST', this.session('/refresh'), {});
  }
  async setTimeouts({ script, pageLoad, implicit }) {
    return this.request('POST', this.session('/timeouts'), { script, pageLoad, implicit });
  }

  // -- windows ------------------------------------------------------------------------------

  async windowHandle() {
    return this.request('GET', this.session('/window'));
  }
  async windowHandles() {
    return this.request('GET', this.session('/window/handles'));
  }
  async getWindowRect() {
    return this.request('GET', this.session('/window/rect'));
  }
  async setWindowRect(rect) {
    return this.request('POST', this.session('/window/rect'), rect);
  }
  async switchToWindow(handle) {
    return this.request('POST', this.session('/window'), { handle });
  }

  // -- scripts ------------------------------------------------------------------------------

  /** Execute Script: `script` is a function body; `args` are JSON values or element references. */
  async execute(script, args = []) {
    return this.request('POST', this.session('/execute/sync'), { script, args });
  }

  /** Execute Async Script: the body calls `arguments[arguments.length - 1](result)`. */
  async executeAsync(script, args = [], { timeoutMs } = {}) {
    return this.request('POST', this.session('/execute/async'), { script, args }, { timeoutMs });
  }

  // -- elements -----------------------------------------------------------------------------

  async findElement(using, value) {
    const ref = await this.request('POST', this.session('/element'), { using, value });
    return ref[ELEMENT_KEY];
  }
  async findElements(using, value) {
    const refs = await this.request('POST', this.session('/elements'), { using, value });
    return refs.map((ref) => ref[ELEMENT_KEY]);
  }
  css(selector) {
    return this.findElement('css selector', selector);
  }
  elementRef(id) {
    return { [ELEMENT_KEY]: id };
  }
  async elementText(id) {
    return this.request('GET', this.session(`/element/${id}/text`));
  }
  async elementProperty(id, name) {
    return this.request('GET', this.session(`/element/${id}/property/${name}`));
  }
  async elementRect(id) {
    return this.request('GET', this.session(`/element/${id}/rect`));
  }
  async clickElement(id) {
    return this.request('POST', this.session(`/element/${id}/click`), {});
  }
  async clearElement(id) {
    return this.request('POST', this.session(`/element/${id}/clear`), {});
  }
  /** Send keys to an element; for `<input type=file>` the text is an absolute file path. */
  async sendKeys(id, text) {
    return this.request('POST', this.session(`/element/${id}/value`), { text });
  }

  // -- actions ------------------------------------------------------------------------------

  async performActions(actions) {
    return this.request('POST', this.session('/actions'), { actions });
  }
  async releaseActions() {
    return this.request('DELETE', this.session('/actions'));
  }
  /** Press a key chord (see `keyChord`), then release every key. */
  async pressChord(...keys) {
    await this.performActions(keyChord(...keys));
    await this.releaseActions();
  }

  // -- prompts and capture ------------------------------------------------------------------

  async dismissAlert() {
    return this.request('POST', this.session('/alert/dismiss'), {});
  }
  async acceptAlert() {
    return this.request('POST', this.session('/alert/accept'), {});
  }
  /** Screenshot as PNG bytes. */
  async screenshot() {
    const base64 = await this.request('GET', this.session('/screenshot'));
    return Buffer.from(base64, 'base64');
  }
}
