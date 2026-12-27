// Functions that run inside the page, sent through WebDriver `execute` (ADR 0002
// section 7: "Its probes run through WebDriver `execute`; no test hook enters the
// bundle"). Each one is serialised with `Function.prototype.toString`, so it must
// be self-contained: no closure variables, no imports, plain ES2020.
//
// The probes keep their own state under one `Symbol.for('apcy.smoke')` property of
// `window`, which exists only in a page a smoke is driving. They write no
// attribute `style` and no inline script: the page's policy refuses both, and the
// probes that try to do so are the CSP checks themselves.

/** Identity of the document and the window. */
export function identity() {
  const keys = Object.keys(window).filter((key) => /^__TAURI/.test(key));
  return {
    title: document.title,
    origin: self.origin,
    href: location.href,
    secure: self.isSecureContext,
    tauriGlobal: typeof window.__TAURI__,
    tauriKeys: keys,
    userAgent: navigator.userAgent,
    inner: [window.innerWidth, window.innerHeight],
    outer: [window.outerWidth, window.outerHeight],
    devicePixelRatio: window.devicePixelRatio,
    readyState: document.readyState,
    lang: document.documentElement.lang,
    colorScheme: getComputedStyle(document.documentElement).colorScheme,
  };
}

/** The exam catalogue as the page holds it, and as it renders. */
export function catalogue() {
  const data = (window.APCY_DATA ?? {}).catalog ?? null;
  const exams = data && Array.isArray(data.exams) ? data.exams : [];
  const text = document.body ? document.body.innerText : '';
  const rendered = exams.map((exam) => {
    // The smallest elements that mention the title; the count must sit in the same list entry.
    const nodes = [...document.querySelectorAll('body *')].filter(
      (node) => node.children.length === 0 && (node.textContent ?? '').includes(exam.title),
    );
    let scope = nodes[0] ?? null;
    for (let depth = 0; scope && depth < 4; depth += 1) {
      if (new RegExp(`(^|\\D)${exam.question_count}(\\D|$)`).test(scope.innerText ?? '')) break;
      scope = scope.parentElement;
    }
    return {
      id: exam.id,
      title: exam.title,
      titleShown: nodes.length > 0,
      countShown: !!scope && new RegExp(`(^|\\D)${exam.question_count}(\\D|$)`).test(scope.innerText ?? ''),
    };
  });
  return {
    schemaVersion: data ? data.schema_version : null,
    exams: exams.map((exam) => ({
      id: exam.id,
      title: exam.title,
      hash: exam.hash,
      order: exam.order,
      count: exam.question_count,
      questions: exam.questions,
      answers: exam.answers,
    })),
    rendered,
    bodyTextLength: text.length,
    registeredKeys: Object.keys(window.APCY_DATA ?? {}),
  };
}

/** Load one classic data script by relative URL and report what registered. Async. */
export function loadScript(src) {
  return new Promise((resolve) => {
    const before = Object.keys(window.APCY_DATA ?? {});
    const script = document.createElement('script');
    let outcome = 'timeout';
    const finish = () => {
      const after = Object.keys(window.APCY_DATA ?? {});
      resolve({ outcome, added: after.filter((key) => !before.includes(key)), src });
    };
    script.addEventListener('load', () => {
      outcome = 'load';
      finish();
    });
    script.addEventListener('error', () => {
      outcome = 'error';
      finish();
    });
    setTimeout(finish, 5000);
    script.src = src;
    document.head.appendChild(script);
  });
}

/** What a loaded exam payload holds: counts only, never the answers' content. */
export function payloadShape(key) {
  const entry = (window.APCY_DATA ?? {})[key];
  if (!entry) return { present: false };
  const payload = entry.payload ?? {};
  const questions = payload.section1 && Array.isArray(payload.section1.questions) ? payload.section1.questions : null;
  return {
    present: true,
    kind: entry.kind,
    examId: entry.exam_id,
    questionCount: questions ? questions.length : null,
    hasAnswers: payload && typeof payload === 'object' && Array.isArray(payload.section1) === false && 'answers' in payload,
  };
}

/** The page's own installed state used to prove it was not replaced. */
export function installMarker(token) {
  const slot = Symbol.for('apcy.smoke');
  const old = window[slot];
  if (old && old.timer) clearInterval(old.timer);
  const state = { token, ticks: 0, href: location.href, title: document.title, born: Date.now() };
  state.timer = setInterval(() => {
    state.ticks += 1;
  }, 50);
  const field = document.createElement('input');
  field.type = 'text';
  field.id = 'apcy-smoke-state';
  field.value = token;
  field.style.position = 'fixed';
  field.style.left = '-1000px';
  field.style.top = '0px';
  document.body.appendChild(field);
  window[slot] = state;
  return { token, href: state.href };
}

export function readMarker() {
  const state = window[Symbol.for('apcy.smoke')];
  const field = document.getElementById('apcy-smoke-state');
  const app = document.getElementById('app');
  return {
    alive: !!state,
    token: state ? state.token : null,
    ticks: state ? state.ticks : -1,
    href: location.href,
    title: document.title,
    fieldValue: field ? field.value : null,
    appChildren: app ? app.children.length : -1,
    bodyLength: document.body ? document.body.innerText.length : -1,
    readyState: document.readyState,
  };
}

/** Record every `securitypolicyviolation`; read and clear with `takeViolations`. */
export function installViolationLog() {
  const slot = Symbol.for('apcy.smoke.violations');
  if (window[slot]) return { installed: false, already: true };
  const log = [];
  document.addEventListener('securitypolicyviolation', (event) => {
    log.push({
      directive: event.effectiveDirective,
      violated: event.violatedDirective,
      blocked: event.blockedURI,
      disposition: event.disposition,
      source: event.sourceFile || '',
    });
  });
  window[slot] = log;
  return { installed: true, already: false };
}

export function takeViolations() {
  const log = window[Symbol.for('apcy.smoke.violations')];
  if (!log) return null;
  return log.splice(0, log.length);
}

/**
 * Try everything the policy must refuse and report what happened. `sentinel` is a
 * loopback URL that counts hits: a refused request never reaches it. Async.
 */
export async function cspAttempts(sentinel) {
  const result = {};
  const settle = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  const flag = Symbol.for('apcy.smoke.csp');

  // eval and its relatives
  try {
    window[flag] = undefined;
    result.eval = { threw: false, value: String(eval('1+1')) };
  } catch (error) {
    result.eval = { threw: true, name: error && error.name };
  }
  try {
    result.newFunction = { threw: false, value: String(new Function('return 3')()) };
  } catch (error) {
    result.newFunction = { threw: true, name: error && error.name };
  }
  window[flag] = 0;
  setTimeout('window[Symbol.for("apcy.smoke.csp")] = 1', 0);
  await settle(150);
  result.timerString = { ran: window[flag] === 1 };

  // inline script
  window[flag] = 0;
  const inline = document.createElement('script');
  inline.textContent = 'window[Symbol.for("apcy.smoke.csp")] = 2';
  document.head.appendChild(inline);
  await settle(150);
  result.inlineScript = { ran: window[flag] === 2 };
  inline.remove();

  // javascript: URL as an element handler attribute
  window[flag] = 0;
  const button = document.createElement('button');
  button.setAttribute('onclick', 'window[Symbol.for("apcy.smoke.csp")] = 3');
  document.body.appendChild(button);
  button.click();
  await settle(100);
  result.inlineHandler = { ran: window[flag] === 3 };
  button.remove();

  // inline style attribute and style element (refused), CSSOM (allowed)
  const box = document.createElement('div');
  box.textContent = 'x';
  document.body.appendChild(box);
  box.setAttribute('style', 'display:block;width:123px');
  await settle(50);
  const attrWidth = getComputedStyle(box).width;
  box.removeAttribute('style');
  const styleElement = document.createElement('style');
  styleElement.textContent = '#apcy-smoke-style-probe { width: 321px; display: block }';
  box.id = 'apcy-smoke-style-probe';
  document.head.appendChild(styleElement);
  await settle(50);
  const elementWidth = getComputedStyle(box).width;
  styleElement.remove();
  box.style.display = 'block';
  box.style.width = '77px';
  const cssomWidth = getComputedStyle(box).width;
  result.style = {
    attributeApplied: attrWidth === '123px',
    elementApplied: elementWidth === '321px',
    cssomApplied: cssomWidth === '77px',
    attrWidth,
    elementWidth,
    cssomWidth,
  };
  box.remove();

  // network from script and from markup: every one must fail before it reaches the sentinel
  const outcome = async (attempt) => {
    try {
      await attempt();
      return 'resolved';
    } catch (error) {
      return `rejected:${error && error.name}`;
    }
  };
  result.fetchSelf = await outcome(() => fetch(`${location.origin}/index.html`));
  result.fetchExternal = await outcome(() => fetch(`${sentinel}fetch`));
  result.xhr = await new Promise((resolve) => {
    try {
      const request = new XMLHttpRequest();
      request.open('GET', `${sentinel}xhr`);
      request.onload = () => resolve('loaded');
      request.onerror = () => resolve('error');
      request.send();
      setTimeout(() => resolve('timeout'), 3000);
    } catch (error) {
      resolve(`threw:${error && error.name}`);
    }
  });
  result.webSocket = await new Promise((resolve) => {
    try {
      const socket = new WebSocket(sentinel.replace('http:', 'ws:') + 'socket');
      socket.onopen = () => resolve('open');
      socket.onerror = () => resolve('error');
      socket.onclose = () => resolve('closed');
      setTimeout(() => resolve('timeout'), 3000);
    } catch (error) {
      resolve(`threw:${error && error.name}`);
    }
  });
  result.beacon = (() => {
    try {
      return String(navigator.sendBeacon(`${sentinel}beacon`, 'x'));
    } catch (error) {
      return `threw:${error && error.name}`;
    }
  })();
  const load = (tag, setup) =>
    new Promise((resolve) => {
      const node = document.createElement(tag);
      node.addEventListener('load', () => resolve('load'));
      node.addEventListener('error', () => resolve('error'));
      setup(node);
      document.head.appendChild(node);
      setTimeout(() => resolve('timeout'), 2500);
    });
  result.externalScript = await load('script', (node) => {
    node.src = `${sentinel}script.js`;
  });
  result.externalStyle = await load('link', (node) => {
    node.rel = 'stylesheet';
    node.href = `${sentinel}style.css`;
  });
  result.externalImage = await new Promise((resolve) => {
    const image = new Image();
    image.onload = () => resolve('load');
    image.onerror = () => resolve('error');
    image.src = `${sentinel}image.png`;
    setTimeout(() => resolve('timeout'), 2500);
  });
  result.dataImage = await new Promise((resolve) => {
    const image = new Image();
    image.onload = () => resolve('load');
    image.onerror = () => resolve('error');
    image.src = 'data:image/gif;base64,R0lGODlhAQABAAAAACw=';
    setTimeout(() => resolve('timeout'), 2500);
  });
  result.frame = await new Promise((resolve) => {
    const frame = document.createElement('iframe');
    frame.addEventListener('load', () => resolve('load'));
    frame.addEventListener('error', () => resolve('error'));
    frame.src = `${sentinel}frame`;
    document.body.appendChild(frame);
    setTimeout(() => {
      frame.remove();
      resolve('timeout');
    }, 2500);
  });

  // data-URI font (refused) and the FontFace API
  result.dataFont = await (async () => {
    try {
      const face = new FontFace('apcy-smoke-data', 'url(data:font/woff2;base64,d09GMgABAAAAAAAA)');
      await face.load();
      return { status: face.status, loaded: true };
    } catch (error) {
      return { status: 'rejected', loaded: false, name: error && error.name };
    }
  })();
  result.externalFont = await (async () => {
    try {
      const face = new FontFace('apcy-smoke-ext', `url(${sentinel}font.woff2)`);
      await face.load();
      return { loaded: true };
    } catch (error) {
      return { loaded: false, name: error && error.name };
    }
  })();

  // <base> must not rebase the document
  const baseBefore = document.baseURI;
  const base = document.createElement('base');
  base.href = sentinel;
  document.head.prepend(base);
  await settle(50);
  result.base = { before: baseBefore, after: document.baseURI, changed: document.baseURI !== baseBefore };
  base.remove();

  await settle(200);
  return result;
}

/** Submit a form whose action is the sentinel: `form-action 'none'` refuses it. Async. */
export async function formSubmit(sentinel) {
  const form = document.createElement('form');
  form.method = 'get';
  form.action = `${sentinel}form`;
  const input = document.createElement('input');
  input.name = 'q';
  input.value = 'x';
  form.appendChild(input);
  document.body.appendChild(form);
  const before = location.href;
  try {
    form.submit();
  } catch (error) {
    return { threw: error && error.name, href: location.href, before };
  }
  await new Promise((resolve) => setTimeout(resolve, 800));
  form.remove();
  return { threw: null, href: location.href, before };
}

/** Everything the document fetched, as the engine's resource timing saw it. */
export function resourceEntries() {
  return performance.getEntriesByType('resource').map((entry) => entry.name);
}

/** Declared and loaded font faces. Async: waits for `document.fonts.ready`. */
export async function fontsReport() {
  const declared = [];
  const sources = [];
  for (const sheet of [...document.styleSheets]) {
    let rules;
    try {
      rules = [...sheet.cssRules];
    } catch (error) {
      sources.push({ sheet: sheet.href, unreadable: String(error && error.name) });
      continue;
    }
    const visit = (list) => {
      for (const rule of list) {
        if (rule.type === CSSRule.FONT_FACE_RULE) {
          declared.push({
            family: rule.style.getPropertyValue('font-family').replace(/^["']|["']$/g, ''),
            src: rule.style.getPropertyValue('src'),
            weight: rule.style.getPropertyValue('font-weight') || '400',
            style: rule.style.getPropertyValue('font-style') || 'normal',
          });
        } else if (rule.cssRules) {
          visit([...rule.cssRules]);
        }
      }
    };
    visit(rules);
  }
  // A text sample only requests matching weights and Unicode ranges.
  // Exercise each face, including italic, bold and symbol-only subsets.
  await Promise.allSettled([...document.fonts].map(face => face.load()));
  await document.fonts.ready;
  return {
    status: document.fonts.status,
    declared,
    faces: [...document.fonts].map((face) => ({ family: face.family.replace(/^["']|["']$/g, ''), status: face.status, weight: face.weight, style: face.style })),
    sources,
    bodyFamily: getComputedStyle(document.body).fontFamily,
  };
}

/** Record every key the page receives. */
export function installKeyRecorder() {
  const slot = Symbol.for('apcy.smoke.keys');
  if (!window[slot]) {
    const log = [];
    window.addEventListener(
      'keydown',
      (event) => {
        log.push({
          type: 'keydown',
          key: event.key,
          code: event.code,
          ctrl: event.ctrlKey,
          alt: event.altKey,
          shift: event.shiftKey,
          meta: event.metaKey,
          trusted: event.isTrusted,
          prevented: false,
        });
      },
      true,
    );
    window[slot] = log;
  }
  window[slot].length = 0;
  return true;
}

export function takeKeys() {
  const log = window[Symbol.for('apcy.smoke.keys')] ?? [];
  return log.splice(0, log.length);
}

/** Read the app's own UI once a control is ready. Only WebDriver clicks or types. */
export function appView(selector) {
  const target = document.querySelector(selector);
  if (!target || target.matches(':disabled, [aria-disabled="true"]')) return null;
  const text = (css, root = document) => root.querySelector(css)?.textContent.trim() ?? null;
  const question = document.querySelector('.QuestionPane[data-question="1"]');
  return {
    rows: [...document.querySelectorAll('.Home [data-attempt]')].map((row) => ({
      id: row.dataset.attempt,
      displayedId: text('.Attempt__id', row),
      form: text('.Attempt__form', row),
      student: text('.Attempt__name', row),
    })),
    notice: text('#home-outcome'),
    calculatorResult: document.querySelector('.CalcPanel .WkResult')?.getAttribute('data-value') ?? null,
    dialog: [
      text('[role="dialog"] .Dialog__title'), text('[role="dialog"] .Dialog__body p'),
      text('[role="dialog"] .Dialog__actions .Pill--primary'),
    ],
    work: question && {
      student: text('.ExamFrame__name'),
      selected: [...question.querySelectorAll('[role="radio"][aria-checked="true"]')].map((option) => option.dataset.option),
      marked: question.querySelector('.QuestionBar__mark button')?.getAttribute('aria-pressed'),
    },
  };
}

/** Calculator-owned graph evidence: its accessible label, rendered row markers, live announcement and curve pixels. */
export function calculatorGraph() {
  const canvas = document.querySelector('.CalcPanel canvas.GraphSurface__canvas');
  if (!canvas) return null;
  const context = canvas.getContext('2d');
  const pixels = context?.getImageData(0, 0, canvas.width, canvas.height).data;
  const near = (target) => {
    let count = 0;
    if (pixels) for (let i = 0; i < pixels.length; i += 4) {
      const dr = pixels[i] - target[0], dg = pixels[i + 1] - target[1], db = pixels[i + 2] - target[2];
      if (dr * dr + dg * dg + db * db < 80 * 80) count += 1;
    }
    return count;
  };
  if (pixels) for (let i = 0; i < pixels.length; i += 4) {
    const [r, g, b] = [pixels[i], pixels[i + 1], pixels[i + 2]];
    if (Math.max(r, g, b) - Math.min(r, g, b) > 45) colours.add(`${r},${g},${b}`);
  }
  return {
    label: canvas.getAttribute('aria-label'),
    live: document.querySelector('.CalcPanel .GraphSurface__live')?.textContent.trim() ?? '',
    curvePixels: { blue: near([0, 93, 190]), pink: near([243, 75, 137]) },
  };
}

/** Whether the keyboard target stayed in the calculator after a workspace action. */
export function calculatorFocus() {
  const active = document.activeElement;
  return { inPanel: !!active?.closest('.CalcPanel'), label: active?.getAttribute('aria-label') ?? null };
}

/** Storage round-trip helpers. */
export function storageSet(entries) {
  for (const [key, value] of Object.entries(entries)) localStorage.setItem(key, value);
  return Object.keys(entries).length;
}

export function storageGet(keys) {
  const out = {};
  for (const key of keys) out[key] = localStorage.getItem(key);
  return out;
}

export function storageKeys(prefix) {
  const keys = [];
  for (let index = 0; index < localStorage.length; index += 1) {
    const key = localStorage.key(index);
    if (key && key.startsWith(prefix)) keys.push(key);
  }
  return keys.sort();
}

export function storageClear(prefix) {
  const keys = [];
  for (let index = 0; index < localStorage.length; index += 1) {
    const key = localStorage.key(index);
    if (key && key.startsWith(prefix)) keys.push(key);
  }
  for (const key of keys) localStorage.removeItem(key);
  return keys.length;
}

/** A writer that appends one record every `intervalMs`, for the kill test. */
export function startKillWriter(intervalMs) {
  const slot = Symbol.for('apcy.smoke.writer');
  if (window[slot]) clearInterval(window[slot].timer);
  const state = { seq: 0, errors: 0, last: null };
  state.timer = setInterval(() => {
    try {
      state.seq += 1;
      const stamp = Date.now();
      localStorage.setItem(`apcy:smoke:kill:${String(state.seq).padStart(6, '0')}`, String(stamp));
      localStorage.setItem('apcy:smoke:kill-head', JSON.stringify({ seq: state.seq, t: stamp }));
      state.last = stamp;
    } catch (error) {
      state.errors += 1;
    }
  }, intervalMs);
  window[slot] = state;
  return true;
}

export function readKillWriter() {
  const state = window[Symbol.for('apcy.smoke.writer')];
  return state ? { seq: state.seq, errors: state.errors, last: state.last } : null;
}

export function stopKillWriter() {
  const state = window[Symbol.for('apcy.smoke.writer')];
  if (state) clearInterval(state.timer);
  return true;
}

/**
 * Add a visible link the harness can click. `href` is used as given.
 * Returns the id. The element is placed with CSSOM only (inline style
 * attributes are refused by the policy).
 */
export function addLink({ id, href, text, download, target, left, top }) {
  document.getElementById(id)?.remove();
  const link = document.createElement('a');
  link.id = id;
  link.href = href;
  link.textContent = text;
  if (download !== undefined) link.setAttribute('download', download);
  if (target) link.target = target;
  link.style.position = 'fixed';
  link.style.left = `${left}px`;
  link.style.top = `${top}px`;
  link.style.zIndex = '2147483647';
  link.style.padding = '8px';
  link.style.background = '#fff';
  link.style.color = '#000';
  link.style.border = '1px solid #000';
  const clicks = [];
  link[Symbol.for('apcy.smoke.clicks')] = clicks;
  link.addEventListener('click', (event) => {
    clicks.push({ event, href: link.href, target: link.target });
  });
  document.body.appendChild(link);
  return { id, href: link.href, rect: JSON.parse(JSON.stringify(link.getBoundingClientRect())) };
}

/** Read cancellation after dispatch, from this particular anchor only. */
export function linkClicks(id) {
  const clicks = document.getElementById(id)?.[Symbol.for('apcy.smoke.clicks')];
  return clicks?.map(({ event, href, target }) => ({ href, target, trusted: event.isTrusted, prevented: event.defaultPrevented })) ?? null;
}

export function removeElement(id) {
  document.getElementById(id)?.remove();
  return true;
}

/** Make a Blob object URL of this page's origin. */
export function makeBlobUrl({ text, type }) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const slot = Symbol.for('apcy.smoke.blobs');
  (window[slot] ??= []).push(url);
  return url;
}

/** Accept dragover so WebKit dispatches drop. Leave drop's navigation action alone. */
export function installDropRecorder() {
  const slot = Symbol.for('apcy.smoke.drag');
  const controller = new AbortController();
  const options = { capture: true, signal: controller.signal };
  const log = { controller, startedHere: false, over: false, drops: [] };
  window[slot] = log;
  window.addEventListener('dragstart', () => { log.startedHere = true; }, options);
  window.addEventListener('dragover', (event) => {
    if (event.isTrusted) log.over = true;
    event.preventDefault();
  }, options);
  window.addEventListener('drop', (event) => {
    // DataTransfer is readable only during dispatch. Retain the event to
    // inspect defaultPrevented after all page listeners have run.
    const uri = event.dataTransfer.getData('text/uri-list');
    log.drops.push({ event, uri, ticks: window[Symbol.for('apcy.smoke')]?.ticks });
  }, options);
}

export function takeDrop() {
  const slot = Symbol.for('apcy.smoke.drag');
  const log = window[slot];
  if (!log) return null;
  log.controller.abort();
  delete window[slot];
  return {
    startedHere: log.startedHere,
    over: log.over,
    drops: log.drops.map(({ event, uri, ticks }) => ({ trusted: event.isTrusted, prevented: event.defaultPrevented, uri, ticks })),
    ticks: window[Symbol.for('apcy.smoke')]?.ticks,
  };
}

/** Navigate by script. Returns at once; the harness then inspects the page. */
export function scriptNavigate({ how, url }) {
  try {
    if (how === 'href') location.href = url;
    else if (how === 'assign') location.assign(url);
    else if (how === 'replace') location.replace(url);
    else if (how === 'open' || how === 'open-self') {
      const opened = window.open(url, how === 'open' ? '_blank' : '_self');
      return { threw: null, opened: opened === null ? null : typeof opened };
    } else if (how === 'meta') {
      const meta = document.createElement('meta');
      meta.httpEquiv = 'refresh';
      meta.content = `0;url=${url}`;
      document.head.appendChild(meta);
    } else throw new Error(`unknown navigation action: ${how}`);
    return { threw: null };
  } catch (error) {
    return { threw: String(error) };
  }
}

/** Add a file input the harness fills with a path, and read the chosen file. */
export function addFileInput(id) {
  document.getElementById(id)?.remove();
  const input = document.createElement('input');
  input.type = 'file';
  input.id = id;
  input.style.position = 'fixed';
  input.style.left = '10px';
  input.style.top = '10px';
  input.style.zIndex = '2147483647';
  document.body.appendChild(input);
  return true;
}

export async function readInputFile(id) {
  const input = document.getElementById(id);
  const file = input && input.files && input.files[0];
  if (!file) return { chosen: false };
  return { chosen: true, name: file.name, size: file.size, text: await file.text() };
}

/** `Download` is not a script-visible result; this only reports that the click was made. */
export function clickById(id) {
  const node = document.getElementById(id);
  if (!node) return false;
  node.click();
  return true;
}
