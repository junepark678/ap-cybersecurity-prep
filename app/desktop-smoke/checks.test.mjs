// Every check, against a stand-in app: the unmodified stand-in passes them all (except the
// documented gaps), and each mutation of it must make the check that guards that property
// fail. Together the mutations cover every check, so no assertion is untested in the negative.
// Run with `node --test desktop-smoke/`.

import assert from 'node:assert/strict';
import { test } from 'node:test';

import { checks } from './checks.mjs';
import { makeFake, SENTINEL } from './fake-app.mjs';
import { runChecks } from './kit.mjs';

const GOLDEN_GAPS = ['app.export-import'];
const DROPS = ['nav.drop', 'blob.drop'];

async function run(mutation) {
  const ctx = makeFake(mutation);
  const results = await runChecks(checks, ctx);
  return Object.fromEntries(results.map((result) => [result.id, result]));
}

const statuses = (results, status) => Object.values(results).filter((result) => result.status === status).map((result) => result.id);
const BAD_FACE = { status: 'loaded', declared: [{ family: 'Body', src: 'url(fonts/body.woff2)', weight: '400', style: 'normal' }], faces: [{ family: 'Body', status: 'loaded', weight: '400', style: 'normal' }], sources: [], bodyFamily: 'Body' };
const withFace = (patch) => ({ fonts: { ...BAD_FACE, ...patch } });

test('the unmodified stand-in passes every check and leaves only the documented gaps', async () => {
  const results = await run({});
  assert.deepEqual(statuses(results, 'fail'), [], JSON.stringify(Object.values(results).filter((r) => r.status === 'fail'), null, 1));
  assert.deepEqual(statuses(results, 'gap'), GOLDEN_GAPS);
  assert.equal(Object.keys(results).length, checks.length);
  for (const id of ['csp.violations', 'zoom.ipc-violation', 'kill.sigkill-tree', 'blob.own-marked', 'export.no-overwrite']) assert.equal(results[id].status, 'pass', id);
});

test('with a face declared, an app control pair and no OS-key tool, the gaps move accordingly', async () => {
  const results = await run({ ...withFace({}), selectors: true, noOsKeys: true });
  assert.deepEqual(statuses(results, 'fail'), []);
  assert.deepEqual(statuses(results, 'gap'), ['keys.os-level']);
  assert.equal(results['fonts.loaded'].status, 'pass');
  assert.equal(results['app.export-import'].status, 'pass');
});

const NAVIGATION = ['nav.external', 'blob.own-marked', 'blob.unmarked', 'blob.other-origin', 'blob.non-uuid'];

async function selected(ctx, only) {
  return (await runChecks(checks, ctx, { only })).filter((result) => result.status !== 'skip');
}

test('all 58 external and blob actions fail individually when the driver throws, even on an intact page', async () => {
  const ctx = makeFake();
  let attempted = 0;
  const fail = async () => {
    attempted += 1;
    throw new Error('driver unavailable');
  };
  ctx.page.scriptNavigate = ctx.page.clickById = ctx.drive.clickSelector = fail;
  const results = await selected(ctx, NAVIGATION);
  assert.equal(attempted, 58);
  assert.deepEqual(results.map((result) => result.id), NAVIGATION);
  assert.deepEqual(results.map((result) => result.detail.match(/action failed: driver unavailable/g)?.length), [10, 8, 16, 12, 12]);
  for (const result of results) assert.equal(result.status, 'fail', result.id);
  assert.equal(ctx.sentinel.count(), 0);
  assert.equal(ctx.fake.launch, 1, 'action failure alone should not reload the document and invalidate the remaining blobs');
});

for (const [name, change, reason] of [
  ['a missing anchor', (ctx) => { ctx.page.addLink = async () => null; }, /missing or wrong link/],
  ['a failed script click', (ctx) => { ctx.page.clickById = async () => false; }, /script could not click/],
  ['a driver click that never arrives', (ctx) => { ctx.drive.clickSelector = async () => null; }, /uncancelled WebDriver click/],
  ['a cancelled click', (ctx) => {
    const recorded = ctx.page.linkClicks;
    ctx.page.linkClicks = async (id) => (await recorded(id)).map((click) => ({ ...click, prevented: true }));
  }, /uncancelled/],
  ['a script exception returned by the page', (ctx) => { ctx.page.scriptNavigate = async () => ({ threw: 'SecurityError' }); }, /SecurityError/],
  ['a missing script result', (ctx) => { ctx.page.scriptNavigate = async () => null; }, /no navigation acknowledgement/],
]) {
  test(`${name} fails external and blob navigation`, async () => {
    const ctx = makeFake();
    change(ctx);
    const results = await selected(ctx, NAVIGATION);
    for (const result of results) {
      assert.equal(result.status, 'fail', result.id);
      assert.match(result.detail, reason);
    }
  });
}

test('lost popup attempts and a missing download click cannot pass as refusals', async () => {
  const ctx = makeFake();
  ctx.page.scriptNavigate = async () => ({ threw: 'TypeError' });
  ctx.drive.clickSelector = async () => null;
  const [popup, downloads] = await selected(ctx, ['nav.popup', 'export.rejected-urls']);
  assert.equal(popup.status, 'fail');
  assert.match(popup.detail, /window.open.*TypeError.*window.open\(_self\).*TypeError.*target=_blank link/);
  assert.equal(downloads.status, 'fail');
  assert.match(downloads.detail, /uncancelled WebDriver click/);
});

const ZOOM_IPC = 'ipc://localhost/plugin%3Awebview%7Cset_webview_zoom';
for (const probe of ['cspAttempts', 'formSubmit']) {
  for (const blocked of [ZOOM_IPC, 'ipc://unrelated/command']) {
    test(`${probe} rejects and records ${blocked} before zoom`, async () => {
      const ctx = makeFake();
      const original = ctx.page[probe];
      ctx.page[probe] = async (...args) => {
        const result = await original(...args);
        ctx.fake.violations.push({ directive: 'connect-src', blocked });
        return result;
      };
      const [document, quiet] = await selected(ctx, ['csp.document', 'violations.quiet']);
      assert.equal(document.status, 'fail');
      assert.equal(quiet.status, 'fail');
      assert.equal(ctx.ledger[0].blocked, blocked);
    });
  }
}

for (const blocked of [ZOOM_IPC.replace('localhost', 'localhost.invalid'), ZOOM_IPC.replace('set_webview_zoom', 'other'), ZOOM_IPC + '?x']) {
  test(`the first zoom rejects ${blocked} and records it in the ledger`, async () => {
    const ctx = makeFake({ zoomNoViolation: true });
    const chord = ctx.drive.chord;
    ctx.drive.chord = async (...keys) => {
      await chord(...keys);
      ctx.fake.violations.push({ directive: 'connect-src', blocked });
      ctx.drive.chord = chord;
    };
    const [, zoom, quiet] = await selected(ctx, ['zoom', 'violations.quiet']);
    assert.equal(zoom.status, 'fail');
    assert.equal(quiet.status, 'fail');
    assert.equal(ctx.ledger[0].blocked, blocked);
  });
}

test('even the exact zoom IPC is unexpected during reset or zoom out', async () => {
  for (const key of ['0', '-']) {
    const ctx = makeFake();
    const chord = ctx.drive.chord;
    ctx.drive.chord = async (...keys) => {
      await chord(...keys);
      if (keys.at(-1) === key) ctx.fake.violations.push({ directive: 'connect-src', blocked: ZOOM_IPC });
    };
    const [, zoom, quiet] = await selected(ctx, ['zoom', 'violations.quiet']);
    assert.equal(zoom.status, 'fail');
    assert.equal(quiet.status, 'fail');
    assert.equal(ctx.ledger[0].label, 'zoom end');
  }
});

test('Linux drops the sentinel and all four blob cases, including the actual page-created URLs', async () => {
  const ctx = makeFake();
  const results = await runChecks(checks, ctx, { only: DROPS });
  assert.deepEqual(results.filter((result) => result.status === 'pass').map((result) => result.id), DROPS);
  const [external, ...urls] = ctx.fake.droppedUrls;
  assert.equal(external, SENTINEL);
  assert.equal(new Set(urls).size, 12);
  const own = [...ctx.fake.blobs.keys()];
  assert.equal(own.length, 4);
  for (const url of own.slice(0, 2)) assert.ok(urls.includes(`${url}#attempt-export`));
  for (const url of own.slice(2)) assert.ok(urls.includes(url));
  assert.ok(urls.some((url) => url.startsWith(`blob:${SENTINEL}`) && url.endsWith('#attempt-export')));
  assert.ok(urls.includes('blob:tauri://localhost/not-a-uuid#attempt-export'));
  assert.equal(ctx.fake.dropLog, null);
});

test('Windows reports both external drops as gaps without invoking the Linux helper', async () => {
  const ctx = makeFake();
  ctx.platform = 'win32';
  const results = await runChecks(checks, ctx, { only: DROPS });
  assert.deepEqual(results.filter((result) => result.status === 'gap').map((result) => result.id), DROPS);
  assert.deepEqual(ctx.fake.droppedUrls, []);
});

test('without /proc the process-based checks end as gaps, never as passes', async () => {
  const results = await run({ noProcfs: true });
  assert.deepEqual(statuses(results, 'fail'), []);
  for (const id of ['kill.sigterm', 'kill.sigkill-app', 'kill.sigkill-tree', 'storage.location', 'traffic.page', 'traffic.final']) {
    assert.equal(results[id].status, 'gap', id);
  }
  // The second launch is still asserted by its exit code and the page, without a process count.
  assert.equal(results['instance.second-launch'].status, 'pass');
});

/** [name, mutation, check ids that must fail] */
const MUTANTS = [
  ['document title', { identity: { title: 'Practice Exam 2' } }, ['identity.title']],
  ['native title', { nativeTitle: 'Practice Exam (Dev)' }, ['identity.title']],
  ['origin', { identity: { origin: 'https://tauri.localhost' } }, ['identity.origin']],
  ['location', { identity: { href: 'tauri://localhost/index.html' } }, ['identity.origin']],
  ['not loaded', { identity: { readyState: 'loading' } }, ['identity.origin']],
  ['insecure context', { identity: { secure: false } }, ['identity.secure-context']],
  ['global api', { identity: { tauriGlobal: 'object' } }, ['identity.no-global-api']],
  ['internals enumerable', { identity: { tauriKeys: ['__TAURI_INTERNALS__'] } }, ['identity.no-global-api']],
  ['default size', { identity: { inner: [1100, 700] } }, ['window.size']],
  ['pixel ratio', { identity: { devicePixelRatio: 2 } }, ['window.size']],
  ['dark scheme', { identity: { colorScheme: 'light dark' } }, ['window.size']],
  ['no minimum', { noMinimum: true }, ['window.minimum']],
  ['wrong minimum', { minimum: [600, 400] }, ['window.minimum']],
  ['no restore', { noRestore: true }, ['window.minimum']],
  ['blank view', { blankView: true }, ['render.content']],
  ['wrong question count', { exams: [{ id: 'fx-mini', title: 'Fixture exam, mini', order: 0, count: 8, questions: 'exams/fx-mini.questions.js', answers: 'exams/fx-mini.answers.js' }, { id: 'fx-full', title: 'Fixture exam, full', order: 1, count: 61, questions: 'exams/fx-full.questions.js', answers: 'exams/fx-full.answers.js' }] }, ['catalogue.fixtures']],
  ['one fixture only', { exams: [{ id: 'fx-mini', title: 'Fixture exam, mini', order: 0, count: 8, questions: 'exams/fx-mini.questions.js', answers: 'exams/fx-mini.answers.js' }] }, ['catalogue.fixtures']],
  ['catalogue not rendered', { catalogueUnrendered: true }, ['catalogue.fixtures']],
  ['payload shorter than listed', { payloadCounts: { 'fx-mini': 7, 'fx-full': 60 } }, ['catalogue.data-load']],
  ['answers loaded eagerly', { answersEager: true }, ['catalogue.data-load']],
  ['data script fails', { dataScriptFails: true }, ['catalogue.data-load']],
  ['missing script registers a key', { missingScriptRegisters: true }, ['catalogue.missing-script']],
  ['eval allowed', { csp: { eval: { threw: false, value: '2' } } }, ['csp.refusals']],
  ['new Function allowed', { csp: { newFunction: { threw: false } } }, ['csp.refusals']],
  ['string timer allowed', { csp: { timerString: { ran: true } } }, ['csp.refusals']],
  ['inline script runs', { csp: { inlineScript: { ran: true } } }, ['csp.refusals']],
  ['inline handler runs', { csp: { inlineHandler: { ran: true } } }, ['csp.refusals']],
  ['inline style attribute applies', { csp: { style: { attributeApplied: true } } }, ['csp.refusals']],
  ['inline style element applies', { csp: { style: { elementApplied: true } } }, ['csp.refusals']],
  ['CSSOM styling blocked', { csp: { style: { cssomApplied: false } } }, ['csp.refusals']],
  ['fetch of own origin works', { csp: { fetchSelf: 'resolved' } }, ['csp.network']],
  ['external fetch works', { csp: { fetchExternal: 'resolved' } }, ['csp.network']],
  ['XHR works', { csp: { xhr: 'loaded' } }, ['csp.network']],
  ['WebSocket opens', { csp: { webSocket: 'open' } }, ['csp.network']],
  ['external script loads', { csp: { externalScript: 'load' } }, ['csp.network']],
  ['external stylesheet loads', { csp: { externalStyle: 'load' } }, ['csp.network']],
  ['external image loads', { csp: { externalImage: 'load' } }, ['csp.network']],
  ['data image loads', { csp: { dataImage: 'load' } }, ['csp.network']],
  ['a probe reaches the sentinel', { csp: { reachSentinel: true } }, ['csp.network', 'traffic.final']],
  ['base rebases', { csp: { base: { changed: true } } }, ['csp.document']],
  ['form submits', { formAllowed: true }, ['csp.document']],
  ['data font loads', { csp: { dataFont: { loaded: true, status: 'loaded' } } }, ['csp.fonts']],
  ['external font loads', { csp: { externalFont: { loaded: true } } }, ['csp.fonts']],
  ['no font-src violation', { skipViolations: ['font-src'] }, ['csp.fonts', 'csp.violations']],
  ['no frame-src violation', { skipViolations: ['frame-src'] }, ['csp.violations']],
  ['no script-src violation', { skipViolations: ['script-src'] }, ['csp.violations']],
  ['policy delivered once', { singleDelivery: true }, ['csp.violations']],
  ['no vendored fonts', withFace({ declared: [], faces: [] }), ['fonts.loaded']],
  ['font face fails', withFace({ faces: [{ family: 'Body', status: 'error', weight: '400', style: 'normal' }] }), ['fonts.loaded']],
  ['font face from a data URI', withFace({ declared: [{ family: 'Body', src: 'url(data:font/woff2;base64,AAAA)', weight: '400', style: 'normal' }] }), ['fonts.loaded']],
  ['font face from a local() source', withFace({ declared: [{ family: 'Body', src: 'local(Arial)', weight: '400', style: 'normal' }] }), ['fonts.loaded']],
  ['font face unknown to the document', withFace({ faces: [] }), ['fonts.loaded']],
  ['font set not loaded', withFace({ status: 'loading' }), ['fonts.loaded']],
  ['foreign resource', { resources: ['http://evil.example/x.js'] }, ['traffic.page']],
  ['external socket', { sockets: [{ protocol: 'tcp', local: { ip: '10.0.0.2', port: 5 }, remote: { ip: '8.8.8.8', port: 443 } }] }, ['traffic.page', 'traffic.final']],
  ['driver listens on all interfaces', { listeners: [{ local: { ip: '0.0.0.0', port: 4444 } }] }, ['traffic.final']],
  ['keys not delivered', { dropKeys: true }, ['keys.delivered', 'keys.reload-inert', 'keys.os-level']],
  ['keys untrusted', { untrustedKeys: true }, ['keys.delivered']],
  ['key reloads the page', { reloadKeys: true }, ['keys.reload-inert', 'keys.os-level']],
  ['key acts on the window', { keyResizes: true }, ['keys.delivered']],
  ['zoom off', { zoomOff: true }, ['zoom.keys']],
  ['no zoom violation', { zoomNoViolation: true }, ['zoom.ipc-violation']],
  ['another violation on zoom', { zoomViolationOther: true }, ['zoom.ipc-violation', 'violations.quiet']],
  ['violation repeats on every zoom', { zoomRepeatViolation: true }, ['zoom.ipc-violation', 'violations.quiet']],
  ['navigation guard open', { guard: 'open' }, ['nav.external', 'blob.own-marked', 'blob.unmarked', 'blob.other-origin', 'blob.non-uuid', 'traffic.final', ...DROPS]],
  ['page timer stops after a navigation attempt', { timerStops: true }, ['nav.external', 'blob.own-marked', 'keys.delivered']],
  ['popups allowed', { popup: true }, ['nav.popup']],
  ['marked blob replaces the page', { blobDocument: true }, ['blob.own-marked', 'blob.drop']],
  ['any blob replaces the page', { blobAny: true }, ['blob.own-marked', 'blob.unmarked', 'blob.other-origin', 'blob.non-uuid']],
  ['foreign blob replaces the page', { blobForeign: true }, ['blob.other-origin', 'blob.non-uuid']],
  ['blob URL has an unexpected shape', { blobShapeBroken: true }, ['blob.own-marked', 'blob.unmarked', 'blob.drop']],
  ['a drop navigates', { dragNavigates: true }, DROPS],
  ['a drag originates in the page', { inPageDrag: true }, DROPS],
  ['no trusted dragover', { noDragOver: true }, DROPS],
  ['hover without a drop', { hoverOnly: true }, DROPS],
  ['two drops for one drag', { doubleDrop: true }, DROPS],
  ['untrusted drop', { drop: { trusted: false } }, DROPS],
  ['drop default action cancelled', { drop: { prevented: true } }, DROPS],
  ['wrong drop payload', { drop: { uri: 'about:blank' } }, DROPS],
  ['source failure despite delivery', { dropError: true }, DROPS],
  ['typed state cleared by a drop', { clearOnDrop: true }, DROPS],
  ['timer stops at drop after ticking during the drag', { stopAtDrop: true }, DROPS],
  ['a drop saves a file', { downloadOnDrop: true }, DROPS],
  ['export has no download hook', { exportNoHook: true }, ['export.download', 'export.no-overwrite']],
  ['export overwrites', { exportOverwrite: true }, ['export.no-overwrite']],
  ['export takes the name from content', { exportNameFromContent: true }, ['export.download']],
  ['export bytes differ', { exportCorrupt: true }, ['export.download']],
  ['export writes outside Downloads', { exportEscapes: true }, ['export.download']],
  ['export accepts any blob', { exportAcceptAll: true }, ['export.rejected-urls']],
  ["the app's export is dead", { selectors: true, exportNoHook: true }, ['app.export-import']],
  ['import mangles the file', { importMangles: true }, ['import.file-input']],
  ['storage lost across a relaunch', { storageLost: true }, ['storage.roundtrip']],
  ['no data folder', { noDataFolder: true }, ['storage.location']],
  ['release identifier folder', { releaseFolder: true }, ['storage.location']],
  ['real profile touched', { realProfileTouched: true }, ['storage.location']],
  ['second launch hangs', { secondLaunch: { exited: false, code: null, signal: 'timeout-killed', elapsedMs: 15000 } }, ['instance.second-launch']],
  ['second launch fails', { secondLaunch: { exited: true, code: 1, signal: null, elapsedMs: 40 } }, ['instance.second-launch']],
  ['two main processes', { twoInstances: true }, ['instance.second-launch']],
  ['a kill loses too much', { killLoss: 20 }, ['kill.sigterm', 'kill.sigkill-app', 'kill.sigkill-tree']],
  ['a kill leaves a hole', { killHole: true }, ['kill.sigterm', 'kill.sigkill-app', 'kill.sigkill-tree']],
  ['the store is unreadable after a kill', { killStoreBroken: true }, ['kill.sigterm', 'kill.sigkill-app', 'kill.sigkill-tree']],
  ['write errors before a kill', { writerErrors: 2 }, ['kill.sigterm', 'kill.sigkill-app', 'kill.sigkill-tree']],
];

for (const [name, mutation, expected] of MUTANTS) {
  test(`mutation "${name}" fails ${expected.join(', ')}`, async () => {
    const results = await run(mutation);
    const failed = statuses(results, 'fail');
    for (const id of expected) assert.ok(failed.includes(id), `${id} should fail for "${name}"; failed: ${failed.join(', ') || 'none'}`);
  });
}

test('every check is guarded by at least one mutation that makes it fail', async () => {
  const covered = new Set();
  for (const [, mutation, expected] of MUTANTS) {
    const results = await run(mutation);
    for (const id of expected) if (results[id].status === 'fail') covered.add(id);
  }
  assert.deepEqual(checks.map((check) => check.id).filter((id) => !covered.has(id)), []);
});

test('check ids are unique and every check has a title', () => {
  const ids = checks.map((check) => check.id);
  assert.equal(new Set(ids).size, ids.length);
  for (const check of checks) assert.ok(check.title.length > 10, check.id);
});
