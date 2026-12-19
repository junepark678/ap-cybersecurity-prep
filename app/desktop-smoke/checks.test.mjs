// Every check, against a stand-in app: the unmodified Linux stand-in passes them all,
// and each mutation of it must make the check that guards that property
// fail. Together the mutations cover every check, so no assertion is untested in the negative.
// Run with `node --test desktop-smoke/`.

import assert from 'node:assert/strict';
import { test } from 'node:test';

import { checks } from './checks.mjs';
import { makeFake, SENTINEL } from './fake-app.mjs';
import { runChecks } from './kit.mjs';

const ROUNDTRIP = 'app.export-import';
const DROPS = ['nav.drop', 'blob.drop'];

async function run(mutation) {
  const ctx = makeFake(mutation);
  const results = await runChecks(checks, ctx);
  return Object.fromEntries(results.map((result) => [result.id, result]));
}

const statuses = (results, status) => Object.values(results).filter((result) => result.status === status).map((result) => result.id);
const BAD_FACE = { status: 'loaded', declared: [{ family: 'Body', src: 'url(fonts/body.woff2)', weight: '400', style: 'normal' }], faces: [{ family: 'Body', status: 'loaded', weight: '400', style: 'normal' }], sources: [], bodyFamily: 'Body' };
const withFace = (patch) => ({ fonts: { ...BAD_FACE, ...patch } });

test('the unmodified Linux stand-in passes every check without gaps', async () => {
  const results = await run({});
  assert.deepEqual(statuses(results, 'fail'), [], JSON.stringify(Object.values(results).filter((r) => r.status === 'fail'), null, 1));
  assert.deepEqual(statuses(results, 'gap'), []);
  assert.equal(Object.keys(results).length, checks.length);
  for (const id of ['csp.violations', 'zoom.ipc-violation', 'kill.sigkill-tree', 'blob.own-marked', 'export.no-overwrite']) assert.equal(results[id].status, 'pass', id);
});

test('without an OS-key tool only the OS-key check is a gap', async () => {
  const results = await run({ ...withFace({}), noOsKeys: true });
  assert.deepEqual(statuses(results, 'fail'), []);
  assert.deepEqual(statuses(results, 'gap'), ['keys.os-level']);
  assert.equal(results['fonts.loaded'].status, 'pass');
  assert.equal(results[ROUNDTRIP].status, 'pass');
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

test('Windows leaves external drops and the isolated Home roundtrip manual', async () => {
  const ctx = makeFake();
  ctx.platform = 'win32';
  const manual = [...DROPS, ROUNDTRIP];
  const results = await selected(ctx, manual);
  assert.deepEqual(results.filter((result) => result.status === 'gap').map((result) => result.id), manual);
  assert.deepEqual(ctx.fake.droppedUrls, []);
  assert.equal(ctx.fake.downloads.size, 0);
  assert.equal(ctx.fake.storage.size, 0);
  assert.equal(ctx.fake.launch, 1);
});

test('the Home roundtrip runs alone, through a fresh launch with the original removed', async () => {
  const ctx = makeFake();
  const [result] = await selected(ctx, [ROUNDTRIP]);
  assert.equal(result.status, 'pass', result.detail);
  assert.equal(ctx.fake.launch, 2);
  assert.equal(ctx.fake.downloads.size, 1);
  const [filename] = ctx.fake.downloads.keys();
  assert.ok(ctx.notes[0].includes(filename));
  assert.match(ctx.notes[0], /fx-mini attempt [a-f0-9]{32}, revision 4, deleted, reimported and resumed/);
});

test('a missing Home input or a no-op upload fails even on a live page', async () => {
  const input = '.Home input.Home__file[type="file"]';
  for (const missing of [true, false]) {
    const ctx = makeFake({ missingControl: missing ? input : undefined });
    const send = ctx.drive.sendKeysTo;
    ctx.drive.sendKeysTo = async (selector, text) => {
      if (selector !== input) await send(selector, text);
    };
    const [result] = await selected(ctx, [ROUNDTRIP]);
    assert.equal(result.status, 'fail');
    assert.match(result.detail, missing ? /timed out.*Home__file/ : /timed out.*home-outcome/);
    assert.equal(ctx.fake.alive, true);
  }
});

// Change one observation at a time, even when the other evidence still looks right.
const changeJson = (source, edit) => (_, state) => {
  const [key, text] = state[source].entries().next().value;
  const value = JSON.parse(text);
  edit(value);
  state[source].set(key, JSON.stringify(value));
};
const record = (edit) => changeJson('storage', edit);
const file = (edit) => changeJson('downloads', edit);
const strayRow = (ui) => ui.rows.push({ id: 'old' });
const strayRecord = (_, state) => state.storage.set('apcy:v1:attempt:old', '{}');
const extraFile = (_, state) => state.downloads.set('extra.json', '{}');
const wrongDialog = (ui) => { ui.dialog[1] = 'Another attempt'; };
const wrongName = (ui) => { ui.rows[0].student = 'Other'; };
const wrongNotice = (ui) => { ui.notice = 'Refused'; };
for (const [name, stage, change, reason] of [
  ['existing Home row', 'initial', strayRow, /Home starts empty/],
  ['hidden existing record', 'initial', strayRecord, /no pre-existing attempts/],
  ['unselected choice', 'entered', ui => { ui.work.selected = []; }, /work entered/],
  ['no review mark', 'entered', ui => { ui.work.marked = 'false'; }, /work entered/],
  ['empty ID', 'exited', ui => { ui.rows[0].id = ''; }, /new attempt ID/],
  ['wrong student', 'exited', wrongName, /one Home row/],
  ['missing original record ID', 'exited', record(r => { delete r.recordId; }), /original storage record ID/],
  ['missing revision', 'exited', record(r => { delete r.revision; }), /saved revision/],
  ['different stored ID', 'exited', record(r => { r.snapshot.attempt.id = 'other'; }), /saved identity/],
  ['different stored exam', 'exited', record(r => { r.snapshot.attempt.examId = 'fx-full'; }), /saved identity/],
  ['wrong saved answer', 'exited', record(r => { r.snapshot.attempt.questions[1].selected = 'C'; }), /saved answer and mark/],
  ['lost saved mark', 'exited', record(r => { r.snapshot.attempt.questions[1].marked = false; }), /saved answer and mark/],
  ['wrong export target', 'export', wrongDialog, /export confirmation/],
  ['early download', 'export', extraFile, /no download before confirmation/],
  ['two downloads', 'downloaded', extraFile, /files saved by the confirmed export/],
  ['malformed JSON', 'downloaded', (_, s) => s.downloads.set(s.downloads.keys().next().value, '{'), /SyntaxError/],
  ['wrong format', 'downloaded', file(f => { f.format = 'other'; }), /attempt envelope/],
  ['wrong version', 'downloaded', file(f => { f.version++; }), /attempt envelope/],
  ['wrong revision', 'downloaded', file(f => { f.revision++; }), /attempt envelope/],
  ['wrong exam', 'downloaded', file(f => { f.examId = 'fx-full'; }), /attempt envelope/],
  ['wrong exam hash', 'downloaded', file(f => { f.examHash = '0'.repeat(64); }), /attempt envelope/],
  ['wrong exported ID', 'downloaded', file(f => { f.snapshot.attempt.id = 'other'; }), /attempt envelope/],
  ['wrong exported student', 'downloaded', file(f => { f.snapshot.attempt.studentName = 'Other'; }), /attempt envelope/],
  ['lost exported answer', 'downloaded', file(f => { f.snapshot.attempt.questions[1].selected = null; }), /attempt envelope/],
  ['lost exported mark', 'downloaded', file(f => { f.snapshot.attempt.questions[1].marked = false; }), /attempt envelope/],
  ['wrong delete target', 'delete', wrongDialog, /delete confirmation/],
  ['failed deletion', 'deleted', wrongNotice, /Home reports deletion/],
  ['row remains', 'deleted', strayRow, /Home removed/],
  ['record remains', 'deleted', strayRecord, /deletion removed/],
  ['row returns', 'reopened', strayRow, /empty after relaunch/],
  ['record returns', 'reopened', strayRecord, /empty before import/],
  ['import refused', 'imported', wrongNotice, /Home reports a saved import/],
  ['wrong imported name', 'imported', wrongName, /Home restored/],
  ['wrong displayed ID', 'imported', ui => { ui.rows[0].displayedId = 'other'; }, /Home restored/],
  ['duplicate imported row', 'imported', strayRow, /Home restored/],
  ['extra record', 'imported', strayRecord, /only the exported attempt/],
  ['no saved record', 'imported', (_, s) => s.storage.clear(), /only the exported attempt/],
  ['missing imported record ID', 'imported', record(r => { delete r.recordId; }), /imported storage record ID/],
  ['reused record', 'imported', record(r => { r.recordId = '1'.repeat(32); }), /new storage record/],
  ['changed revision', 'imported', record(r => { r.revision++; }), /restored revision/],
  ['wrong restored ID', 'imported', record(r => { r.snapshot.attempt.id = 'other'; }), /restored snapshot/],
  ['changed work', 'imported', record(r => { r.snapshot.attempt.questions[1].selected = 'A'; }), /restored snapshot/],
  ['wrong resumed student', 'resumed', ui => { ui.work.student = 'Other'; }, /Resume shows/],
  ['lost resumed answer', 'resumed', ui => { ui.work.selected = []; }, /Resume shows/],
  ['lost resumed mark', 'resumed', ui => { ui.work.marked = 'false'; }, /Resume shows/],
  ['page replaced', 'imported', (_, s) => { s.alive = false; }, /page survives/],
  ['page reloaded', 'imported', (_, s) => { s.token = 'other'; }, /page survives/],
]) {
  test(`Home roundtrip detects ${name} at ${stage}`, async () => {
    const ctx = makeFake({ sitting: (at, ui, state) => { if (at === stage) change(ui, state); } });
    const [result] = await selected(ctx, [ROUNDTRIP]);
    assert.equal(result.status, 'fail');
    assert.match(result.detail, reason);
    assert.deepEqual(ctx.notes, []);
  });
}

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
  ['export has no download hook', { exportNoHook: true }, ['export.download', 'export.no-overwrite', ROUNDTRIP]],
  ['export overwrites', { exportOverwrite: true }, ['export.no-overwrite']],
  ['export takes the name from content', { exportNameFromContent: true }, ['export.download', ROUNDTRIP]],
  ['export bytes differ', { exportCorrupt: true }, ['export.download']],
  ['export writes outside Downloads', { exportEscapes: true }, ['export.download']],
  ['export accepts any blob', { exportAcceptAll: true }, ['export.rejected-urls']],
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
