// The assertions of the desktop smoke (ADR 0002 section 7), in the order they run.
//
// The checks speak to a `ctx` interface and never to WebDriver, a process or a
// file directly, so the same checks run against the real app (harness.mjs) and
// against a scripted stand-in in the unit tests, where every assertion is also
// shown to fail when its property is broken (checks.test.mjs).
//
//   ctx.platform, ctx.options        what is being tested and how
//   ctx.sleep(ms), ctx.now()         a pause and the clock (the tests run both on a virtual clock)
//   ctx.page.<probe>(...)            a probe of probes.mjs, run in the page
//   ctx.drive                        WebDriver-level actions: keys, drag, click, window rect
//   ctx.sentinel                     the loopback server no request may reach
//   ctx.app                          the app's processes, a second launch, OS keys, sockets
//   ctx.downloads                    the temporary Downloads folder
//   ctx.session                      relaunch and crash-relaunch of the app
//   ctx.profile                      where the webview data must (and must not) land
//
// Probes that need a page prepared by the harness (a marker, a violation log)
// rely on `ctx.prepare()` having run after every launch.

import { Gap } from './kit.mjs';
import { contentStats, decodePng } from './png.mjs';

const SETTLE_MS = 700;
const FIXTURES = [
  { id: 'fx-mini', count: 8 },
  { id: 'fx-full', count: 60 },
];

// -- shared helpers ---------------------------------------------------------------------------------

/** What the page looks like after a vector ran, compared with what it was before. */
async function pageProblems(ctx, before, label) {
  const problems = [];
  let after;
  try {
    after = await ctx.page.readMarker();
  } catch (error) {
    return [`${label}: the page can no longer be read (${error.message})`];
  }
  if (!after.alive) problems.push(`${label}: the page was replaced (the marker is gone; now ${after.href})`);
  else {
    if (after.token !== before.token) problems.push(`${label}: the page was reloaded (marker token changed)`);
    if (after.href !== before.href) problems.push(`${label}: the location changed to ${after.href}`);
    if (after.ticks <= before.ticks) problems.push(`${label}: the page timer stopped (${before.ticks} -> ${after.ticks})`);
    if (after.fieldValue !== before.fieldValue) problems.push(`${label}: typed state was lost`);
    if (after.appChildren < 1 && before.appChildren >= 1) problems.push(`${label}: the app container was emptied`);
  }
  const handles = await ctx.drive.handles();
  if (handles.length !== 1) problems.push(`${label}: ${handles.length} windows exist`);
  return problems;
}

/** Run one vector, give the engine time to act on it, and report anything that got through. */
async function attempt(ctx, label, act, { downloadsUnchanged = true } = {}) {
  const before = await ctx.page.readMarker();
  const sentinelBefore = ctx.sentinel.count();
  const filesBefore = downloadsUnchanged ? (await ctx.downloads.list()).map((file) => file.name).join('|') : null;
  let detail = null;
  try {
    detail = await act();
  } catch (error) {
    // A navigation that replaced the document can break the command itself; the checks below decide.
    detail = { actError: error.message };
  }
  await ctx.sleep(SETTLE_MS);
  const problems = await pageProblems(ctx, before, label);
  if (ctx.sentinel.count() !== sentinelBefore) problems.push(`${label}: the sentinel server was reached (${ctx.sentinel.count() - sentinelBefore} requests)`);
  if (filesBefore !== null && (await ctx.downloads.list()).map((file) => file.name).join('|') !== filesBefore) {
    problems.push(`${label}: a file appeared in Downloads`);
  }
  if (problems.length > 0) await ctx.recover();
  return { problems, detail };
}

/** Run the whole policy probe once per launch and keep its result for the several checks that read it. */
async function runCsp(ctx) {
  if (!ctx.memo.csp) {
    await ctx.page.takeViolations();
    const before = ctx.sentinel.count();
    const result = await ctx.page.cspAttempts(ctx.sentinel.url);
    await ctx.sleep(300);
    const violations = (await ctx.page.takeViolations()) ?? [];
    ctx.memo.csp = { ...result, violations, sentinelHits: ctx.sentinel.count() - before };
  }
  return ctx.memo.csp;
}

/** Flush the violation log. Only the zoom check may see the one expected `ipc://` violation. */
export async function checkpoint(ctx, label, { allowIpc = false } = {}) {
  const taken = (await ctx.page.takeViolations()) ?? [];
  const unexpected = taken.filter((v) => !(allowIpc && v.directive === 'connect-src' && String(v.blocked).startsWith('ipc://')));
  for (const violation of unexpected) ctx.ledger.push({ label, ...violation });
  return taken;
}

/** Named chords as WebDriver key sequences. */
const CHORDS = [
  { name: 'F6', keys: ['F6'], code: 'F6', mods: {} },
  { name: 'Shift+F6', keys: ['Shift', 'F6'], code: 'F6', mods: { shift: true } },
  { name: 'Ctrl+Alt+T', keys: ['Control', 'Alt', 't'], code: 'KeyT', mods: { ctrl: true, alt: true } },
  { name: 'Ctrl+Alt+Shift+D', keys: ['Control', 'Alt', 'Shift', 'd'], code: 'KeyD', mods: { ctrl: true, alt: true, shift: true } },
  { name: 'Ctrl+Alt+1', keys: ['Control', 'Alt', '1'], code: 'Digit1', mods: { ctrl: true, alt: true } },
  { name: 'Ctrl+Shift+1', keys: ['Control', 'Shift', '1'], code: 'Digit1', mods: { ctrl: true, shift: true } },
  { name: 'Shift+Tab', keys: ['Shift', 'Tab'], code: 'Tab', mods: { shift: true } },
];
const RELOAD_CHORDS = [
  { name: 'F5', keys: ['F5'], code: 'F5', mods: {} },
  { name: 'Ctrl+R', keys: ['Control', 'r'], code: 'KeyR', mods: { ctrl: true } },
  { name: 'Ctrl+Shift+R', keys: ['Control', 'Shift', 'r'], code: 'KeyR', mods: { ctrl: true, shift: true } },
];

function delivered(events, chord) {
  return events.find(
    (event) =>
      event.code === chord.code &&
      event.ctrl === Boolean(chord.mods.ctrl) &&
      event.alt === Boolean(chord.mods.alt) &&
      event.shift === Boolean(chord.mods.shift) &&
      event.meta === false,
  );
}

const ipcOnly = (violations) => violations.filter((v) => v.directive === 'connect-src' && String(v.blocked).startsWith('ipc://'));

// -- the checks -------------------------------------------------------------------------------------

export const checks = [];
const add = (id, title, run) => checks.push({ id, title, run });

add('identity.title', 'window and document title is "Practice Exam"', async (ctx, a) => {
  const identity = await ctx.page.identity();
  a.equal(identity.title, ctx.options.title, 'document.title');
  const native = await ctx.app.nativeTitle();
  if (native === null) {
    ctx.note('native window title not read: no X11 window tool on this host');
  } else {
    a.equal(native, ctx.options.title, 'native window title');
  }
});

add('identity.origin', 'page origin and URL are the Tauri origin', async (ctx, a) => {
  const identity = await ctx.page.identity();
  a.equal(identity.origin, ctx.options.expectedOrigin, 'self.origin');
  a.equal(identity.href, ctx.options.entryUrl, 'location.href');
  a.equal(identity.readyState, 'complete', 'document.readyState');
});

add('identity.secure-context', 'the page is a secure context', async (ctx, a) => {
  a.equal((await ctx.page.identity()).secure, true, 'isSecureContext');
});

add('identity.no-global-api', 'no Tauri global is exposed to the page', async (ctx, a) => {
  const identity = await ctx.page.identity();
  a.equal(identity.tauriGlobal, 'undefined', 'typeof window.__TAURI__');
  a.deepEqual(identity.tauriKeys, [], 'enumerable __TAURI* globals');
});

add('window.size', 'default inner size is 1280x768, light theme', async (ctx, a) => {
  const identity = await ctx.page.identity();
  a.deepEqual(identity.inner, [1280, 768], 'inner size');
  a.equal(identity.devicePixelRatio, 1, 'devicePixelRatio (the geometry below assumes 1)');
  a.ok(String(identity.colorScheme).includes('light'), `color-scheme is light (got ${identity.colorScheme})`);
  a.ok(!String(identity.colorScheme).includes('dark'), 'color-scheme offers no dark scheme');
});

add('window.minimum', 'a resize below 960x540 is clamped to the minimum', async (ctx, a) => {
  const start = await ctx.drive.getRect();
  await ctx.drive.setRect({ width: 600, height: 400 });
  await ctx.sleep(400);
  const small = (await ctx.page.identity()).inner;
  a.deepEqual(small, [960, 540], 'inner size after a request for 600x400');
  await ctx.drive.setRect({ x: start.x, y: start.y, width: start.width, height: start.height });
  await ctx.sleep(400);
  a.deepEqual((await ctx.page.identity()).inner, [1280, 768], 'inner size after the window is restored');
});

add('render.content', 'the window renders the app, not a blank view', async (ctx, a) => {
  const png = await ctx.drive.screenshot();
  const stats = contentStats(decodePng(png));
  const inner = (await ctx.page.identity()).inner;
  a.near(stats.width, inner[0], 2, 'screenshot width');
  a.near(stats.height, inner[1], 2, 'screenshot height');
  a.ok(stats.colours >= 4, `at least 4 colours rendered (got ${stats.colours})`);
  a.ok(stats.foregroundRatio > 0.001, `content covers part of the view (ratio ${stats.foregroundRatio.toFixed(4)})`);
  ctx.note(`screenshot ${stats.width}x${stats.height}, ${stats.colours} colours, ${(stats.foregroundRatio * 100).toFixed(2)}% content`);
});

add('catalogue.fixtures', 'both fixtures are listed, with 8 and 60 questions', async (ctx, a) => {
  const catalogue = await ctx.page.catalogue();
  a.equal(catalogue.schemaVersion, 1, 'catalogue schema_version');
  a.deepEqual(
    catalogue.exams.map((exam) => [exam.id, exam.count]),
    FIXTURES.map((fixture) => [fixture.id, fixture.count]),
    'exams in catalogue order (id, question count)',
  );
  for (const row of catalogue.rendered) {
    a.ok(row.titleShown, `${row.id}: title is rendered`);
    a.ok(row.countShown, `${row.id}: question count is rendered with the title`);
  }
  a.equal(catalogue.rendered.length, 2, 'rendered exams');
});

add('catalogue.data-load', 'questions load on demand and match the counts; answers stay unloaded', async (ctx, a) => {
  const before = await ctx.page.catalogue();
  for (const fixture of FIXTURES) {
    a.ok(!before.registeredKeys.includes(`${fixture.id}/questions`), `${fixture.id}: questions not loaded at start`);
    a.ok(!before.registeredKeys.includes(`${fixture.id}/answers`), `${fixture.id}: answers not loaded at start`);
  }
  for (const exam of before.exams) {
    const loaded = await ctx.page.loadScript(exam.questions);
    a.equal(loaded.outcome, 'load', `${exam.id}: questions script outcome`);
    a.deepEqual(loaded.added, [`${exam.id}/questions`], `${exam.id}: keys the questions script registered`);
    const shape = await ctx.page.payloadShape(`${exam.id}/questions`);
    a.equal(shape.questionCount, exam.count, `${exam.id}: questions in the loaded payload`);
  }
  const after = await ctx.page.catalogue();
  for (const fixture of FIXTURES) a.ok(!after.registeredKeys.includes(`${fixture.id}/answers`), `${fixture.id}: answers still not loaded`);
});

add('catalogue.missing-script', 'a missing data script never registers a key', async (ctx, a) => {
  const loaded = await ctx.page.loadScript('exams/does-not-exist.questions.js');
  a.ok(['load', 'error'].includes(loaded.outcome), `outcome is load or error (got ${loaded.outcome})`);
  a.deepEqual(loaded.added, [], 'keys registered by a missing script');
  ctx.note(`missing script fires "${loaded.outcome}" on ${ctx.platform}`);
});

add('csp.refusals', 'eval, inline script and inline style are refused; CSSOM styling is allowed', async (ctx, a) => {
  await checkpoint(ctx, 'idle before csp');
  const csp = await runCsp(ctx);
  a.equal(csp.eval.threw, true, 'eval() throws');
  a.equal(csp.eval.name, 'EvalError', 'eval() error name');
  a.equal(csp.newFunction.threw, true, 'new Function() throws');
  a.equal(csp.timerString.ran, false, 'setTimeout(string) does not run');
  a.equal(csp.inlineScript.ran, false, 'inline <script> does not run');
  a.equal(csp.inlineHandler.ran, false, 'inline event handler attribute does not run');
  a.equal(csp.style.attributeApplied, false, 'inline style attribute is not applied');
  a.equal(csp.style.elementApplied, false, 'inline <style> element is not applied');
  a.equal(csp.style.cssomApplied, true, 'CSSOM style changes still apply');
});

add('csp.network', 'script-initiated and markup-initiated requests are refused', async (ctx, a) => {
  const csp = await runCsp(ctx);
  a.match(csp.fetchSelf, /^rejected/, 'fetch of an own-origin file');
  a.match(csp.fetchExternal, /^rejected/, 'fetch of an external URL');
  a.equal(csp.xhr, 'error', 'XMLHttpRequest');
  a.ok(csp.webSocket !== 'open', `WebSocket does not open (got ${csp.webSocket})`);
  a.equal(csp.externalScript, 'error', 'external <script src>');
  a.equal(csp.externalStyle, 'error', 'external stylesheet');
  a.equal(csp.externalImage, 'error', 'external image');
  a.equal(csp.dataImage, 'error', 'data: image (img-src is self only)');
  a.ok(csp.sentinelHits === 0, `no probe reached the sentinel (${csp.sentinelHits} requests)`);
});

add('csp.document', 'base-uri and form-action are refused; frames do not load', async (ctx, a) => {
  const csp = await runCsp(ctx);
  a.equal(csp.base.changed, false, '<base href> does not rebase the document');
  const before = ctx.sentinel.count();
  const form = await ctx.page.formSubmit(ctx.sentinel.url);
  a.equal(form.href, form.before, 'a form submit does not navigate');
  a.equal(ctx.sentinel.count(), before, 'a form submit does not reach the sentinel');
  const violations = (await ctx.page.takeViolations()) ?? [];
  ctx.formViolations = violations;
  a.ok(violations.some((v) => v.directive === 'form-action'), 'a form-action violation is reported');
  await ctx.recoverIfReplaced();
});

add('csp.fonts', 'data: and external font faces are refused', async (ctx, a) => {
  const csp = await runCsp(ctx);
  a.equal(csp.dataFont.loaded, false, 'a data: font face does not load');
  a.equal(csp.externalFont.loaded, false, 'an external font face does not load');
  // A face that fails to load would also fail without a policy (the bytes are not a font), so
  // the refusal itself must be reported: the policy, not the data, is what stopped them.
  const fontReports = csp.violations.filter((v) => v.directive === 'font-src').map((v) => v.blocked);
  a.ok(fontReports.includes('data'), 'the data: font face is reported as refused by font-src');
  a.ok(fontReports.includes(`${ctx.sentinel.url}font.woff2`), 'the external font face is reported as refused by font-src');
});

add('csp.violations', 'every refusal is reported under the right directive', async (ctx, a) => {
  const csp = await runCsp(ctx);
  const directives = new Set(csp.violations.map((v) => v.directive));
  for (const directive of [
    'script-src',
    'script-src-elem',
    'script-src-attr',
    'style-src-elem',
    'style-src-attr',
    'connect-src',
    'img-src',
    'frame-src',
    'font-src',
    'base-uri',
  ]) {
    a.ok(directives.has(directive), `a ${directive} violation was reported`);
  }
  if (ctx.platform === 'linux') {
    // Delivered twice (the config policy and the meta tag), so each refusal is reported twice (ADR 0002 section 2).
    const fetchReports = csp.violations.filter((v) => v.blocked === `${ctx.sentinel.url}fetch`);
    a.equal(fetchReports.length, 2, 'the policy is delivered twice: one refused fetch is reported twice');
  }
});

add('fonts.loaded', 'every declared font face loads, by relative URL', async (ctx, a) => {
  const fonts = await ctx.page.fontsReport();
  if (fonts.declared.length === 0) {
    throw new Gap(`no @font-face rule in this build (body font: ${fonts.bodyFamily}); vendored faces arrive with B0.4 (#73)`);
  }
  a.equal(fonts.status, 'loaded', 'document.fonts.status');
  for (const face of fonts.declared) {
    a.ok(!/data:/i.test(face.src), `${face.family}: no data: source`);
    a.ok(!/local\(/i.test(face.src), `${face.family}: no local() source`);
    a.ok(/url\(/i.test(face.src), `${face.family}: a url() source`);
    const match = fonts.faces.filter((loaded) => loaded.family === face.family);
    a.ok(match.length > 0, `${face.family}: the face is known to document.fonts`);
    for (const loaded of match) a.equal(loaded.status, 'loaded', `${face.family} ${loaded.weight} ${loaded.style}: status`);
  }
  a.ok(fonts.sources.every((source) => !source.unreadable), 'every stylesheet could be read');
});

add('traffic.page', 'the page made no request outside its own origin', async (ctx, a) => {
  const names = await ctx.page.resourceEntries();
  for (const name of names) a.ok(name.startsWith(`${ctx.options.expectedOrigin}/`), `resource ${name} is own-origin`);
  a.equal(ctx.sentinel.count(), 0, 'requests that reached the sentinel server');
  const sockets = await ctx.app.externalSockets();
  if (sockets === null) throw new Gap('socket inspection needs /proc (Linux only)');
  a.deepEqual(sockets.map((row) => `${row.protocol} ${row.local.ip}:${row.local.port} -> ${row.remote.ip}:${row.remote.port}`), [], 'non-loopback sockets of the app tree');
});

add('keys.delivered', 'F6 and one chord of each family reach the page', async (ctx, a) => {
  await ctx.page.installKeyRecorder();
  const before = await ctx.page.readMarker();
  const rect = (await ctx.page.identity()).inner;
  for (const chord of CHORDS) {
    await ctx.drive.chord(...chord.keys);
    await ctx.sleep(120);
    const events = await ctx.page.takeKeys();
    const hit = delivered(events, chord);
    a.ok(hit, `${chord.name}: a keydown with code ${chord.code} and the same modifiers arrived (got ${events.map((e) => e.code).join(',') || 'nothing'})`);
    if (hit) a.equal(hit.trusted, true, `${chord.name}: the event is trusted`);
  }
  const problems = await pageProblems(ctx, before, 'after the chords');
  for (const problem of problems) a.ok(false, problem);
  a.deepEqual((await ctx.page.identity()).inner, rect, 'the window size is unchanged (the webview acted on none)');
  await checkpoint(ctx, 'keys');
});

add('keys.reload-inert', 'F5, Ctrl+R and Ctrl+Shift+R do not reload the page', async (ctx, a) => {
  await ctx.page.installKeyRecorder();
  const before = await ctx.page.readMarker();
  for (const chord of RELOAD_CHORDS) {
    await ctx.drive.chord(...chord.keys);
    await ctx.sleep(300);
    const events = await ctx.page.takeKeys();
    a.ok(delivered(events, chord), `${chord.name}: the page still sees the key`);
    const problems = await pageProblems(ctx, before, chord.name);
    for (const problem of problems) a.ok(false, problem);
    if (problems.length > 0) await ctx.recover();
  }
});

add('keys.os-level', 'keys sent as OS events reach the page and reload nothing', async (ctx, a) => {
  if (!ctx.app.canSendOsKeys()) throw new Gap('no OS-level key tool (xdotool) on this host; WebDriver key events were checked instead');
  await ctx.page.installKeyRecorder();
  const before = await ctx.page.readMarker();
  for (const [spec, chord] of [
    ['F6', CHORDS[0]],
    ['ctrl+alt+t', CHORDS[2]],
    ['ctrl+shift+1', CHORDS[5]],
    ['F5', RELOAD_CHORDS[0]],
    ['ctrl+r', RELOAD_CHORDS[1]],
  ]) {
    await ctx.app.sendOsKey(spec);
    await ctx.sleep(300);
    const events = await ctx.page.takeKeys();
    const hit = delivered(events, chord);
    a.ok(hit, `${chord.name} as an OS event: arrived (got ${events.map((e) => e.code).join(',') || 'nothing'})`);
    if (hit) a.equal(hit.trusted, true, `${chord.name} as an OS event: trusted`);
  }
  for (const problem of await pageProblems(ctx, before, 'after the OS keys')) a.ok(false, problem);
});

add('zoom.keys', 'Ctrl+=, Ctrl+- and Ctrl+0 zoom the page; the viewport follows', async (ctx, a) => {
  const base = (await ctx.page.identity()).inner;
  const zoomed = async (keys) => {
    await ctx.drive.chord(...keys);
    await ctx.sleep(500);
    return (await ctx.page.identity()).inner;
  };
  const first = await zoomed(['Control', '=']);
  a.ok(first[0] < base[0] && first[1] < base[1], `Ctrl+= shrinks the viewport (${base} -> ${first})`);
  ctx.zoomFirst = await checkpoint(ctx, 'zoom', { allowIpc: true });
  const second = await zoomed(['Control', '=']);
  a.ok(second[0] < first[0], `a second Ctrl+= shrinks it further (${first} -> ${second})`);
  ctx.zoomSecond = await checkpoint(ctx, 'zoom 2', { allowIpc: true });
  const reset = await zoomed(['Control', '0']);
  a.deepEqual(reset, base, 'Ctrl+0 restores the viewport');
  const out = await zoomed(['Control', '-']);
  a.ok(out[0] > base[0] && out[1] > base[1], `Ctrl+- grows the viewport (${base} -> ${out})`);
  if (ctx.platform === 'linux') {
    a.near(first[0], base[0] / 1.2, 3, 'one step in is 120% on this engine');
    a.near(out[0], base[0] / 0.8, 3, 'one step out is 80% on this engine');
  }
  a.deepEqual(await zoomed(['Control', '0']), base, 'Ctrl+0 restores the viewport again');
  await checkpoint(ctx, 'zoom end', { allowIpc: true });
});

add('zoom.ipc-violation', 'the first zoom logs one ipc:// violation and no other', async (ctx, a) => {
  const first = ctx.zoomFirst;
  const second = ctx.zoomSecond;
  if (!first) throw new Gap('zoom.keys did not run');
  const signatures = new Set(first.map((v) => `${v.directive}|${String(v.blocked).replace(/%7C/gi, '|')}`));
  if (ctx.platform === 'linux') {
    a.equal(signatures.size, 1, `exactly one distinct violation on first zoom (got ${[...signatures].join(' ; ') || 'none'})`);
    a.equal(ipcOnly(first).length, first.length, 'every first-zoom violation is the connect-src ipc:// one');
    a.ok(first.length >= 1 && first.length <= 2, `reported once per delivered policy, at most twice (got ${first.length})`);
    a.deepEqual(second, [], 'the second zoom logs nothing');
  } else {
    a.ok(ipcOnly(first).length === first.length, 'any first-zoom violation is the ipc:// one');
  }
});

add('nav.external', 'external navigation by script, link, meta refresh and other schemes is denied', async (ctx, a) => {
  const target = ctx.sentinel.url;
  const vectors = [
    ['script location.href', () => ctx.page.scriptNavigate({ how: 'href', url: target })],
    ['script location.assign', () => ctx.page.scriptNavigate({ how: 'assign', url: target })],
    ['script location.replace', () => ctx.page.scriptNavigate({ how: 'replace', url: target })],
    ['meta refresh', () => ctx.page.scriptNavigate({ how: 'meta', url: target })],
    ['link click (script)', async () => (await ctx.page.addLink({ id: 'apcy-smoke-link', href: target, text: 'external', left: 40, top: 120 }), ctx.page.clickById('apcy-smoke-link'))],
    ['link click (WebDriver)', async () => (await ctx.page.addLink({ id: 'apcy-smoke-link', href: target, text: 'external', left: 40, top: 120 }), ctx.drive.clickSelector('#apcy-smoke-link'))],
    ['file: URL', () => ctx.page.scriptNavigate({ how: 'href', url: 'file:///etc/hostname' })],
    ['data: URL', () => ctx.page.scriptNavigate({ how: 'href', url: 'data:text/html,<p>replaced</p>' })],
    ['other path of the app origin', () => ctx.page.scriptNavigate({ how: 'href', url: `${ctx.options.expectedOrigin}/index.html` })],
    ['query on the app origin', () => ctx.page.scriptNavigate({ how: 'href', url: `${ctx.options.entryUrl}?x=1` })],
  ];
  for (const [label, act] of vectors) {
    const { problems } = await attempt(ctx, label, act);
    for (const problem of problems) a.ok(false, problem);
    a.ok(true, label);
    await ctx.page.removeElement('apcy-smoke-link');
  }
  await checkpoint(ctx, 'nav.external');
});

add('nav.popup', 'a popup and a new-window link are denied', async (ctx, a) => {
  const target = ctx.sentinel.url;
  {
    const { problems, detail } = await attempt(ctx, 'window.open', () => ctx.page.scriptNavigate({ how: 'open', url: target }));
    for (const problem of problems) a.ok(false, problem);
    a.equal(detail && detail.opened, null, 'window.open returns null');
  }
  {
    const { problems } = await attempt(ctx, 'window.open(_self)', () => ctx.page.scriptNavigate({ how: 'open-self', url: target }));
    for (const problem of problems) a.ok(false, problem);
  }
  {
    const { problems } = await attempt(ctx, 'target=_blank link', async () => {
      await ctx.page.addLink({ id: 'apcy-smoke-link', href: target, text: 'popup', target: '_blank', left: 40, top: 120 });
      await ctx.drive.clickSelector('#apcy-smoke-link');
    });
    for (const problem of problems) a.ok(false, problem);
    await ctx.page.removeElement('apcy-smoke-link');
  }
  await checkpoint(ctx, 'nav.popup');
});

/**
 * The drop vector. A drag that starts and ends in the page never loads a URL in WebKit (the
 * engine skips the load for a drag the page itself began), so the in-page drag below proves
 * only that the page survives it. Loading a dropped URL needs a drag that comes from another
 * program; no such source exists in this harness, so the check ends as a gap, never a pass.
 */
async function dropVector(ctx, label, href) {
  await ctx.page.installDragRecorder();
  let started = false;
  const { problems } = await attempt(ctx, label, async () => {
    await ctx.page.addLink({ id: 'apcy-smoke-link', href, text: 'drag me', left: 40, top: 120 });
    await ctx.drive.drag('#apcy-smoke-link', 400, 300);
    const events = await ctx.page.takeDragEvents();
    started = events.some((event) => event.type === 'dragstart' && event.trusted);
  });
  await ctx.page.removeElement('apcy-smoke-link');
  return { problems, started };
}

const DROP_GAP =
  'only an in-page drag can be driven here, and WebKit never loads a URL for a drag the page began, so navigation by drop is not exercised; ' +
  'an external drop source (file manager, browser) is the manual step of B0.8';

add('nav.drop', 'dropping an external link onto the window does not navigate', async (ctx, a) => {
  const { problems, started } = await dropVector(ctx, 'drop external link', ctx.sentinel.url);
  for (const problem of problems) a.ok(false, problem);
  a.done();
  throw new Gap(started ? `an in-page drag leaves the page intact, but ${DROP_GAP}` : `the drag did not start; ${DROP_GAP}`);
});

/** Four blob cases of ADR 0002 section 3, each opened as a document by link click and by script. */
function blobCases(ctx) {
  const origin = ctx.options.expectedOrigin;
  const sentinel = ctx.sentinel.url.replace(/\/$/, '');
  const stranger = '4a1f0c2e-7b3d-4d1a-9c5e-2f6a8b0d1e3c';
  return [
    {
      id: 'own-marked',
      title: 'a marked own-origin UUID blob',
      urls: async () => {
        const out = [];
        for (const type of ['text/html', 'application/json']) {
          const url = await ctx.page.makeBlobUrl({ text: type === 'text/html' ? '<!doctype html><title>blob document</title><p>blob document</p>' : '{"blob":"document"}', type });
          out.push({ label: `own blob ${type}`, url: `${url}#attempt-export`, shape: url });
        }
        return out;
      },
    },
    {
      id: 'unmarked',
      title: 'an unmarked own-origin blob',
      urls: async () => {
        const out = [];
        for (const type of ['text/html', 'application/json']) {
          const url = await ctx.page.makeBlobUrl({ text: type === 'text/html' ? '<!doctype html><p>unmarked</p>' : '{"unmarked":true}', type });
          out.push({ label: `unmarked ${type}`, url, shape: url });
          out.push({ label: `other fragment ${type}`, url: `${url}#export`, shape: url });
        }
        return out;
      },
    },
    {
      id: 'other-origin',
      title: 'a marked blob of another origin',
      urls: async () => [
        { label: 'loopback origin', url: `blob:${sentinel}/${stranger}#attempt-export` },
        { label: 'https origin', url: `blob:https://example.invalid/${stranger}#attempt-export` },
        { label: 'other scheme of the app host', url: `blob:${origin === 'tauri://localhost' ? 'https://tauri.localhost' : 'tauri://localhost'}/${stranger}#attempt-export` },
      ],
    },
    {
      id: 'non-uuid',
      title: 'a marked own-origin blob with a path that is not a UUID',
      urls: async () => [
        { label: 'word path', url: `blob:${origin}/not-a-uuid#attempt-export` },
        { label: 'upper-case UUID', url: `blob:${origin}/${stranger.toUpperCase()}#attempt-export` },
        { label: 'UUID with a suffix', url: `blob:${origin}/${stranger}/x#attempt-export` },
      ],
    },
  ];
}

for (const caseId of ['own-marked', 'unmarked', 'other-origin', 'non-uuid']) {
  add(`blob.${caseId}`, `blob case "${caseId}" cannot replace the page (link click and script navigation)`, async (ctx, a) => {
    const spec = blobCases(ctx).find((candidate) => candidate.id === caseId);
    for (const entry of await spec.urls()) {
      if (entry.shape) {
        a.match(entry.shape, new RegExp(`^blob:${ctx.options.expectedOrigin.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')}/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`), `${entry.label}: the engine's blob URL has the shape the guard expects`);
      }
      const vectors = [
        ['link click (WebDriver)', async () => (await ctx.page.addLink({ id: 'apcy-smoke-link', href: entry.url, text: 'open blob', left: 40, top: 120 }), ctx.drive.clickSelector('#apcy-smoke-link'))],
        ['link click (script)', async () => (await ctx.page.addLink({ id: 'apcy-smoke-link', href: entry.url, text: 'open blob', left: 40, top: 120 }), ctx.page.clickById('apcy-smoke-link'))],
        ['location.href', () => ctx.page.scriptNavigate({ how: 'href', url: entry.url })],
        ['location.assign', () => ctx.page.scriptNavigate({ how: 'assign', url: entry.url })],
      ];
      for (const [vector, act] of vectors) {
        const { problems } = await attempt(ctx, `${entry.label} / ${vector}`, act);
        for (const problem of problems) a.ok(false, problem);
        a.ok(true, `${entry.label} / ${vector}`);
        await ctx.page.removeElement('apcy-smoke-link');
      }
    }
    await checkpoint(ctx, `blob.${caseId}`);
  });
}

add('blob.drop', 'each blob case dropped onto the window cannot replace the page', async (ctx, a) => {
  let started = 0;
  for (const spec of blobCases(ctx)) {
    // One URL per case: the drop is a gap whatever it shows, and each drag takes two seconds.
    const [entry] = await spec.urls();
    const result = await dropVector(ctx, `${entry.label} / drop`, entry.url);
    if (result.started) started += 1;
    for (const problem of result.problems) a.ok(false, problem);
  }
  await checkpoint(ctx, 'blob.drop');
  a.done();
  throw new Gap(`${started} in-page drags left the page intact, but ${DROP_GAP}`);
});

const EXPORT_NAME = /^practice-attempt-\d{8}-\d{6}(-\d+)?\.json$/;

async function waitForFile(ctx, known, { timeoutMs = 8000 } = {}) {
  const end = ctx.now() + timeoutMs;
  for (;;) {
    const fresh = (await ctx.downloads.list()).filter((file) => !known.includes(file.name));
    if (fresh.length > 0) {
      // A file that is still growing is not done: wait for two equal sizes.
      await ctx.sleep(300);
      const again = (await ctx.downloads.list()).filter((file) => !known.includes(file.name));
      if (again.length === fresh.length && again.every((file, index) => file.size === fresh[index].size)) return again;
    }
    if (ctx.now() > end) return [];
    await ctx.sleep(100);
  }
}

async function exportOnce(ctx, { text, downloadName, marker = '#attempt-export', known }) {
  const url = await ctx.page.makeBlobUrl({ text, type: 'application/json' });
  await ctx.page.addLink({ id: 'apcy-smoke-export', href: `${url}${marker}`, text: 'export', download: downloadName, left: 40, top: 120 });
  await ctx.drive.clickSelector('#apcy-smoke-export');
  const fresh = await waitForFile(ctx, known);
  await ctx.page.removeElement('apcy-smoke-export');
  return fresh;
}

add('export.download', 'an attempt export is saved to Downloads under a shell-built name', async (ctx, a) => {
  const before = await ctx.page.readMarker();
  const known = (await ctx.downloads.list()).map((file) => file.name);
  const payload = JSON.stringify({ synthetic: true, attempt: 'smoke-1', answers: { 1: 'A', 2: 'C' }, note: 'caf\u00e9 \u2603' });
  // A hostile `download` attribute: the shell must take no path or name from content.
  const fresh = await exportOnce(ctx, { text: payload, downloadName: '../../escape/evil name.sh', known });
  a.equal(fresh.length, 1, 'files saved by one export');
  if (fresh[0]) {
    a.match(fresh[0].name, EXPORT_NAME, 'saved file name');
    a.equal((await ctx.downloads.read(fresh[0].name)).toString('utf8'), payload, 'saved bytes equal the exported bytes');
    ctx.exported = { name: fresh[0].name, text: payload };
  }
  for (const problem of await pageProblems(ctx, before, 'after export')) a.ok(false, problem);
  a.deepEqual(await ctx.downloads.strays(), [], 'files written outside the Downloads folder');
  await checkpoint(ctx, 'export.download');
});

add('export.no-overwrite', 'a second export never overwrites the first', async (ctx, a) => {
  const known = (await ctx.downloads.list()).map((file) => file.name);
  const first = ctx.exported;
  if (!first) throw new Error('export.download did not produce a file to compare with');
  const text = JSON.stringify({ synthetic: true, attempt: 'smoke-2' });
  const fresh = await exportOnce(ctx, { text, downloadName: 'attempt.json', known });
  a.equal(fresh.length, 1, 'files saved by the second export');
  if (fresh[0]) {
    a.ok(fresh[0].name !== first.name, 'the second file has a different name');
    a.match(fresh[0].name, EXPORT_NAME, 'second file name');
    a.equal((await ctx.downloads.read(fresh[0].name)).toString('utf8'), text, 'second file bytes');
  }
  a.equal((await ctx.downloads.read(first.name)).toString('utf8'), first.text, 'the first file is unchanged');
});

add('export.rejected-urls', 'a download of an unmarked, foreign or non-UUID blob saves nothing', async (ctx, a) => {
  const known = (await ctx.downloads.list()).map((file) => file.name);
  const own = await ctx.page.makeBlobUrl({ text: '{"x":1}', type: 'application/json' });
  const stranger = '4a1f0c2e-7b3d-4d1a-9c5e-2f6a8b0d1e3c';
  const cases = [
    ['unmarked own blob', own],
    ['other marker', `${own}#export`],
    ['foreign origin', `blob:http://127.0.0.1:1/${stranger}#attempt-export`],
    ['non-UUID path', `blob:${ctx.options.expectedOrigin}/report#attempt-export`],
  ];
  for (const [label, href] of cases) {
    const before = await ctx.page.readMarker();
    await ctx.page.addLink({ id: 'apcy-smoke-export', href, text: 'export', download: 'x.json', left: 40, top: 120 });
    await ctx.drive.clickSelector('#apcy-smoke-export');
    await ctx.sleep(SETTLE_MS + 500);
    await ctx.page.removeElement('apcy-smoke-export');
    a.deepEqual((await ctx.downloads.list()).map((file) => file.name).filter((name) => !known.includes(name)), [], `${label}: files saved`);
    for (const problem of await pageProblems(ctx, before, label)) a.ok(false, problem);
  }
  await checkpoint(ctx, 'export.rejected');
});

add('import.file-input', 'an exported file is read back through a file input', async (ctx, a) => {
  const exported = ctx.exported;
  if (!exported) throw new Error('export.download did not produce a file to import');
  await ctx.page.addFileInput('apcy-smoke-input');
  await ctx.drive.sendKeysTo('#apcy-smoke-input', ctx.downloads.pathOf(exported.name));
  const chosen = await ctx.page.readInputFile('apcy-smoke-input');
  a.equal(chosen.chosen, true, 'a file was chosen');
  a.equal(chosen.name, exported.name, 'the chosen file name');
  a.equal(chosen.text, exported.text, 'the file content read by the page');
  a.deepEqual(JSON.parse(chosen.text), JSON.parse(exported.text), 'the parsed attempt equals the exported attempt');
  // A name with spaces and non-ASCII characters must reach the input unchanged.
  const odd = await ctx.downloads.place('attempt \u00fc 1.json', exported.text);
  await ctx.page.addFileInput('apcy-smoke-input');
  await ctx.drive.sendKeysTo('#apcy-smoke-input', odd);
  const second = await ctx.page.readInputFile('apcy-smoke-input');
  a.equal(second.name, 'attempt \u00fc 1.json', 'a name with spaces and non-ASCII characters');
  a.equal(second.text, exported.text, 'its content');
  await ctx.page.removeElement('apcy-smoke-input');
  await ctx.downloads.remove('attempt \u00fc 1.json');
});

add('app.export-import', "the app's own export and import controls work", async (ctx, a) => {
  const { appExportSelector: exportSelector, appImportSelector: importSelector } = ctx.options;
  if (!exportSelector || !importSelector) {
    throw new Gap(
      'the app has no export or import control in this build (B0.6, #75); the shell path was checked with a page-built blob and file input. ' +
        'Pass --app-export-selector and --app-import-selector to run the app\'s own controls.',
    );
  }
  const known = (await ctx.downloads.list()).map((file) => file.name);
  await ctx.drive.clickSelector(exportSelector);
  const fresh = await waitForFile(ctx, known);
  a.equal(fresh.length, 1, "files saved by the app's export control");
  if (!fresh[0]) return;
  a.match(fresh[0].name, EXPORT_NAME, 'saved file name');
  JSON.parse((await ctx.downloads.read(fresh[0].name)).toString('utf8'));
  await ctx.drive.sendKeysTo(importSelector, ctx.downloads.pathOf(fresh[0].name));
  await ctx.sleep(500);
  const marker = await ctx.page.readMarker();
  a.equal(marker.alive, true, "the page survives the app's import");
});

add('storage.roundtrip', 'storage survives a close and a relaunch', async (ctx, a) => {
  const nonce = `n-${Math.random().toString(36).slice(2)}-${Date.now()}`;
  const big = `${'\u00e9\u2603x'.repeat(40_000)}-end`;
  await ctx.page.storageClear('apcy:smoke:');
  await ctx.page.storageSet({ 'apcy:smoke:nonce': nonce, 'apcy:smoke:big': big, 'apcy:smoke:json': JSON.stringify({ a: [1, 2, 3], s: 'caf\u00e9' }) });
  // The webview commits a little after the write (ADR 0002 section 4(c)); a close that follows at once is not durable.
  await ctx.sleep(1500);
  await ctx.session.relaunch();
  const back = await ctx.page.storageGet(['apcy:smoke:nonce', 'apcy:smoke:big', 'apcy:smoke:json']);
  a.equal(back['apcy:smoke:nonce'], nonce, 'a short value');
  a.equal(back['apcy:smoke:big'], big, 'a 120 000-character value with non-ASCII text');
  a.equal(back['apcy:smoke:json'], JSON.stringify({ a: [1, 2, 3], s: 'caf\u00e9' }), 'a JSON value');
  const identity = await ctx.page.identity();
  a.equal(identity.origin, ctx.options.expectedOrigin, 'the origin after relaunch');
});

add('storage.location', 'storage lives in the development identifier folder of the isolated profile', async (ctx, a) => {
  const facts = await ctx.profile.facts();
  if (facts === null) throw new Gap('the data folder layout is checked on Linux only (the Windows and macOS locations are B0.8)');
  a.ok(facts.devFolderExists, `${facts.devFolder} exists in the profile`);
  a.ok(facts.localStorageFileExists, `${facts.localStorageFile} exists`);
  a.ok(facts.localStorageBytes > 0, 'the localstorage file holds data');
  a.deepEqual(facts.releaseFolders, [], 'no release-identifier folder in the profile');
  a.deepEqual(facts.realProfileChanges, [], 'app folders that appeared in the real data root');
});

add('instance.second-launch', 'a second launch hands over to the first and exits', async (ctx, a) => {
  const before = await ctx.page.readMarker();
  const counted = ctx.app.canCheckInstances();
  if (counted) a.equal(ctx.app.mainProcesses().length, 1, 'main app processes before the second launch');
  const second = await ctx.app.secondLaunch();
  a.equal(second.exited, true, `the second launch exits by itself (${second.signal ?? 'exited'})`);
  a.equal(second.code, 0, 'the second launch exit code');
  a.ok(second.elapsedMs < 10_000, `the second launch exits promptly (${second.elapsedMs} ms)`);
  await ctx.sleep(500);
  if (counted) a.equal(ctx.app.mainProcesses().length, 1, 'main app processes after the second launch');
  else ctx.note('process count not checked: no process inspection on this platform');
  a.equal((await ctx.drive.handles()).length, 1, 'windows after the second launch');
  for (const problem of await pageProblems(ctx, before, 'after the second launch')) a.ok(false, problem);
});

for (const mode of ['sigterm', 'sigkill-app', 'sigkill-tree']) {
  const titles = {
    sigterm: 'SIGTERM of the app',
    'sigkill-app': 'SIGKILL of the app only',
    'sigkill-tree': 'SIGKILL of the app and its web helper processes',
  };
  add(`kill.${mode}`, `forced termination: ${titles[mode]}; the store opens with earlier records intact`, async (ctx, a) => {
    if (!ctx.app.canKill()) throw new Gap('the kill test needs process control (Linux only here; the Windows kill test is B0.8)');
    const intervalMs = 100;
    await ctx.page.storageClear('apcy:smoke:kill');
    await ctx.page.startKillWriter(intervalMs);
    // Watch the writer from outside, so the last record the page reports is known when the app dies.
    const end = ctx.now() + 3000;
    let seen = null;
    while (ctx.now() < end) {
      await ctx.sleep(40);
      seen = await ctx.page.readKillWriter();
    }
    a.ok(seen && seen.seq >= 20, `the writer made at least 20 records before the kill (got ${seen && seen.seq})`);
    a.equal(seen && seen.errors, 0, 'write errors before the kill');
    const killedAt = await ctx.session.crash(mode, async () => {
      const last = await ctx.page.readKillWriter().catch(() => null);
      if (last) seen = last;
    });
    a.ok(killedAt !== null, 'the app was found and terminated');
    // The relaunch has already happened inside crash(); read what survived.
    const head = JSON.parse((await ctx.page.storageGet(['apcy:smoke:kill-head']))['apcy:smoke:kill-head'] ?? 'null');
    a.ok(head !== null, 'the store opens and holds the newest record head');
    if (head && seen) {
      const keys = await ctx.page.storageKeys('apcy:smoke:kill:');
      a.ok(head.seq <= seen.seq + 8, `the recovered head (${head.seq}) is not newer than the last record seen (${seen.seq})`);
      const lostRecords = Math.max(0, seen.seq - head.seq);
      a.ok(lostRecords * intervalMs <= ctx.options.killLossMs, `at most ${ctx.options.killLossMs} ms of writes lost (lost ${lostRecords} records of ${intervalMs} ms)`);
      // Earlier records are intact: every record up to the head exists, with no hole.
      const expected = Array.from({ length: head.seq }, (_, index) => `apcy:smoke:kill:${String(index + 1).padStart(6, '0')}`);
      const present = new Set(keys);
      const missing = expected.filter((key) => !present.has(key));
      a.deepEqual(missing.slice(0, 5), [], `records missing below the recovered head (${missing.length})`);
      ctx.note(`${mode}: last seen ${seen.seq}, recovered ${head.seq}, lost ${lostRecords * intervalMs} ms`);
    }
    // The store accepts new writes after the crash.
    await ctx.page.storageSet({ 'apcy:smoke:after-kill': mode });
    a.equal((await ctx.page.storageGet(['apcy:smoke:after-kill']))['apcy:smoke:after-kill'], mode, 'a write after recovery reads back');
    await ctx.page.storageClear('apcy:smoke:kill');
  });
}

add('violations.quiet', 'no policy violation other than the expected zoom one', async (ctx, a) => {
  await checkpoint(ctx, 'end');
  a.deepEqual(
    ctx.ledger.map((v) => `${v.label}: ${v.directive} ${v.blocked}`),
    [],
    'unexpected violations outside the deliberate policy tests (seen from the first probe of each launch)',
  );
});

add('traffic.final', 'no request reached the sentinel and no app socket left loopback', async (ctx, a) => {
  a.equal(ctx.sentinel.count(), 0, 'requests that reached the sentinel server');
  const sockets = await ctx.app.externalSockets();
  if (sockets === null) throw new Gap('socket inspection needs /proc (Linux only)');
  a.deepEqual(sockets.map((row) => `${row.protocol} ${row.local.ip}:${row.local.port} -> ${row.remote.ip}:${row.remote.port}`), [], 'non-loopback sockets of the app tree');
  const listeners = await ctx.app.driverListeners();
  if (listeners !== null) {
    for (const row of listeners) a.ok(row.local.ip === '127.0.0.1' || row.local.ip === '::1' || row.local.ip === '0:0:0:0:0:0:0:1', `driver listens on loopback only (got ${row.local.ip}:${row.local.port})`);
    a.ok(listeners.length > 0, 'the driver listens on at least one port');
  }
});

