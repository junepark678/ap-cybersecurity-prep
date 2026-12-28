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
//   ctx.drive                        WebDriver-level actions: keys, click, window rect
//   ctx.sentinel                     the loopback server no request may reach
//   ctx.app                          the app's processes, a second launch, OS keys, external drags, sockets
//   ctx.downloads                    the temporary Downloads folder
//   ctx.session                      relaunch and crash-relaunch of the app
//   ctx.profile                      where the webview data must (and must not) land
//
// Probes that need a page prepared by the harness (a marker, a violation log)
// rely on `ctx.prepare()` having run after every launch.

import { isDeepStrictEqual } from 'node:util';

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

/** Delivery and the effects of a vector are separate evidence. An unchanged page alone proves nothing. */
async function attempt(ctx, a, label, act) {
  const before = await ctx.page.readMarker();
  const sentinelBefore = ctx.sentinel.count();
  const filesBefore = (await ctx.downloads.list()).map((file) => file.name);
  const problems = [];
  try {
    await act();
  } catch (error) {
    problems.push(`${label}: action failed: ${error?.message ?? error}`);
  }
  await ctx.sleep(SETTLE_MS);
  const page = await pageProblems(ctx, before, label);
  problems.push(...page);
  if (ctx.sentinel.count() !== sentinelBefore) problems.push(`${label}: the sentinel server was reached (${ctx.sentinel.count() - sentinelBefore} requests)`);
  const filesAfter = (await ctx.downloads.list()).map((file) => file.name);
  if (JSON.stringify(filesAfter) !== JSON.stringify(filesBefore)) problems.push(`${label}: a file appeared in Downloads`);
  a.ok(problems.length === 0, problems.join('; '));
  if (page.length > 0) await ctx.recover();
}

async function navigate(ctx, how, url) {
  const result = await ctx.page.scriptNavigate({ how, url });
  if (result?.threw !== null) throw new Error(`${how}: ${result?.threw ?? 'no navigation acknowledgement'}`);
  if (how === 'open' && result.opened !== null) throw new Error('window.open did not return null');
  if (how === 'open-self' && result.opened !== null && result.opened !== 'object') throw new Error('missing window.open(_self) result');
}

/** A successful WebDriver call alone cannot show which element received the click. */
async function clickLink(ctx, href, { script = false, target = '', download } = {}) {
  const id = download === undefined ? 'apcy-smoke-link' : 'apcy-smoke-export';
  const link = await ctx.page.addLink({ id, href, text: 'open', target, download, left: 40, top: 120 });
  if (link?.id !== id || link.href !== href) throw new Error(`missing or wrong link for ${href}`);
  if (script) {
    if (await ctx.page.clickById(id) !== true) throw new Error(`script could not click #${id}`);
  } else {
    await ctx.drive.clickSelector(`#${id}`);
  }
  const clicks = await ctx.page.linkClicks(id);
  const click = clicks?.[0];
  if (clicks?.length !== 1 || click.href !== href || click.target !== target || click.trusted !== !script || click.prevented !== false) {
    throw new Error(`expected one uncancelled ${script ? 'script' : 'WebDriver'} click on ${href}, got ${JSON.stringify(clicks)}`);
  }
}

// The deliberate probes never issue IPC, including the zoom command.
async function probeViolations(ctx, label) {
  const reports = await ctx.page.takeViolations();
  if (!Array.isArray(reports)) throw new Error(`${label}: the policy violation log was lost`);
  const unexpected = reports.filter((v) => /^ipc:/i.test(v.blocked));
  for (const report of unexpected) ctx.ledger.push({ label, ...report });
  if (unexpected.length) throw new Error(`${label}: unexpected IPC ${unexpected[0].blocked}`);
  return reports;
}

/** Run the whole policy probe once per launch and keep its result for the several checks that read it. */
async function runCsp(ctx) {
  if (!ctx.memo.csp) {
    await checkpoint(ctx, 'before policy probes');
    const before = ctx.sentinel.count();
    const result = await ctx.page.cspAttempts(ctx.sentinel.url);
    await ctx.sleep(300);
    const violations = await probeViolations(ctx, 'policy probes');
    ctx.memo.csp = { ...result, violations, sentinelHits: ctx.sentinel.count() - before };
  }
  return ctx.memo.csp;
}

const ZOOM_IPC = 'ipc://localhost/plugin%3Awebview%7Cset_webview_zoom';
const isZoomViolation = (v) => v.directive === 'connect-src' && v.blocked === ZOOM_IPC;

/** Only the first zoom can report the zoom command, once per delivered policy. */
export async function checkpoint(ctx, label, { firstZoom = false } = {}) {
  const taken = await ctx.page.takeViolations();
  if (!Array.isArray(taken)) throw new Error(`${label}: the policy violation log was lost`);
  let allowed = firstZoom ? 2 : 0;
  for (const violation of taken) {
    if (allowed > 0 && isZoomViolation(violation)) allowed -= 1;
    else ctx.ledger.push({ label, ...violation });
  }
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
  const violations = await probeViolations(ctx, 'form submission');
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
  a.ok(fonts.declared.length > 0, 'the build declares vendored fonts');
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
  // The preceding Shift+Tab can move focus from the webview to GTK.
  await ctx.drive.focusHome();
  await ctx.page.installKeyRecorder();
  const before = await ctx.page.readMarker();
  for (const chord of RELOAD_CHORDS) {
    await ctx.drive.chord(...chord.keys);
    await ctx.sleep(300);
    const events = await ctx.page.takeKeys();
    a.ok(delivered(events, chord), `${chord.name}: the page still sees the key (got ${JSON.stringify(events)})`);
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
  await checkpoint(ctx, 'before zoom');
  const base = (await ctx.page.identity()).inner;
  const zoomed = async (keys) => {
    await ctx.drive.chord(...keys);
    await ctx.sleep(500);
    return (await ctx.page.identity()).inner;
  };
  const first = await zoomed(['Control', '=']);
  a.ok(first[0] < base[0] && first[1] < base[1], `Ctrl+= shrinks the viewport (${base} -> ${first})`);
  ctx.zoomFirst = await checkpoint(ctx, 'zoom', { firstZoom: true });
  const second = await zoomed(['Control', '=']);
  a.ok(second[0] < first[0], `a second Ctrl+= shrinks it further (${first} -> ${second})`);
  ctx.zoomSecond = await checkpoint(ctx, 'zoom 2');
  const reset = await zoomed(['Control', '0']);
  a.deepEqual(reset, base, 'Ctrl+0 restores the viewport');
  const out = await zoomed(['Control', '-']);
  a.ok(out[0] > base[0] && out[1] > base[1], `Ctrl+- grows the viewport (${base} -> ${out})`);
  if (ctx.platform === 'linux') {
    a.near(first[0], base[0] / 1.2, 3, 'one step in is 120% on this engine');
    a.near(out[0], base[0] / 0.8, 3, 'one step out is 80% on this engine');
  }
  a.deepEqual(await zoomed(['Control', '0']), base, 'Ctrl+0 restores the viewport again');
  ctx.zoomEnd = await checkpoint(ctx, 'zoom end');
});

add('zoom.ipc-violation', 'the first zoom logs one ipc:// violation and no other', async (ctx, a) => {
  const first = ctx.zoomFirst;
  if (!first) throw new Gap('zoom.keys did not run');
  if (ctx.platform === 'linux') a.ok(first.length >= 1, 'the first zoom must report a violation');
  a.ok(first.length <= 2, `reported once per delivered policy, at most twice (got ${first.length})`);
  a.ok(first.every(isZoomViolation), `expected only connect-src ${ZOOM_IPC}, got ${JSON.stringify(first)}`);
  a.deepEqual(ctx.zoomSecond, [], 'the second zoom logs nothing');
  a.deepEqual(ctx.zoomEnd, [], 'reset and zoom out log nothing');
});

add('nav.external', 'external navigation by script, link, meta refresh and other schemes is denied', async (ctx, a) => {
  const target = ctx.sentinel.url;
  const vectors = [
    ['script location.href', () => navigate(ctx, 'href', target)],
    ['script location.assign', () => navigate(ctx, 'assign', target)],
    ['script location.replace', () => navigate(ctx, 'replace', target)],
    ['meta refresh', () => navigate(ctx, 'meta', target)],
    ['link click (script)', () => clickLink(ctx, target, { script: true })],
    ['link click (WebDriver)', () => clickLink(ctx, target)],
    ['file: URL', () => navigate(ctx, 'href', 'file:///etc/hostname')],
    ['data: URL', () => navigate(ctx, 'href', 'data:text/html,<p>replaced</p>')],
    ['other path of the app origin', () => navigate(ctx, 'href', `${ctx.options.expectedOrigin}/index.html`)],
    ['query on the app origin', () => navigate(ctx, 'href', `${ctx.options.entryUrl}?x=1`)],
  ];
  for (const [label, act] of vectors) {
    await attempt(ctx, a, label, act);
    await ctx.page.removeElement('apcy-smoke-link');
  }
  await checkpoint(ctx, 'nav.external');
});

add('nav.popup', 'a popup and a new-window link are denied', async (ctx, a) => {
  const target = ctx.sentinel.url;
  await attempt(ctx, a, 'window.open', () => navigate(ctx, 'open', target));
  await attempt(ctx, a, 'window.open(_self)', () => navigate(ctx, 'open-self', target));
  await attempt(ctx, a, 'target=_blank link', () => clickLink(ctx, target, { target: '_blank' }));
  await ctx.page.removeElement('apcy-smoke-link');
  await checkpoint(ctx, 'nav.popup');
});

// A helper exit alone cannot distinguish hovering from delivering the URL.
async function dropVector(ctx, a, label, href) {
  await ctx.page.installDropRecorder();
  let log;
  try {
    await attempt(ctx, a, label, () => ctx.app.dropUrl(href));
  } finally {
    log = await ctx.page.takeDrop();
  }
  if (!a.ok(log, `${label}: the drop recorder was lost`)) return;
  a.equal(log.startedHere, false, `${label}: no in-page dragstart`);
  a.equal(log.over, true, `${label}: a trusted dragover reached the page`);
  if (!a.equal(log.drops.length, 1, `${label}: exactly one drop reached the page`)) return;
  const [drop] = log.drops;
  a.equal(drop.trusted, true, `${label}: trusted drop`);
  a.equal(drop.prevented, false, `${label}: drop default action allowed`);
  a.equal(drop.uri, href, `${label}: delivered text/uri-list`);
  a.ok(log.ticks > drop.ticks, `${label}: the page timer must advance after drop (${drop.ticks} -> ${log.ticks})`);
  ctx.note(`${label}: trusted=${drop.trusted}, prevented=${drop.prevented}, URI=${drop.uri}, ticks=${drop.ticks}->${log.ticks}`);
}

add('nav.drop', 'dropping an external link onto the window does not navigate', async (ctx, a) => {
  await dropVector(ctx, a, 'drop external link', ctx.sentinel.url);
  await checkpoint(ctx, 'nav.drop');
});

/** Four blob cases of ADR 0002 section 3, opened as documents by click, script and external drop. */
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

function checkBlobShape(ctx, a, entry) {
  if (entry.shape) {
    a.match(entry.shape, new RegExp(`^blob:${ctx.options.expectedOrigin.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')}/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`), `${entry.label}: the engine's blob URL has the shape the guard expects`);
  }
}

for (const caseId of ['own-marked', 'unmarked', 'other-origin', 'non-uuid']) {
  add(`blob.${caseId}`, `blob case "${caseId}" cannot replace the page (link click and script navigation)`, async (ctx, a) => {
    const spec = blobCases(ctx).find((candidate) => candidate.id === caseId);
    for (const entry of await spec.urls()) {
      checkBlobShape(ctx, a, entry);
      const vectors = [
        ['link click (WebDriver)', () => clickLink(ctx, entry.url)],
        ['link click (script)', () => clickLink(ctx, entry.url, { script: true })],
        ['location.href', () => navigate(ctx, 'href', entry.url)],
        ['location.assign', () => navigate(ctx, 'assign', entry.url)],
      ];
      for (const [vector, act] of vectors) {
        await attempt(ctx, a, `${entry.label} / ${vector}`, act);
        await ctx.page.removeElement('apcy-smoke-link');
      }
    }
    await checkpoint(ctx, `blob.${caseId}`);
  });
}

add('blob.drop', 'each blob case dropped onto the window cannot replace the page', async (ctx, a) => {
  for (const spec of blobCases(ctx)) {
    for (const entry of await spec.urls()) {
      checkBlobShape(ctx, a, entry);
      await dropVector(ctx, a, `${entry.label} / drop`, entry.url);
    }
  }
  await checkpoint(ctx, 'blob.drop');
});

export const EXPORT_NAME = /^practice-attempt-\d{8}-\d{6}(-\d+)?\.json$/;

async function waitForFile(ctx, known, { timeoutMs = 8000 } = {}) {
  const end = ctx.now() + timeoutMs;
  for (;;) {
    const fresh = (await ctx.downloads.list()).filter((file) => !known.includes(file.name));
    if (fresh.length > 0) {
      // A file that is still growing is not done: wait for two equal sizes.
      await ctx.sleep(300);
      const again = (await ctx.downloads.list()).filter((file) => !known.includes(file.name));
      if (again.length === fresh.length && again.every((file, index) => file.name === fresh[index].name && file.size === fresh[index].size)) return again;
    }
    if (ctx.now() > end) return [];
    await ctx.sleep(100);
  }
}

async function exportOnce(ctx, { text, downloadName, marker = '#attempt-export', known }) {
  const url = await ctx.page.makeBlobUrl({ text, type: 'application/json' });
  await clickLink(ctx, `${url}${marker}`, { download: downloadName });
  const fresh = await waitForFile(ctx, known);
  await ctx.page.removeElement('apcy-smoke-export');
  return fresh;
}

add('export.download', 'an attempt export is saved to Downloads under a shell-built name', async (ctx, a) => {
  const before = await ctx.page.readMarker();
  const known = (await ctx.downloads.list()).map((file) => file.name);
  const payload = JSON.stringify({ synthetic: true, smokeId: ctx.downloads.smokeId, attempt: 'smoke-1', answers: { 1: 'A', 2: 'C' }, note: 'caf\u00e9 \u2603' });
  // A hostile `download` attribute: the shell must take no path or name from content.
  const fresh = await exportOnce(ctx, { text: payload, downloadName: '../../escape/evil name.sh', known });
  if (a.equal(fresh.length, 1, 'files saved by one export') && a.match(fresh[0].name, EXPORT_NAME, 'saved file name')) {
    if (a.ok(await ctx.downloads.verifyExport(fresh[0].name, payload), 'saved bytes equal the exported bytes')) {
      ctx.exported = { name: fresh[0].name, text: payload };
    }
  }
  for (const problem of await pageProblems(ctx, before, 'after export')) a.ok(false, problem);
  a.deepEqual(await ctx.downloads.strays(), [], 'files written outside the Downloads folder');
  await checkpoint(ctx, 'export.download');
});

add('export.no-overwrite', 'a second export never overwrites the first', async (ctx, a) => {
  const known = (await ctx.downloads.list()).map((file) => file.name);
  const first = ctx.exported;
  if (!first) throw new Error('export.download did not produce a file to compare with');
  const text = JSON.stringify({ synthetic: true, smokeId: ctx.downloads.smokeId, attempt: 'smoke-2' });
  const fresh = await exportOnce(ctx, { text, downloadName: 'attempt.json', known });
  if (a.equal(fresh.length, 1, 'files saved by the second export') && a.match(fresh[0].name, EXPORT_NAME, 'second file name')) {
    a.ok(fresh[0].name !== first.name, 'the second file has a different name');
    a.ok(await ctx.downloads.verifyExport(fresh[0].name, text), 'second file bytes');
  }
  a.ok(await ctx.downloads.verifyExport(first.name, first.text), 'the first file is unchanged');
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
    await clickLink(ctx, href, { download: 'x.json' });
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
  if (!a.ok(await ctx.downloads.verifyExport(exported.name, exported.text), 'the export is still the file we saved')) return;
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

/** Wait for a screen transition or a completed file read, with implicit WebDriver waits off. */
async function waitForApp(ctx, selector) {
  const end = ctx.now() + 8000;
  while (ctx.now() < end) {
    const view = await ctx.page.appView(selector);
    if (view) return view;
    await ctx.sleep(100);
  }
  throw new Error(`timed out waiting for the app control ${selector}`);
}

add('app.export-import', 'Home exports, deletes and reimports a sitting with its answer and review mark', async (ctx, a) => {

  const view = (selector) => waitForApp(ctx, selector);
  const click = async (selector) => {
    await view(selector);
    await ctx.drive.clickSelector(selector);
  };
  const prefix = 'apcy:v1:attempt:';
  const fileInput = '.Home input.Home__file[type="file"]';
  const confirm = '[role="dialog"] .Dialog__actions .Pill--primary';
  const outcome = '#home-outcome .Notice--action';
  const question = '.QuestionPane[data-question="1"]';
  const student = `Smoke ${ctx.downloads.smokeId.slice(0, 8)}`;
  const catalogue = await ctx.page.catalogue();
  const mini = catalogue.exams.find((exam) => exam.id === 'fx-mini');
  // The earlier catalogue probe registered questions outside the app's loader. Start clean.
  if (catalogue.registeredKeys.includes('fx-mini/questions')) await ctx.session.relaunch();
  a.deepEqual((await view(fileInput)).rows, [], 'Home starts empty');
  a.deepEqual(await ctx.page.storageKeys(prefix), [], 'no pre-existing attempts');
  a.done();

  await click('.Home [data-exam="fx-mini"] button');
  const nameInput = '.Setup input[name="studentName"]';
  await view(nameInput);
  await ctx.drive.sendKeysTo(nameInput, student);
  await click('.Setup__actions .Pill--primary');
  await click('.SectionIntro__actions button');
  await click(`${question} [role="radio"][data-option="B"]`);
  await click(`${question} .QuestionBar__mark button`);
  const work = { student, selected: ['B'], marked: 'true' };
  a.ok(isDeepStrictEqual((await view(question)).work, work), 'work entered on question 1');
  await click('.ExamFrame__tool--more button');
  await click('.MoreMenu li:last-child [role="menuitem"]');
  await click('.MoreConfirm--exit .Checkbox');
  await click(confirm);

  const home = await view('.Home [data-attempt]');
  const id = home.rows[0]?.id;
  if (!a.match(id, /^[a-f0-9]{32}$/, 'new attempt ID')) return;
  const rows = [{ id, displayedId: id, form: mini.title, student }];
  a.ok(isDeepStrictEqual(home.rows, rows), 'one Home row for the new sitting');
  const key = prefix + id;
  const stored = async () => JSON.parse((await ctx.page.storageGet([key]))[key]);
  const original = await stored();
  const { revision, snapshot } = original ?? {};
  const attempt = snapshot?.attempt;
  a.match(original?.recordId, /^[a-f0-9]{32}$/, 'original storage record ID');
  a.ok(Number.isSafeInteger(revision) && revision > 0, 'the sitting has a saved revision');
  a.deepEqual([attempt?.id, attempt?.studentName, attempt?.examId, attempt?.examHash], [id, student, mini.id, mini.hash], 'saved identity');
  const first = attempt?.questions?.[1];
  a.deepEqual([first?.selected, first?.marked], ['B', true], 'saved answer and mark');
  a.done();

  const action = (label) => `.Home [data-attempt="${id}"] button[aria-label^="${label},"]`;
  const which = `${mini.title}, ${student}, attempt ID ${id}.`;
  const known = (await ctx.downloads.list()).map((file) => file.name);
  await click(action('Export'));
  a.deepEqual((await view(confirm)).dialog, ['Export this attempt?', which, 'Export'], 'export confirmation names the sitting');
  await ctx.sleep(SETTLE_MS);
  a.deepEqual((await ctx.downloads.list()).map((file) => file.name), known, 'no download before confirmation');
  a.done();
  await ctx.drive.clickSelector(confirm);
  const fresh = await waitForFile(ctx, known);
  if (!a.equal(fresh.length, 1, 'files saved by the confirmed export')) return;
  const { name, size } = fresh[0];
  if (!a.match(name, EXPORT_NAME, 'app export file name')) return;
  const file = JSON.parse((await ctx.downloads.read(name)).toString('utf8'));
  const expected = { format: 'apcy-attempt', version: 1, revision, examId: mini.id, examHash: mini.hash, snapshot };
  if (!a.ok(isDeepStrictEqual(file, expected), 'download matches the saved attempt envelope and entire snapshot')) return;

  // Only delete the synthetic sitting just verified above. Drop all in-memory state too.
  await click(action('Delete'));
  const checkbox = '[role="dialog"] .Checkbox';
  if (!a.deepEqual((await view(checkbox)).dialog, ['Delete this attempt?', which, 'Delete attempt'], 'delete confirmation names the sitting')) return;
  await ctx.drive.clickSelector(checkbox);
  await click(confirm);
  const deleted = await view(outcome);
  a.equal(deleted.notice, 'The attempt was deleted.', 'Home reports deletion');
  a.deepEqual(deleted.rows, [], 'Home removed the original attempt');
  a.deepEqual(await ctx.page.storageKeys(prefix), [], 'deletion removed the saved attempt');
  a.done();
  await ctx.sleep(1500); // Allow WebKit to commit the deletion before closing.
  await ctx.session.relaunch();
  a.deepEqual((await view(fileInput)).rows, [], 'Home is empty after relaunch');
  a.deepEqual(await ctx.page.storageKeys(prefix), [], 'storage is empty before import');
  a.done();

  const before = await ctx.page.readMarker();
  await ctx.drive.sendKeysTo(fileInput, ctx.downloads.pathOf(name));
  const imported = await view(outcome);
  a.equal(imported.notice, 'The attempt file was imported.', 'Home reports a saved import');
  a.ok(isDeepStrictEqual(imported.rows, rows), 'Home restored the exported identity');
  a.deepEqual(await ctx.page.storageKeys(prefix), [key], 'only the exported attempt was restored');
  const restored = await stored();
  a.match(restored?.recordId, /^[a-f0-9]{32}$/, 'imported storage record ID');
  a.ok(restored?.recordId !== original.recordId, 'import created a new storage record');
  a.equal(restored?.revision, revision, 'restored revision');
  a.ok(isDeepStrictEqual(restored?.snapshot, snapshot), 'restored snapshot matches the export');
  a.done();
  await click(action('Resume'));
  a.ok(isDeepStrictEqual((await view(question)).work, work), 'Resume shows the same student, answer and review mark');
  const after = await ctx.page.readMarker();
  a.ok(after.alive && after.token === before.token, 'the page survives import and Resume');
  a.done();
  ctx.note(`${name} (${size} bytes), fx-mini attempt ${id}, revision ${revision}, deleted, reimported and resumed at question 1 with B selected and marked`);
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
  if (facts === null) throw new Gap('the WebKitGTK storage layout was unavailable');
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
    if (!ctx.app.canKill()) throw new Gap('the kill test needs process control');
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

add('app.plan-sitting', 'the v2 branching fixture opens question 1 and saves its choice without loading answers', async (ctx, a) => {
  const form = 'cyber/1/fx-branch';
  const question = '.QuestionPane[data-item="fx-branch-r1-q01"]';
  const prefix = 'apcy:v2:attempt:';
  const click = async selector => {
    await waitForApp(ctx, selector);
    await ctx.drive.clickSelector(selector);
  };
  await ctx.session.relaunch();
  const before = await ctx.page.storageKeys(prefix);
  try {
    await click(`[data-exam="${form}"] .ExamCard__head button`);
    await click('.Setup--plan .Pill--primary');
    await click('.SectionIntro__actions .Pill--primary');
    a.deepEqual((await waitForApp(ctx, question)).work.selected, [], 'the v2 question opens blank');
    await click(`${question} [data-option="C"]`);
    a.deepEqual((await waitForApp(ctx, question)).work.selected, ['C'], 'the choice renders in the v2 sitting');
    const added = (await ctx.page.storageKeys(prefix)).filter(key => !before.includes(key));
    a.equal(added.length, 1, 'one new v2 attempt record');
    const values = await ctx.page.storageGet(added);
    const record = JSON.parse(values[added[0]]);
    a.equal(record.snapshot.examId, form, 'the v2 attempt belongs to the branching form');
    a.equal(record.snapshot.state.items['fx-branch-r1-q01'].response, 'C', 'the v2 record contains the selected choice');
    const keys = (await ctx.page.catalogue()).registeredKeys;
    a.deepEqual(keys.filter(key => /\/(?:answers|route-keys)(?:\/|$)/.test(key)), [], 'no key script registered');
  } finally {
    await ctx.session.relaunch();
  }
});

if (process.env.APCY_ME17_NATIVE === '1') {
  add('app.calculator-sitting', 'the timed calculator evaluates and saves a scientific expression', async (ctx, a) => {
    const form = 'cyber/1/fx-calc';
    const prefix = 'apcy:v2:attempt:';
    const click = async selector => {
      await waitForApp(ctx, selector);
      await ctx.drive.clickSelector(selector);
    };
    await ctx.session.relaunch();
    const before = await ctx.page.storageKeys(prefix);
    try {
      await click(`[data-exam="${form}"] .ExamCard__head button`);
      await click('.Setup--plan .Pill--primary');
      await click('.SectionIntro__actions .Pill--primary');
      await click('.ExamFrame__tool--calculator button');
      const field = '.CalcPanel .WkRow [role="textbox"][aria-label="Row 1"]';
      await waitForApp(ctx, field);
      await ctx.drive.sendKeysTo(field, '2^10');
      await waitForApp(ctx, '.CalcPanel .WkRow .WkResult[data-value="1024"]');
      const added = (await ctx.page.storageKeys(prefix)).filter(key => !before.includes(key));
      a.equal(added.length, 1, 'one new v2 attempt record');
      const values = await ctx.page.storageGet(added);
      const record = JSON.parse(values[added[0]]);
      a.equal(record.snapshot.examId, form, 'the v2 attempt belongs to the calculator fixture');
      a.equal(record.snapshot.state.tools.calculator.expressions[0].text, '2^10', 'the attempt saves the expression');
      a.equal(record.snapshot.state.phase.kind, 'item', 'the attempt remains in its timed part');
      a.equal(Number.isFinite(record.snapshot.state.deadline), true, 'the part has a running deadline');
    } finally {
      await ctx.session.relaunch();
    }
  });

  add('app.calculator-keys', 'calculator row Table keeps keyboard focus inside the calculator', async (ctx, a) => {
    const form = 'cyber/1/fx-calc';
    await ctx.session.relaunch();
    try {
      await ctx.drive.clickSelector(`[data-exam="${form}"] .ExamCard__head button`);
      await waitForApp(ctx, '.Setup--plan .Pill--primary');
      await ctx.drive.clickSelector('.Setup--plan .Pill--primary');
      await waitForApp(ctx, '.SectionIntro__actions .Pill--primary');
      await ctx.drive.clickSelector('.SectionIntro__actions .Pill--primary');
      await waitForApp(ctx, '.QuestionPane [role="radio"]');
      await ctx.drive.clickSelector('.ExamFrame__tool--calculator button');
      const field = '.CalcPanel .WkRow [role="textbox"][aria-label="Row 1"]';
      await waitForApp(ctx, field);
      await ctx.drive.sendKeysTo(field, 'y=x');
      await waitForApp(ctx, '.CalcPanel .WkRow [aria-label="Row 1 menu"]');
      await ctx.drive.clickSelector('.CalcPanel .WkRow [aria-label="Row 1 menu"]');
      await waitForApp(ctx, '[role="menuitem"][data-choice="table"]');
      await ctx.drive.clickSelector('[role="menuitem"][data-choice="table"]');
      a.ok((await ctx.page.calculatorFocus()).inPanel, 'focus remains in the calculator after Table');
    } finally {
      await ctx.session.relaunch();
    }
  });

  add('app.calculator-graph', 'the calculator draws both exam curves and announces their intersection', async (ctx, a) => {
    await ctx.session.relaunch();
    try {
      await ctx.drive.clickSelector('[data-exam="cyber/1/fx-calc"] .ExamCard__head button');
      await waitForApp(ctx, '.Setup--plan .Pill--primary');
      await ctx.drive.clickSelector('.Setup--plan .Pill--primary');
      await waitForApp(ctx, '.SectionIntro__actions .Pill--primary');
      await ctx.drive.clickSelector('.SectionIntro__actions .Pill--primary');
      const endSection = async () => {
        await waitForApp(ctx, '.Pill--question');
        await ctx.drive.clickSelector('.Pill--question');
        await waitForApp(ctx, '.Navigator__foot .Pill--review');
        await ctx.drive.clickSelector('.Navigator__foot .Pill--review');
        await waitForApp(ctx, '.ReviewPage .Pill--primary');
        await ctx.drive.clickSelector('.ReviewPage .Pill--primary');
        await waitForApp(ctx, '[role="dialog"]');
        await waitForApp(ctx, '[role="dialog"] input[type="checkbox"]');
        await ctx.drive.clickSelector('[role="dialog"] input[type="checkbox"]');
        await waitForApp(ctx, '[role="dialog"] .Dialog__actions .Pill--primary');
        await ctx.drive.clickSelector('[role="dialog"] .Dialog__actions .Pill--primary');
      };
      for (let section = 0; section < 2; section += 1) {
        await endSection();
        await waitForApp(ctx, '.SectionIntro__actions .Pill--primary');
        await ctx.drive.clickSelector('.SectionIntro__actions .Pill--primary');
      }
      await endSection();
      let intro = await ctx.page.appView('.SectionIntro__actions .Pill--primary');
      if (!intro) {
        await waitForApp(ctx, '.BreakScreen .Pill--break');
        await ctx.drive.clickSelector('.BreakScreen .Pill--break');
        intro = await waitForApp(ctx, '.SectionIntro__actions .Pill--primary');
      } else {
        await waitForApp(ctx, '.SectionIntro__actions .Pill--primary');
      }
      await ctx.drive.clickSelector('.SectionIntro__actions .Pill--primary');
      await waitForApp(ctx, '.ExamFrame__tool--calculator button');
      await ctx.drive.clickSelector('.ExamFrame__tool--calculator button');
      const first = '.CalcPanel .WkRow [role="textbox"][aria-label="Row 1"]';
      await waitForApp(ctx, first);
      await ctx.drive.sendKeysTo(first, 'y=x^2-3');
      await ctx.drive.clickSelector('.CalcPanel [data-part="add"]');
      await waitForApp(ctx, '[role="menuitem"][data-choice="expression"]');
      await ctx.drive.clickSelector('[role="menuitem"][data-choice="expression"]');
      const second = '.CalcPanel .WkRow [role="textbox"][aria-label="Row 2"]';
      await waitForApp(ctx, second);
      await ctx.drive.sendKeysTo(second, 'y=2x+5');
      await waitForApp(ctx, '.CalcPanel canvas.GraphSurface__canvas[aria-label*="x^2-3"]');
      let graph = await ctx.page.calculatorGraph();
      a.match(graph.label, /y=x\^2-3, y=2x\+5/);
      a.ok(graph.curvePixels.blue > 0, `first curve colour is painted on the canvas (${graph.curvePixels.blue} blue pixels)`);
      a.ok(graph.curvePixels.pink > 0, `second curve colour is painted on the canvas (${graph.curvePixels.pink} pink pixels)`);
      const range = graph.label.match(/x from ([−-]?\d+(?:\.\d+)?) to ([−-]?\d+(?:\.\d+)?), y from ([−-]?\d+(?:\.\d+)?) to ([−-]?\d+(?:\.\d+)?)/);
      a.ok(range, `graph canvas exposes its axes (${graph.label})`);
      if (!range) return;
      const [xMin, xMax, yMin, yMax] = range.slice(1).map(value => Number(value.replace('−', '-')));
      const rect = await ctx.drive.elementRect('.CalcPanel canvas.GraphSurface__canvas');
      await ctx.drive.clickAt(rect.x + (-2 - xMin) / (xMax - xMin) * rect.width, rect.y + (yMax - 1) / (yMax - yMin) * rect.height);
      await ctx.sleep(150);
      graph = await ctx.page.calculatorGraph();
      a.match(graph.live, /Intersection of y=x\^2-3 and y=2x\+5: \(−2, 1\)/);
    } finally {
      await ctx.session.relaunch();
    }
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
