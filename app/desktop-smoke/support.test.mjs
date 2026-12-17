// Tests of the smoke's own helpers: /proc parsing, the isolated profile, the PNG
// reader, the check kit and the in-page probes. Run with `node --test desktop-smoke/`.

import assert from 'node:assert/strict';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, renameSync, rmSync, statSync, symlinkSync, writeFileSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { deflateSync } from 'node:zlib';

import { Assertions, Gap, formatResults, runChecks, summarise } from './kit.mjs';
import { contentStats, decodePng } from './png.mjs';
import * as probes from './probes.mjs';
import { DEV_IDENTIFIER, RELEASE_IDENTIFIER, appFoldersIn, assertIsolated, createProfile, createSharedProfile, isInside } from './profile.mjs';
import { windowsAppPid, windowsKillArgs } from './driver.mjs';
import { createHarness, trackDownloads } from './harness.mjs';
import { TOKEN_VAR, decodeAddress, externalSockets, isLoopbackAddress, listeningSockets, parseNetTable, processesWithToken } from './procfs.mjs';

const scratch = (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'apcy-smoke-test-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return dir;
};

// -- procfs -----------------------------------------------------------------------------------------

test('addresses in /proc/net are decoded, IPv4 and IPv6', () => {
  assert.deepEqual(decodeAddress('0100007F:1F90'), { ip: '127.0.0.1', port: 8080, v6: false });
  assert.deepEqual(decodeAddress('0A00A8C0:01BB'), { ip: '192.168.0.10', port: 443, v6: false });
  const loopback6 = decodeAddress('00000000000000000000000001000000:0050');
  assert.equal(loopback6.ip, '0:0:0:0:0:0:0:1');
  assert.equal(isLoopbackAddress(loopback6), true);
  const mapped = decodeAddress('0000000000000000FFFF00000100007F:0050');
  assert.equal(isLoopbackAddress(mapped), true);
  const global6 = decodeAddress('B80D0120000000000000000001000000:01BB');
  assert.equal(global6.ip, '2001:db8:0:0:0:0:0:1');
  assert.equal(isLoopbackAddress(global6), false);
  assert.equal(isLoopbackAddress(decodeAddress('0100007F:1')), true);
  assert.equal(isLoopbackAddress(decodeAddress('00000000:1')), false, 'the unspecified address is not loopback');
  assert.equal(isLoopbackAddress(decodeAddress('08080808:1')), false);
});

const TCP_HEADER = '  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode\n';
const tcpLine = (index, local, remote, state, inode) => `   ${index}: ${local} ${remote} ${state} 00000000:00000000 00:00000000 00000000  1000        0 ${inode} 1 0000000000000000 100 0 0 10 0\n`;

/** A fake /proc with one process holding sockets. */
function fakeProc(t, { sockets, token = 'tok', environ }) {
  const proc = scratch(t);
  mkdirSync(join(proc, 'net'));
  writeFileSync(join(proc, 'net', 'tcp'), TCP_HEADER + sockets.map((row, index) => tcpLine(index, row.local, row.remote, row.state, row.inode)).join(''));
  writeFileSync(join(proc, 'net', 'tcp6'), TCP_HEADER);
  writeFileSync(join(proc, 'net', 'udp'), TCP_HEADER);
  writeFileSync(join(proc, 'net', 'udp6'), TCP_HEADER);
  mkdirSync(join(proc, '4242', 'fd'), { recursive: true });
  writeFileSync(join(proc, '4242', 'environ'), environ ?? `PATH=/bin\0${TOKEN_VAR}=${token}\0`);
  writeFileSync(join(proc, '4242', 'stat'), '4242 (Web Process (x)) S 4000 4242 4242 0 -1 0 0 0 0 0 0 0 0 0 20 0 1 0 1 1 1 0\n');
  writeFileSync(join(proc, '4242', 'cmdline'), '/usr/bin/app\0--flag\0');
  symlinkSync('/usr/bin/app', join(proc, '4242', 'exe'));
  mkdirSync(join(proc, '99', 'fd'), { recursive: true });
  writeFileSync(join(proc, '99', 'environ'), 'PATH=/bin\0');
  writeFileSync(join(proc, '99', 'stat'), '99 (other) S 1 99 99 0 -1 0 0 0 0 0 0 0 0 0 20 0 1 0 1 1 1 0\n');
  return proc;
}

test('processes are found by their environment token, with parent and name parsed', (t) => {
  const proc = fakeProc(t, { sockets: [] });
  const found = processesWithToken('tok', proc);
  assert.equal(found.length, 1);
  assert.equal(found[0].pid, 4242);
  assert.equal(found[0].ppid, 4000);
  assert.equal(found[0].comm, 'Web Process (x)');
  assert.deepEqual(found[0].cmdline, ['/usr/bin/app', '--flag']);
  assert.deepEqual(processesWithToken('other', proc), []);
  // A token that is only a prefix of another run's token is not a match.
  assert.deepEqual(processesWithToken('to', proc), []);
});

test('sockets of the token holder: loopback is fine, a remote peer is reported', (t) => {
  const rows = [
    { local: '0100007F:C350', remote: '0100007F:1F90', state: '01', inode: '501' },
    { local: '0100007F:1F90', remote: '00000000:0000', state: '0A', inode: '502' },
    { local: '0A00A8C0:C351', remote: '08080808:01BB', state: '01', inode: '503' },
    { local: '00000000:0016', remote: '00000000:0000', state: '0A', inode: '504' },
    { local: '0A00A8C0:C352', remote: '01010101:0035', state: '01', inode: '999' },
  ];
  const proc = fakeProc(t, { sockets: rows });
  for (const inode of ['501', '502', '503', '504']) symlinkSync(`socket:[${inode}]`, join(proc, '4242', 'fd', inode));
  const external = externalSockets([4242], proc).map((row) => `${row.local.ip}:${row.local.port}>${row.remote.ip}:${row.remote.port} ${row.state}`);
  // 501 and 502 are loopback; 503 is a remote connection; 504 listens on 0.0.0.0 (all interfaces); 999 is not ours.
  assert.deepEqual(external, ['192.168.0.10:50001>8.8.8.8:443 ESTABLISHED', '0.0.0.0:22>0.0.0.0:0 LISTEN']);
  assert.equal(listeningSockets([4242], proc).length, 2);
  assert.deepEqual(externalSockets([], proc), []);
});

test('a net table with a malformed line is read without throwing', () => {
  assert.deepEqual(parseNetTable(`${TCP_HEADER}garbage\n`, 'tcp'), []);
});

// -- profile ----------------------------------------------------------------------------------------

test('the profile is temporary, redirected and named for the development identifier', (t) => {
  const profile = createProfile({ identifier: DEV_IDENTIFIER, token: 'tok-1', platform: 'linux' });
  t.after(() => profile.cleanup());
  assertIsolated(profile);
  assert.ok(isInside(tmpdir(), profile.root));
  assert.equal(profile.env.HOME, profile.home);
  assert.equal(profile.env.XDG_DATA_HOME, profile.data);
  assert.equal(profile.env.XDG_CONFIG_HOME, profile.config);
  assert.equal(profile.env.XDG_CACHE_HOME, profile.cache);
  assert.equal(profile.env.XDG_RUNTIME_DIR, profile.runtime);
  assert.equal(profile.env[TOKEN_VAR], 'tok-1');
  assert.equal(profile.env.GDK_BACKEND, 'x11');
  assert.equal(statSync(profile.runtime).mode & 0o777, 0o700);
  assert.equal(profile.dataFolder, join(profile.data, DEV_IDENTIFIER));
  assert.equal(profile.localStorageFile, join(profile.dataFolder, 'localstorage', 'tauri_localhost_0.localstorage'));
  assert.match(readFileSync(join(profile.config, 'user-dirs.dirs'), 'utf8'), /XDG_DOWNLOAD_DIR="\$HOME\/Downloads"/);
  assert.equal(statSync(profile.downloads).isDirectory(), true);
  profile.cleanup();
  assert.throws(() => statSync(profile.root));
});

test('the profile refuses the release identifier, other platforms and the real home', (t) => {
  assert.throws(() => createProfile({ identifier: RELEASE_IDENTIFIER, token: 'x', platform: 'linux' }), /development build/);
  assert.throws(() => createProfile({ identifier: 'dev.other.app', token: 'x', platform: 'linux' }), /development build/);
  assert.throws(() => createProfile({ identifier: DEV_IDENTIFIER, token: 'x', platform: 'win32' }), /XDG/);
  const profile = createProfile({ identifier: DEV_IDENTIFIER, token: 'x', platform: 'linux' });
  t.after(() => profile.cleanup());
  assert.throws(() => assertIsolated({ ...profile, home: homedir(), env: { ...profile.env, HOME: homedir() } }), /real home/);
  assert.throws(() => assertIsolated({ ...profile, env: { ...profile.env, XDG_DATA_HOME: '/elsewhere' } }), /XDG_DATA_HOME is not redirected/);
  assert.throws(() => assertIsolated({ ...profile, identifier: RELEASE_IDENTIFIER }), /release identifier/);
  const inHome = scratch(t);
  void inHome;
});

test('a profile base inside the real home (outside the temp folder) is refused', () => {
  const base = join(homedir(), '.apcy-smoke-test-base');
  mkdirSync(base, { recursive: true });
  try {
    assert.throws(() => createProfile({ identifier: DEV_IDENTIFIER, token: 'x', platform: 'linux', base }), /real home/);
  } finally {
    rmSync(base, { recursive: true, force: true });
  }
});

test('app data folders are listed by identifier prefix', (t) => {
  const root = scratch(t);
  for (const name of [RELEASE_IDENTIFIER, DEV_IDENTIFIER, 'dev.apcyprep.practice.beta', 'dev.apcyprepx', 'other']) mkdirSync(join(root, name));
  assert.deepEqual(appFoldersIn(root), [RELEASE_IDENTIFIER, 'dev.apcyprep.practice.beta', DEV_IDENTIFIER].sort());
  assert.deepEqual(appFoldersIn(join(root, 'missing')), []);
});

// -- png --------------------------------------------------------------------------------------------

function crc32(buffer) {
  let crc = ~0;
  for (const byte of buffer) {
    crc ^= byte;
    for (let bit = 0; bit < 8; bit += 1) crc = (crc >>> 1) ^ (0xedb88320 & -(crc & 1));
  }
  return ~crc >>> 0;
}
function chunk(type, data) {
  const head = Buffer.alloc(8);
  head.writeUInt32BE(data.length, 0);
  head.write(type, 4, 'latin1');
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([head.subarray(4), data])));
  return Buffer.concat([head, data, crc]);
}
/** Encode RGBA pixels with a chosen filter per row (0 none, 1 sub, 2 up, 4 paeth is not encoded here). */
function makePng(width, height, pixel, { filter = 0, color = 6 } = {}) {
  const channels = color === 6 ? 4 : 3;
  const stride = width * channels;
  const rows = [];
  let previous = Buffer.alloc(stride);
  for (let y = 0; y < height; y += 1) {
    const row = Buffer.alloc(stride);
    for (let x = 0; x < width; x += 1) {
      const rgba = pixel(x, y);
      for (let c = 0; c < channels; c += 1) row[x * channels + c] = rgba[c];
    }
    const encoded = Buffer.alloc(stride);
    for (let i = 0; i < stride; i += 1) {
      if (filter === 1) encoded[i] = (row[i] - (i >= channels ? row[i - channels] : 0)) & 0xff;
      else if (filter === 2) encoded[i] = (row[i] - previous[i]) & 0xff;
      else encoded[i] = row[i];
    }
    rows.push(Buffer.from([filter]), encoded);
    previous = row;
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  ihdr[9] = color;
  return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(Buffer.concat(rows))), chunk('IEND', Buffer.alloc(0))]);
}

test('a blank window has one colour; a rendered page has many and a foreground', () => {
  const blank = contentStats(decodePng(makePng(40, 30, () => [255, 255, 255, 255])));
  assert.equal(blank.colours, 1);
  assert.equal(blank.foregroundRatio, 0);
  const page = contentStats(decodePng(makePng(40, 30, (x, y) => (y >= 10 && y < 14 && x > 5 && x < 30 ? [(x * 7) % 256, 20, 40, 255] : [255, 255, 255, 255]))));
  assert.ok(page.colours >= 4, `colours ${page.colours}`);
  assert.ok(page.foregroundRatio > 0.05, `ratio ${page.foregroundRatio}`);
  assert.equal(page.width, 40);
  assert.equal(page.height, 30);
});

test('sub, up and plain filters, and RGB images, decode to the same pixels', () => {
  const pixel = (x, y) => [(x * 13 + y) % 256, (y * 7) % 256, (x * y) % 256, 255];
  const reference = decodePng(makePng(9, 7, pixel, { filter: 0 })).data;
  assert.ok(decodePng(makePng(9, 7, pixel, { filter: 1 })).data.equals(reference));
  assert.ok(decodePng(makePng(9, 7, pixel, { filter: 2 })).data.equals(reference));
  const rgb = decodePng(makePng(9, 7, pixel, { color: 2 }));
  assert.equal(rgb.channels, 3);
  assert.equal(rgb.data[0], pixel(0, 0)[0]);
});

test('files that are not usable PNGs are rejected', () => {
  assert.throws(() => decodePng(Buffer.from('not a png at all, not at all, definitely not')), /not a PNG/);
  assert.throws(() => decodePng(Buffer.alloc(10)), /not a PNG/);
  const good = makePng(4, 4, () => [1, 2, 3, 255]);
  const bad = Buffer.from(good);
  bad[24] = 16; // bit depth 16
  assert.throws(() => decodePng(bad), /unsupported PNG/);
});

// -- kit --------------------------------------------------------------------------------------------

test('soft assertions collect every failure and report the count', () => {
  const a = new Assertions();
  a.ok(true, 'fine');
  a.ok(false, 'first problem');
  a.equal(1, 2, 'numbers');
  a.deepEqual({ x: 1 }, { x: 1 }, 'same');
  a.deepEqual([1], [2], 'lists');
  a.near(10, 12, 1, 'near');
  a.near(10, 11, 1, 'close enough');
  a.match('abc', /x/, 'pattern');
  a.match(7, /7/, 'not a string');
  assert.equal(a.count, 9);
  assert.throws(() => a.done(), (error) => {
    assert.equal(error.name, 'CheckFailed');
    assert.equal(error.failures.length, 6);
    assert.match(error.message, /first problem; numbers: expected 2, got 1; lists: expected \[2\], got \[1\]; near: expected 12 ±1, got 10/);
    return true;
  });
  assert.equal(new Assertions().done(), 0);
});

test('a runner reports pass, fail, gap and skip, and keeps going after a failure', async () => {
  const order = [];
  const checks = [
    { id: 'a.one', title: 'passes', run: async (ctx, a) => (order.push('a.one'), a.ok(true, 'x')) },
    { id: 'a.two', title: 'fails soft', run: async (ctx, a) => (order.push('a.two'), a.ok(false, 'broke')) },
    { id: 'b.one', title: 'throws', run: async () => { order.push('b.one'); throw new TypeError('kaboom'); } },
    { id: 'b.two', title: 'gap', run: async () => { order.push('b.two'); throw new Gap('not built yet'); } },
    { id: 'c.one', title: 'note', run: async () => 'a note' },
  ];
  const results = await runChecks(checks, {}, { only: ['a', 'b', 'c.one'] });
  assert.deepEqual(results.map((r) => [r.id, r.status]), [['a.one', 'pass'], ['a.two', 'fail'], ['b.one', 'fail'], ['b.two', 'gap'], ['c.one', 'pass']]);
  assert.equal(results[1].detail, 'broke');
  assert.match(results[2].detail, /TypeError: kaboom/);
  assert.equal(results[3].detail, 'not built yet');
  assert.equal(results[4].detail, 'a note');
  assert.deepEqual(order, ['a.one', 'a.two', 'b.one', 'b.two']);
  const some = await runChecks(checks, {}, { only: ['b.two'] });
  assert.deepEqual(some.map((r) => r.status), ['skip', 'skip', 'skip', 'gap', 'skip']);
  assert.deepEqual(summarise(results), { pass: 2, fail: 2, gap: 1, skip: 0, total: 5 });
  assert.match(formatResults(results), /2 passed, 2 failed, 1 gaps, 0 skipped$/);
  // `only` matches an id or an id prefix up to a dot, not a bare string prefix.
  const prefix = await runChecks(checks, {}, { only: ['b.o'] });
  assert.ok(prefix.every((r) => r.status === 'skip'));
});

test('a check that starts after the deadline fails instead of running', async () => {
  const results = await runChecks([{ id: 'late', title: 't', run: async () => 'ran' }], {}, { deadline: Date.now() - 1 });
  assert.equal(results[0].status, 'fail');
  assert.match(results[0].detail, /run timeout/);
});

// -- probes -----------------------------------------------------------------------------------------

test('each link records its own click and observes cancellation after dispatch', () => {
  let link;
  const document = {
    getElementById: (id) => link?.id === id ? link : null,
    createElement: () => Object.assign(new EventTarget(), {
      style: {}, target: '', remove: () => { link = null; }, getBoundingClientRect: () => ({}),
    }),
    body: { appendChild: (node) => { link = node; } },
  };
  const run = (probe, arg) => new Function('document', 'arg', `return (${probe})(arg)`)(document, arg);
  const spec = { id: 'test-link', href: 'blob:example#fragment', target: '_blank' };
  run(probes.addLink, spec);
  assert.deepEqual(run(probes.linkClicks, spec.id), []);
  link.addEventListener('click', (event) => event.preventDefault());
  link.dispatchEvent(new Event('click', { cancelable: true }));
  assert.deepEqual(run(probes.linkClicks, spec.id), [{ href: spec.href, target: spec.target, trusted: false, prevented: true }]);
  run(probes.addLink, spec);
  assert.deepEqual(run(probes.linkClicks, spec.id), [], 'no stale clicks on the replacement link');
  assert.equal(run(probes.linkClicks, 'missing'), null);
  assert.equal(run(probes.clickById, 'missing'), false);
});

test('a script exception is distinguishable from a submitted navigation', () => {
  const location = { assign: () => { throw new TypeError('blocked before delivery'); } };
  const navigate = new Function('location', 'how', `return (${probes.scriptNavigate})({ how, url: 'about:blank' })`);
  assert.equal(navigate(location, 'href').threw, null);
  assert.match(navigate(location, 'assign').threw, /blocked before delivery/);
  assert.match(navigate(location, 'unknown').threw, /unknown navigation/);
});

test('the drop recorder reads the payload during dispatch and leaves the default action alone', () => {
  const page = new EventTarget();
  const clock = { ticks: 10 };
  page[Symbol.for('apcy.smoke')] = clock;
  const execute = (probe) => new Function('window', `return (${probe})()`)(page);
  execute(probes.installDropRecorder);
  assert.equal(page.dispatchEvent(new Event('dragover', { cancelable: true })), false);
  const drop = new Event('drop', { cancelable: true });
  drop.dataTransfer = { getData: (type) => type === 'text/uri-list' ? 'blob:example#fragment' : '' };
  assert.equal(page.dispatchEvent(drop), true);
  drop.dataTransfer = null;
  clock.ticks += 1;
  assert.deepEqual(execute(probes.takeDrop), {
    startedHere: false, over: false, ticks: 11,
    drops: [{ trusted: false, prevented: false, uri: 'blob:example#fragment', ticks: 10 }],
  });
  assert.equal(page.dispatchEvent(new Event('dragover', { cancelable: true })), true, 'recorder detached');
  assert.equal(execute(probes.takeDrop), null, 'no stale evidence for another URL');
});

test('every probe is self-contained: it names no other probe and no module binding', () => {
  const names = Object.keys(probes);
  assert.ok(names.length > 20);
  for (const [name, fn] of Object.entries(probes)) {
    const source = fn.toString();
    assert.doesNotThrow(() => new Function(`return (${source})`), `${name} does not parse as an expression`);
    for (const other of names) {
      if (other === name) continue;
      assert.ok(!new RegExp(`(?<![\\w$.])${other}\\s*\\(`).test(source), `${name} calls ${other}, which is not in the page`);
    }
    assert.ok(!/\bimport\b|\brequire\b|\bprocess\./.test(source), `${name} reaches for a Node binding`);
  }
});

test('probes never write an inline style attribute or an inline script in markup they add', () => {
  // The two refusals are exercised on purpose in cspAttempts; no other probe may rely on either.
  for (const [name, fn] of Object.entries(probes)) {
    if (name === 'cspAttempts') continue;
    assert.ok(!/setAttribute\(\s*['"]style['"]/.test(fn.toString()), `${name} sets a style attribute`);
    assert.ok(!/\beval\b|new Function|setTimeout\(\s*['"`]/.test(fn.toString()), `${name} evaluates a string`);
  }
});

// -- the Windows profile (its logic only: nothing here runs a Windows program) ------------------------

test('the shared profile needs consent, the development identifier and an empty data folder', (t) => {
  const localAppData = scratch(t);
  const userProfile = scratch(t);
  const inherit = { LOCALAPPDATA: localAppData, USERPROFILE: userProfile, PATH: 'x' };
  const base = { identifier: DEV_IDENTIFIER, token: 'tok', inherit };
  assert.throws(() => createSharedProfile({ ...base, acknowledged: false }), /--shared-profile/);
  assert.throws(() => createSharedProfile({ ...base, identifier: RELEASE_IDENTIFIER, acknowledged: true }), /development build/);
  assert.throws(() => createSharedProfile({ ...base, inherit: { PATH: 'x' }, acknowledged: true }), /LOCALAPPDATA/);

  const profile = createSharedProfile({ ...base, acknowledged: true });
  assert.equal(profile.shared, true);
  assert.equal(profile.dataFolder, join(localAppData, DEV_IDENTIFIER));
  assert.equal(profile.downloads, join(userProfile, 'Downloads'));
  assert.equal(profile.env[TOKEN_VAR], 'tok');
  assert.equal(profile.env.PATH, 'x');
  assertIsolated(profile);
  assert.throws(() => assertIsolated({ ...profile, dataFolder: join(localAppData, RELEASE_IDENTIFIER) }), /not isolated/);
  profile.cleanup();
  assert.throws(() => statSync(profile.root));

  // Existing data in the development folder is never deleted unless the caller says so.
  mkdirSync(join(localAppData, DEV_IDENTIFIER, 'EBWebView'), { recursive: true });
  writeFileSync(join(localAppData, DEV_IDENTIFIER, 'EBWebView', 'keep'), 'x');
  assert.throws(() => createSharedProfile({ ...base, acknowledged: true }), /already holds data/);
  assert.equal(statSync(join(localAppData, DEV_IDENTIFIER, 'EBWebView', 'keep')).isFile(), true);
  const reset = createSharedProfile({ ...base, acknowledged: true, resetDevData: true });
  assert.throws(() => statSync(join(localAppData, DEV_IDENTIFIER)));
  reset.cleanup();
  // The release identifier's folder is never touched.
  mkdirSync(join(localAppData, RELEASE_IDENTIFIER));
  const again = createSharedProfile({ ...base, acknowledged: true });
  again.cleanup();
  assert.equal(statSync(join(localAppData, RELEASE_IDENTIFIER)).isDirectory(), true);
});

test('Windows tracks only the development app under this driver, even with a same-name release running', () => {
  const dev = 'C:/build/dev/practice-exam.exe';
  const driver = { ProcessId: 100, ParentProcessId: 1, ExecutablePath: 'C:/tools/tauri-driver.exe' };
  const native = { ProcessId: 101, ParentProcessId: 100, ExecutablePath: 'C:/tools/msedgedriver.exe' };
  const app = { ProcessId: 102, ParentProcessId: 101, ExecutablePath: dev };
  const release = { ProcessId: 200, ParentProcessId: 1, ExecutablePath: 'C:/Program Files/Practice Exam/practice-exam.exe' };
  const otherDev = { ProcessId: 201, ParentProcessId: 1, ExecutablePath: dev };
  const rows = [release, otherDev, driver, native, app];
  assert.equal(windowsAppPid(rows, driver.ProcessId, dev.toUpperCase()), app.ProcessId);
  assert.deepEqual(windowsKillArgs(driver.ProcessId), ['/PID', '100', '/T', '/F']);
  assert.throws(() => windowsKillArgs(undefined), /missing driver PID/);
  const withoutApp = rows.slice(0, -1);
  assert.throws(() => windowsAppPid(withoutApp, driver.ProcessId, dev), /found 0/);
  assert.throws(() => windowsAppPid([...withoutApp, { ...release, ParentProcessId: native.ProcessId }], driver.ProcessId, dev), /found 0/);
  assert.throws(() => windowsAppPid([...rows, { ...app, ProcessId: 103 }], driver.ProcessId, dev), /found 2/);
  assert.throws(() => windowsAppPid(rows.filter((row) => row !== native), driver.ProcessId, dev), /found 0/);
});

test('Windows teardown before a session never targets a running release or a new release export', { skip: process.platform !== 'linux' }, async (t) => {
  const root = scratch(t);
  const downloads = join(root, 'Downloads');
  const appPath = join(root, 'practice-exam.exe');
  mkdirSync(downloads);
  writeFileSync(appPath, 'development binary');
  // Simulate the shared Windows profile and process tools without running taskkill.
  writeFileSync(join(root, 'tasklist'), `#!/bin/sh
echo '"practice-exam.exe","200"'
`, { mode: 0o755 });
  const calls = join(root, 'taskkill.log');
  writeFileSync(join(root, 'taskkill'), `#!/bin/sh
echo "$@" >> "$USERPROFILE/taskkill.log"
`, { mode: 0o755 });
  t.mock.property(process, 'env', { ...process.env, LOCALAPPDATA: root, USERPROFILE: root, PATH: root });
  t.mock.property(process, 'platform', 'win32');
  const harness = await createHarness({ appPath, sharedProfile: true, token: 'test' });
  const release = join(downloads, 'practice-attempt-20261217-110000.json');
  writeFileSync(release, 'release export');
  const report = await harness.stop();
  assert.deepEqual(report.leftovers, []);
  assert.equal(existsSync(calls), false);
  assert.equal(readFileSync(release, 'utf8'), 'release export');
});

test('shared Downloads reports verified names and leaves every file untouched', (t) => {
  const dir = scratch(t);
  const file = (index) => `practice-attempt-20261217-10000${index}.json`;
  const save = (index, text) => writeFileSync(join(dir, file(index)), text);
  save(0, 'earlier release export');
  const downloads = trackDownloads(dir);
  const text = JSON.stringify({ synthetic: true, smokeId: downloads.smokeId });
  save(1, text);
  save(2, JSON.stringify({ synthetic: true, smokeId: 'another run' }));
  assert.equal(downloads.verifyExport(file(0), text), false);
  assert.equal(downloads.verifyExport(file(1), text), true);
  assert.equal(downloads.verifyExport(file(2), text), false);
  assert.equal(downloads.verifyExport(file(2), readFileSync(join(dir, file(2)), 'utf8')), false);
  save(3, text); // Even an exact copy is not ours unless explicitly verified.
  save(4, 'unrelated release export');
  assert.deepEqual(downloads.verifiedNames(), [file(1)]);
  assert.equal(readFileSync(join(dir, file(1)), 'utf8'), text);
  assert.equal(readFileSync(join(dir, file(0)), 'utf8'), 'earlier release export');
  assert.deepEqual(downloads.list().map((item) => item.name), [file(1), file(2), file(3), file(4)]);
});

test('shared Downloads reporting leaves modified or replaced exports alone, even a replacement with identical bytes', (t) => {
  const dir = scratch(t);
  const downloads = trackDownloads(dir);
  const text = JSON.stringify({ smokeId: downloads.smokeId });
  const names = [1, 2, 3].map((i) => `practice-attempt-20261217-11000${i}.json`);
  const [modified, replaced, missing] = names.map((name) => join(dir, name));
  for (const name of names) {
    writeFileSync(join(dir, name), text);
    assert.equal(downloads.verifyExport(name, text), true);
  }
  writeFileSync(modified, 'x'.repeat(text.length));
  renameSync(replaced, join(dir, 'moved.json'));
  writeFileSync(replaced, text);
  rmSync(missing);
  assert.equal(downloads.verifyExport(names[1], text), false);
  assert.deepEqual(downloads.verifiedNames(), names);
  assert.equal(readFileSync(modified, 'utf8'), 'x'.repeat(text.length));
  assert.equal(readFileSync(replaced, 'utf8'), text);
  assert.equal(readFileSync(join(dir, 'moved.json'), 'utf8'), text);
});
