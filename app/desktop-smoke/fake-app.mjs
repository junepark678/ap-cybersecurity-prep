// A scripted stand-in for the shell and the page, used only by checks.test.mjs.
//
// With no mutation it behaves like the real shell observed on WebKitGTK (the same values
// the Linux run reports). Each mutation breaks one property, so the test can require that
// the assertion guarding that property fails. The stand-in is deliberately small: it does
// not model WebDriver, only what the checks ask of `ctx`.

import { pngFromScanlines } from './png-writer.mjs';

const ORIGIN = 'tauri://localhost';
const ENTRY = `${ORIGIN}/`;
const SENTINEL = 'http://127.0.0.1:41000/';
const UUID = /^blob:tauri:\/\/localhost\/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

/** An RGBA picture: blank, or text-like marks on white. */
export function fakePng({ blank, width = 64, height = 48 }) {
  const rows = [];
  for (let y = 0; y < height; y += 1) {
    const row = Buffer.alloc(width * 4, 255);
    if (!blank && y % 8 < 3) for (let x = 4; x < 40; x += 1) row.writeUInt32BE(((x * 37 + y * 11) & 0xffffff) << 8 | 0xff, x * 4);
    rows.push(Buffer.from([0]), row);
  }
  return pngFromScanlines(width, height, 4, Buffer.concat(rows));
}

const deepMerge = (base, patch) => {
  if (patch === undefined) return base;
  if (base && patch && typeof base === 'object' && typeof patch === 'object' && !Array.isArray(base)) {
    const out = { ...base };
    for (const [key, value] of Object.entries(patch)) out[key] = deepMerge(base[key], value);
    return out;
  }
  return patch;
};

const KEY_CODES = { F5: 'F5', F6: 'F6', Tab: 'Tab', r: 'KeyR', t: 'KeyT', d: 'KeyD', 1: 'Digit1', '=': 'Equal', '-': 'Minus', 0: 'Digit0' };
const MODIFIERS = { Control: 'ctrl', Alt: 'alt', Shift: 'shift', Meta: 'meta' };

/** Script the real controls in order. Resume reads only what the chosen file restored. */
function fakeSitting(s, exam, saveDownload, mutate) {
  const id = 'a'.repeat(32);
  const key = 'apcy:v1:attempt:' + id;
  const ui = { rows: [] };
  const show = (stage, patch = {}) => {
    Object.assign(ui, patch);
    mutate?.(stage, ui, s);
  };
  show('initial');
  const attempt = { id, examId: exam.id, examHash: exam.hash, questions: { 1: { selected: null, marked: false } } };
  const record = { revision: 4, recordId: '1'.repeat(32), snapshot: { version: 1, attempt } };
  const rows = (value) => [{ id: value.id, displayedId: value.id, form: exam.title, student: value.studentName }];
  const which = () => `${exam.title}, ${attempt.studentName}, attempt ID ${id}.`;
  const work = (value) => ({
    student: value.studentName, selected: [value.questions[1].selected], marked: String(value.questions[1].marked),
  });
  const action = (label) => `.Home [data-attempt="${id}"] button[aria-label^="${label},"]`;
  const confirm = '[role="dialog"] .Dialog__actions .Pill--primary';
  const steps = [
    ['.Home [data-exam="fx-mini"] button', () => {
      if (s.registered.includes('fx-mini/questions')) throw new Error('duplicate question registration');
    }],
    ['.Setup input[name="studentName"]', (text) => { attempt.studentName = text; }],
    ['.Setup__actions .Pill--primary'],
    ['.SectionIntro__actions button'],
    ['.QuestionPane[data-question="1"] [role="radio"][data-option="B"]', () => { attempt.questions[1].selected = 'B'; }],
    ['.QuestionPane[data-question="1"] .QuestionBar__mark button', () => {
      attempt.questions[1].marked = true;
      show('entered', { work: work(attempt) });
    }],
    ['.ExamFrame__tool--more button'],
    ['.MoreMenu li:last-child [role="menuitem"]'],
    ['.MoreConfirm--exit .Checkbox'],
    [confirm, () => {
      s.storage.set(key, JSON.stringify(record));
      show('exited', { rows: rows(attempt), work: null });
    }],
    [action('Export'), () => show('export', { dialog: ['Export this attempt?', which(), 'Export'] })],
    [confirm, () => {
      const file = { format: 'apcy-attempt', version: 1, revision: record.revision, examId: exam.id, examHash: exam.hash, snapshot: record.snapshot };
      saveDownload(JSON.stringify(file), 'practice-attempt.json');
      show('downloaded', { dialog: null });
    }],
    [action('Delete'), () => show('delete', { dialog: ['Delete this attempt?', which(), 'Delete attempt'] })],
    ['[role="dialog"] .Checkbox'],
    [confirm, () => {
      s.storage.delete(key);
      show('deleted', { dialog: null, rows: [], notice: 'The attempt was deleted.' });
    }],
    ['.Home input.Home__file[type="file"]', (path) => {
      const { revision, snapshot } = JSON.parse(s.downloads.get(path.split('/').pop()));
      s.storage.set(key, JSON.stringify({ revision, snapshot, recordId: '2'.repeat(32) }));
      show('imported', { rows: rows(snapshot.attempt), notice: 'The attempt file was imported.' });
    }],
    [action('Resume'), () => show('resumed', { work: work(JSON.parse(s.storage.get(key)).snapshot.attempt) })],
  ];
  return {
    ui,
    act(selector, text) {
      const [expected, perform] = steps.shift();
      if (selector !== expected) throw new Error(`expected ${expected}, got ${selector}`);
      perform?.(text);
    },
    relaunch() {
      if (ui.notice === 'The attempt was deleted.') show('reopened', { notice: '' });
    },
  };
}

export function makeFake(mutation = {}) {
  const m = mutation;
  const s = {
    launch: 1,
    token: 'm1',
    ticks: 10,
    alive: true,
    href: ENTRY,
    windows: 1,
    zoom: 1,
    size: [1280, 768],
    storage: new Map(),
    persisted: new Map(),
    violations: [],
    keys: [],
    droppedUrls: [],
    dropLog: null,
    blobs: new Map(),
    link: null,
    downloads: new Map(),
    inbox: new Map(),
    stamp: 0,
    hits: 0,
    stray: [],
    writer: null,
    registered: ['catalog'],
    chosen: null,
  };

  const exams = m.exams ?? [
    { id: 'fx-mini', title: 'Fixture exam, mini', hash: 'b'.repeat(64), order: 0, count: 8, questions: 'exams/fx-mini.questions.js', answers: 'exams/fx-mini.answers.js' },
    { id: 'fx-full', title: 'Fixture exam, full', order: 1, count: 60, questions: 'exams/fx-full.questions.js', answers: 'exams/fx-full.answers.js' },
  ];
  const inner = () => [Math.round(s.size[0] / s.zoom), Math.round(s.size[1] / s.zoom)];
  const violate = (directive, blocked) => {
    for (let copy = 0; copy < (m.singleDelivery ? 1 : 2); copy += 1) s.violations.push({ directive, violated: directive, blocked, disposition: 'enforce', source: '' });
  };
  const replace = (url) => {
    s.alive = false;
    s.href = url;
  };

  /** What a document navigation to `url` does. */
  function navigate(url) {
    const own = UUID.test(url.split('#')[0]);
    const marked = own && url.endsWith('#attempt-export');
    if (url.startsWith(SENTINEL.slice(0, -1)) && m.guard === 'open') s.hits += 1;
    if (url === ENTRY) return;
    if (m.guard === 'open') return replace(url);
    if (m.blobAny && url.startsWith('blob:')) return replace(url);
    if (marked && m.blobDocument) return replace(url);
    if (url.startsWith('blob:') && !own && m.blobForeign) return replace(url);
  }

  function exportClick() {
    const link = s.link;
    if (!link || link.download === undefined) return;
    const own = UUID.test(link.href.split('#')[0]);
    const marked = own && link.href.endsWith('#attempt-export');
    const accept = marked || (m.exportAcceptAll && link.href.startsWith('blob:'));
    if (accept) saveDownload(s.blobs.get(link.href.split('#')[0]) ?? '', link.download);
  }

  function saveDownload(text, downloadName) {
    if (m.exportNoHook) return;
    s.stamp += m.exportOverwrite ? 0 : 1;
    const base = m.exportNameFromContent ? downloadName.split('/').pop() : `practice-attempt-20261217-1015${String(10 + s.stamp)}.json`;
    if (m.exportCorrupt) text += ' ';
    s.downloads.set(base, text);
    if (m.exportEscapes) s.stray.push('/profile/escape/evil name.sh');
  }

  const sitting = fakeSitting(s, exams[0], saveDownload, m.sitting);
  const base = {
    title: 'Practice Exam',
    tauriGlobal: 'undefined',
    tauriKeys: [],
    secure: true,
    userAgent: 'FakeWebKit',
    devicePixelRatio: 1,
    readyState: 'complete',
    colorScheme: 'light only',
  };

  const plan = 'cyber/1/fx-branch';
  const planQuestion = '.QuestionPane[data-item="fx-branch-r1-q01"]';
  const planChoice = `${planQuestion} [data-option="C"]`;
  let planSelected = null;
  const planSteps = [
    `[data-exam="${plan}"] .ExamCard__head button`,
    '.Setup--plan .Pill--primary',
    '.SectionIntro__actions .Pill--primary',
    planChoice,
  ];
  const page = {
    async appView(selector) {
      if (selector === m.missingControl || (selector === '#home-outcome .Notice--action' && !sitting.ui.notice)) return null;
      if (selector === planQuestion && planSteps.length <= 1) return { work: { selected: planSelected ? [planSelected] : [] } };
      return sitting.ui;
    },
    async identity() {
      return { ...base, origin: ORIGIN, href: s.href, inner: inner(), outer: inner(), lang: 'en', ...m.identity };
    },
    async catalogue() {
      return {
        schemaVersion: 1,
        exams: exams.map((exam) => ({ ...exam })),
        rendered: exams.map((exam) => ({ id: exam.id, title: exam.title, titleShown: !m.catalogueUnrendered, countShown: !m.catalogueUnrendered })),
        bodyTextLength: 110,
        registeredKeys: [...s.registered],
      };
    },
    async loadScript(src) {
      const exam = exams.find((candidate) => candidate.questions === src);
      if (!exam) return { outcome: m.missingScriptRegisters ? 'load' : 'load', added: m.missingScriptRegisters ? ['ghost/questions'] : [], src };
      if (!s.registered.includes(`${exam.id}/questions`)) s.registered.push(`${exam.id}/questions`);
      if (m.answersEager && !s.registered.includes(`${exam.id}/answers`)) s.registered.push(`${exam.id}/answers`);
      return { outcome: m.dataScriptFails ? 'error' : 'load', added: [`${exam.id}/questions`], src };
    },
    async payloadShape(key) {
      const exam = exams.find((candidate) => `${candidate.id}/questions` === key);
      return { present: Boolean(exam), questionCount: exam ? (m.payloadCounts ? m.payloadCounts[exam.id] : exam.count) : null };
    },
    async installMarker(token) {
      s.token = token;
      s.ticks = 10;
      s.alive = true;
      s.href = ENTRY;
      return { token, href: ENTRY };
    },
    async readMarker() {
      if (!s.alive) return { alive: false, token: null, ticks: -1, href: s.href, title: '', fieldValue: null, appChildren: -1, bodyLength: 5, readyState: 'complete' };
      const dropped = s.dropLog?.drops.length > 0;
      if (!m.timerStops && !(dropped && m.stopAtDrop)) s.ticks += 10;
      const fieldValue = dropped && m.clearOnDrop ? '' : s.token;
      return { alive: true, token: s.token, ticks: s.ticks, href: s.href, title: 'Practice Exam', fieldValue, appChildren: 1, bodyLength: 110, readyState: 'complete' };
    },
    async installViolationLog() {
      return { installed: true };
    },
    async takeViolations() {
      return s.violations.splice(0, s.violations.length);
    },
    async cspAttempts(sentinel) {
      const golden = {
        eval: { threw: true, name: 'EvalError' },
        newFunction: { threw: true, name: 'EvalError' },
        timerString: { ran: false },
        inlineScript: { ran: false },
        inlineHandler: { ran: false },
        style: { attributeApplied: false, elementApplied: false, cssomApplied: true, attrWidth: '1280px', elementWidth: '1280px', cssomWidth: '77px' },
        fetchSelf: 'rejected:TypeError',
        fetchExternal: 'rejected:TypeError',
        xhr: 'error',
        webSocket: 'threw:SecurityError',
        beacon: 'true',
        externalScript: 'error',
        externalStyle: 'error',
        externalImage: 'error',
        dataImage: 'error',
        frame: 'load',
        dataFont: { status: 'rejected', loaded: false },
        externalFont: { loaded: false },
        base: { before: ENTRY, after: ENTRY, changed: false },
      };
      const skip = new Set(m.skipViolations ?? []);
      for (const [directive, blocked] of [
        ['script-src', 'eval'],
        ['script-src-elem', 'inline'],
        ['script-src-attr', 'inline'],
        ['style-src-attr', 'inline'],
        ['style-src-elem', 'inline'],
        ['connect-src', `${sentinel}fetch`],
        ['connect-src', `${sentinel}xhr`],
        ['img-src', `${sentinel}image.png`],
        ['frame-src', sentinel.slice(0, -1)],
        ['font-src', 'data'],
        ['font-src', `${sentinel}font.woff2`],
        ['base-uri', sentinel],
      ]) {
        if (!skip.has(directive)) violate(directive, blocked);
      }
      if (m.csp?.reachSentinel) s.hits += 1;
      return deepMerge(golden, m.csp);
    },
    async formSubmit() {
      if (!m.formAllowed) violate('form-action', `${SENTINEL}form`);
      else s.hits += 1;
      return { threw: null, href: m.formAllowed ? `${SENTINEL}form` : s.href, before: s.href };
    },
    async resourceEntries() {
      return m.resources ?? [];
    },
    async fontsReport() {
      if (m.fonts) return m.fonts;
      return { status: 'loaded', declared: [{ family: 'Body', src: 'url(fonts/body.woff2)', weight: '400', style: 'normal' }],
        faces: [{ family: 'Body', status: 'loaded', weight: '400', style: 'normal' }], sources: [], bodyFamily: 'Body' };
    },
    async installKeyRecorder() {
      s.keys = [];
      return true;
    },
    async takeKeys() {
      return s.keys.splice(0, s.keys.length);
    },
    async storageSet(entries) {
      for (const [key, value] of Object.entries(entries)) s.storage.set(key, value);
      return Object.keys(entries).length;
    },
    async storageGet(keys) {
      return Object.fromEntries(keys.map((key) => [key, s.storage.has(key) ? s.storage.get(key) : null]));
    },
    async storageKeys(prefix) {
      return [...s.storage.keys()].filter((key) => key.startsWith(prefix)).sort();
    },
    async storageClear(prefix) {
      for (const key of [...s.storage.keys()]) if (key.startsWith(prefix)) s.storage.delete(key);
      return 0;
    },
    async startKillWriter() {
      s.writer = { seq: 0, errors: 0 };
      return true;
    },
    async readKillWriter() {
      if (!s.writer) return null;
      for (let step = 0; step < 5; step += 1) {
        s.writer.seq += 1;
        s.storage.set(`apcy:smoke:kill:${String(s.writer.seq).padStart(6, '0')}`, '1');
        s.storage.set('apcy:smoke:kill-head', JSON.stringify({ seq: s.writer.seq, t: 1 }));
      }
      return { seq: s.writer.seq, errors: m.writerErrors ?? 0, last: 1 };
    },
    async stopKillWriter() {
      return true;
    },
    async addLink(spec) {
      s.link = spec;
      s.clicks = [];
      return { id: spec.id, href: spec.href };
    },
    async linkClicks(id) {
      return s.link?.id === id ? s.clicks : null;
    },
    async removeElement(id) {
      if (s.link?.id === id) s.link = null;
      return true;
    },
    async makeBlobUrl({ text }) {
      const url = `blob:tauri://localhost/${'0b9a4f3e-5c1d-4e2a-9f10-7a6b8c9d0e'}${String(s.blobs.size).padStart(2, '0')}`;
      s.blobs.set(m.blobShapeBroken ? url : url, text);
      return m.blobShapeBroken ? url.replace('blob:tauri://localhost/', 'blob:tauri://localhost/x/') : url;
    },
    async installDropRecorder() {
      s.dropLog = { startedHere: false, over: false, drops: [] };
    },
    async takeDrop() {
      const result = { ...s.dropLog, ticks: s.ticks };
      s.dropLog = null;
      return result;
    },
    async scriptNavigate({ how, url }) {
      if (how === 'open' || how === 'open-self') {
        if (m.popup) {
          s.windows += 1;
          if (url.startsWith(SENTINEL)) s.hits += 1;
          return { threw: null, opened: 'object' };
        }
        return { threw: null, opened: null };
      }
      navigate(url);
      return { threw: null };
    },
    async addFileInput() {
      s.chosen = null;
      return true;
    },
    async readInputFile() {
      if (!s.chosen) return { chosen: false };
      return { chosen: true, name: s.chosen.name, size: s.chosen.text.length, text: m.importMangles ? `${s.chosen.text}!` : s.chosen.text };
    },
    async clickById(id) {
      if (s.link?.id !== id) return false;
      s.clicks.push({ href: s.link.href, target: s.link.target, trusted: false, prevented: false });
      if (s.link?.target === '_blank' && m.popup) s.windows += 1;
      navigate(s.link.href);
      return true;
    },
  };

  let clock = 0;
  const downloadsDir = '/profile/home/Downloads';
  const sockets = m.sockets ?? [];
  const ctx = {
    platform: 'linux',
    options: { title: 'Practice Exam', expectedOrigin: ORIGIN, entryUrl: ENTRY, killLossMs: 1500 },
    sleep: async (ms) => {
      clock += ms;
    },
    now: () => clock,
    memo: {},
    ledger: [],
    notes: [],
    note: (text) => ctx.notes.push(text),
    page,
    sentinel: { url: SENTINEL, count: () => s.hits, hits: [] },
    recover: async () => {
      s.alive = true;
      s.href = ENTRY;
      s.token = `m${(s.launch += 1)}`;
    },
    recoverIfReplaced: async () => {
      if (!s.alive) await ctx.recover();
    },
    drive: {
      focusHome: async () => {},
      async chord(...names) {
        const mods = { ctrl: false, alt: false, shift: false, meta: false };
        let last = null;
        for (const name of names) {
          if (MODIFIERS[name]) mods[MODIFIERS[name]] = true;
          else last = name;
        }
        const key = last;
        if (!m.dropKeys) s.keys.push({ type: 'keydown', key, code: KEY_CODES[key] ?? key, ...mods, trusted: !m.untrustedKeys });
        if (mods.ctrl && !mods.alt && !m.zoomOff) {
          if (key === '=') s.zoom *= 1.2;
          if (key === '-') s.zoom *= 0.8;
          if (key === '0') s.zoom = 1;
          if (key === '=' && !s.ipcLogged) {
            s.ipcLogged = true;
            if (m.zoomViolationOther) violate('script-src', 'eval');
            if (!m.zoomNoViolation) violate('connect-src', 'ipc://localhost/plugin%3Awebview%7Cset_webview_zoom');
          } else if (m.zoomRepeatViolation && key === '=') violate('connect-src', 'ipc://localhost/plugin%3Awebview%7Cset_webview_zoom');
        }
        if (m.reloadKeys && (key === 'F5' || (key === 'r' && mods.ctrl))) {
          s.token = `reloaded-${s.ticks}`;
          s.ticks = 0;
        }
        if (m.keyResizes && key === 'F6') s.size = [s.size[0] - 10, s.size[1]];
      },
      getRect: async () => ({ x: 320, y: 156, width: s.size[0], height: s.size[1] }),
      async setRect({ width, height }) {
        if (width !== undefined) s.size = [m.noMinimum ? width : Math.max(m.minimum ? m.minimum[0] : 960, width), m.noMinimum ? height : Math.max(m.minimum ? m.minimum[1] : 540, height)];
        if (m.noRestore && width === 1280) s.size = [1100, 700];
      },
      handles: async () => Array.from({ length: s.windows }, (_, index) => `w${index}`),
      async clickSelector(selector) {
        if (selector === planSteps[0]) {
          planSteps.shift();
          if (selector === planChoice) {
            planSelected = 'C';
            s.storage.set('apcy:v2:attempt:plan', JSON.stringify({ snapshot: {
              examId: plan, state: { items: { 'fx-branch-r1-q01': { response: m.planLostChoice ? null : planSelected } } },
            } }));
          }
          return;
        }
        if (!selector.startsWith('#')) return sitting.act(selector);
        if (s.link && selector === `#${s.link.id}`) {
          s.clicks.push({ href: s.link.href, target: s.link.target, trusted: true, prevented: false });
        }
        if (selector === '#apcy-smoke-export') return exportClick();
        if (s.link?.target === '_blank' && m.popup) s.windows += 1;
        navigate(s.link.href);
      },
      async sendKeysTo(selector, path) {
        if (!selector.startsWith('#')) return sitting.act(selector, path);
        const name = path.split('/').pop();
        const text = s.downloads.get(name) ?? s.inbox.get(name);
        if (text === undefined) throw new Error(`no such file ${path}`);
        s.chosen = { name, text };
      },
      screenshot: async () => fakePng({ blank: Boolean(m.blankView), width: inner()[0], height: inner()[1] }),
    },
    app: {
      mainProcesses: () => (m.twoInstances ? [{ pid: 1 }, { pid: 2 }] : [{ pid: 1 }]),
      canCheckInstances: () => !m.noProcfs,
      canKill: () => !m.noProcfs,
      canSendOsKeys: () => !m.noOsKeys,
      nativeTitle: async () => (m.noNativeTitle ? null : m.nativeTitle ?? 'Practice Exam'),
      async dropUrl(href) {
        s.droppedUrls.push(href);
        s.dropLog.startedHere = Boolean(m.inPageDrag);
        s.dropLog.over = !m.noDragOver;
        if (m.hoverOnly) return;
        // Time spent dragging cannot count as timer progress after the drop.
        if (!m.timerStops) s.ticks += 10;
        const drop = { trusted: true, prevented: false, uri: href, ticks: s.ticks, ...m.drop };
        s.dropLog.drops.push(drop);
        if (m.doubleDrop) s.dropLog.drops.push(drop);
        if (m.dropError) throw new Error('drag source exited with an error');
        if (m.downloadOnDrop) s.downloads.set(`drop-${s.droppedUrls.length}.json`, '{}');
        if (m.dragNavigates) replace(href);
        else navigate(href);
      },
      async sendOsKey(spec) {
        const parts = spec.toLowerCase().split('+');
        const key = parts.pop();
        const names = parts.map((part) => ({ ctrl: 'Control', alt: 'Alt', shift: 'Shift' })[part]);
        await ctx.drive.chord(...names, key === 'f6' ? 'F6' : key === 'f5' ? 'F5' : key);
      },
      externalSockets: async () => (m.noProcfs ? null : sockets),
      driverListeners: async () => (m.noProcfs ? null : m.listeners ?? [{ local: { ip: '127.0.0.1', port: 4444 } }]),
      secondLaunch: async () => m.secondLaunch ?? { exited: true, code: 0, signal: null, elapsedMs: 45 },
    },
    downloads: {
      dir: downloadsDir,
      smokeId: 'fake-run',
      verifyExport: async (name, text) => s.downloads.get(name) === text,
      list: async () => [...s.downloads.entries()].map(([name, text]) => ({ name, size: text.length })).sort((l, r) => l.name.localeCompare(r.name)),
      read: async (name) => Buffer.from(s.downloads.get(name)),
      pathOf: (name) => `${downloadsDir}/${name}`,
      place: async (name, text) => {
        s.inbox.set(name, text);
        return `/profile/inbox/${name}`;
      },
      remove: async (name) => s.inbox.delete(name),
      strays: async () => s.stray,
    },
    session: {
      async relaunch() {
        s.persisted = m.storageLost ? new Map() : new Map(s.storage);
        s.storage = new Map(s.persisted);
        s.registered = ['catalog'];
        sitting.relaunch();
        s.launch += 1;
        s.token = `m${s.launch}`;
        s.ticks = 10;
        s.zoom = 1;
        s.ipcLogged = false;
        s.violations = [];
        s.memoReset = true;
        ctx.memo = {};
      },
      async crash(mode, before) {
        await before();
        const lost = m.killLoss ?? 1;
        const head = JSON.parse(s.storage.get('apcy:smoke:kill-head'));
        const keep = new Map(s.storage);
        const newHead = Math.max(0, head.seq - lost);
        for (let seq = newHead + 1; seq <= head.seq; seq += 1) keep.delete(`apcy:smoke:kill:${String(seq).padStart(6, '0')}`);
        keep.set('apcy:smoke:kill-head', JSON.stringify({ seq: newHead, t: 1 }));
        if (m.killHole) keep.delete(`apcy:smoke:kill:${String(2).padStart(6, '0')}`);
        if (m.killStoreBroken) keep.delete('apcy:smoke:kill-head');
        s.storage = keep;
        s.writer = null;
        s.launch += 1;
        s.token = `m${s.launch}`;
        s.ticks = 10;
        s.violations = [];
        ctx.memo = {};
        return Date.now();
      },
    },
    profile: {
      async facts() {
        if (m.noProcfs) return null;
        return {
          devFolder: '/profile/home/.local/share/dev.apcyprep.practice.dev',
          devFolderExists: !m.noDataFolder,
          localStorageFile: '/x/tauri_localhost_0.localstorage',
          localStorageFileExists: !m.noDataFolder,
          localStorageBytes: m.noDataFolder ? 0 : 4096,
          releaseFolders: m.releaseFolder ? ['dev.apcyprep.practice'] : [],
          realProfileChanges: m.realProfileTouched ? ['dev.apcyprep.practice.dev'] : [],
        };
      },
    },
  };
  ctx.fake = s;
  return ctx;
}

export { ENTRY, ORIGIN, SENTINEL };
