// node --test app/scripts/desktop-alpine/matrix/  (#308)
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync, linkSync, unlinkSync, rmdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { describe, test } from 'node:test';
import { awaitExport, look, PUBLIC_NAME } from './export-check.mjs';

const DIR = '/home/u/Downloads';
const STAGE = '.practice-export-0123456789abcdef';
const PUBLIC = 'practice-attempt-20261217-101500.json';
const PAYLOAD = '{"matrix":"0b9a4f3e-5c1d-4e2a-9f10-7a6b8c9d0e1f"}';
const enoent = (file) => Object.assign(new Error(`ENOENT: no such file or directory, lstat '${file}'`), { code: 'ENOENT' });

/**
 * A Downloads folder that changes as it is read. `steps` are snapshots, `{ name: bytes | 'dir' }`; each
 * readdirSync moves to the next one. With `vanish`, a staging directory listed by readdirSync is already
 * gone when it is looked at, which is what the shell's cleanup does to a reader that lists and then stats.
 */
function fakeFs(steps, { vanish = false, links = {} } = {}) {
  let index = -1;
  const current = () => steps[Math.max(0, Math.min(index, steps.length - 1))];
  const entry = (file) => {
    const name = path.basename(file);
    if (vanish && name.startsWith('.practice-export-')) throw enoent(file);
    const value = current()[name];
    if (value === undefined) throw enoent(file);
    return { name, value };
  };
  return {
    readdirSync(dir) { assert.equal(dir, DIR); index += 1; return Object.keys(current()); },
    lstatSync(file) {
      const { name, value } = entry(file);
      return { isDirectory: () => value === 'dir', isFile: () => value !== 'dir', nlink: links[name] ?? 1 };
    },
    statSync(file) { return this.lstatSync(file); },
    readFileSync(file, encoding) {
      const { value } = entry(file);
      if (value === 'dir') throw Object.assign(new Error('EISDIR'), { code: 'EISDIR' });
      return encoding ? Buffer.from(value).toString(encoding) : Buffer.from(value);
    },
  };
}

function clock() {
  let t = 0;
  return { now: () => t, sleep: async (ms) => { t += ms; } };
}

const run = (fs, options = {}) => awaitExport({ dir: DIR, before: [], payload: PAYLOAD, fs, ...clock(), ...options });

test('a staging directory that vanishes while Downloads is read is not a miss', async () => {
  // The listing still names the staging directory; the stat finds it gone.
  const fs = fakeFs([{}, { [STAGE]: 'dir' }, { [STAGE]: 'dir', [PUBLIC]: PAYLOAD }, { [PUBLIC]: PAYLOAD }], { vanish: true });
  const result = await run(fs);
  assert.equal(result.pass, true, JSON.stringify(result.detail));
  assert.deepEqual(result.detail.problems, []);
});

test('the probe matcher of ea29d1a fails on the same folder: the cause of the #308 misses', async () => {
  // Verbatim logic of probe.mjs at ea29d1a: one ENOENT from statSync rejects waitFor, and `.catch(() => null)`
  // turned it into "no file with the exported bytes" although the right file was there.
  const fs = fakeFs([{ [STAGE]: 'dir', [PUBLIC]: PAYLOAD }], { vanish: true });
  const before = [];
  const fresh = () => fs.readdirSync(DIR).filter((name) => !before.includes(name) && fs.statSync(path.join(DIR, name)).isFile());
  assert.throws(() => fresh().filter((name) => fs.readFileSync(path.join(DIR, name), 'utf8') === PAYLOAD), { code: 'ENOENT' });
  assert.deepEqual(look(DIR, before, fs).map((e) => e.name), [PUBLIC]);
});

test('a public name ever read with other bytes fails, even if the right bytes follow', async () => {
  const partial = PAYLOAD.slice(0, 20);
  const fs = fakeFs([{ [PUBLIC]: partial }, { [PUBLIC]: PAYLOAD }]);
  const result = await run(fs);
  assert.equal(result.pass, false);
  assert.match(result.detail.problems.join('\n'), /was read with other bytes/);
  assert.equal(result.detail.wrongReads[0], `${PUBLIC}: ${JSON.stringify(partial)}`);
});

test('a stale or foreign export of the right size fails', async () => {
  const stale = '{"matrix":"ffffffff-5c1d-4e2a-9f10-7a6b8c9d0e1f"}';
  assert.equal(stale.length, PAYLOAD.length);
  const result = await run(fakeFs([{ [PUBLIC]: stale }]), { timeoutMs: 500 });
  assert.equal(result.pass, false);
  assert.match(result.detail.problems.join('\n'), /no file with the exported bytes/);
  assert.match(result.detail.problems.join('\n'), /unexpected file practice-attempt-20261217-101500\.json/);
});

test('two copies, an extra link or a leftover staging directory fail', async () => {
  const second = 'practice-attempt-20261217-101500-2.json';
  const twice = await run(fakeFs([{ [PUBLIC]: PAYLOAD, [second]: PAYLOAD }]));
  assert.equal(twice.pass, false);
  assert.match(twice.detail.problems.join('\n'), /2 files with the exported bytes/);

  const linked = await run(fakeFs([{ [PUBLIC]: PAYLOAD }], { links: { [PUBLIC]: 2 } }));
  assert.equal(linked.pass, false);
  assert.match(linked.detail.problems.join('\n'), /has 2 links/);

  const left = await run(fakeFs([{ [STAGE]: 'dir', [PUBLIC]: PAYLOAD }]));
  assert.equal(left.pass, false);
  assert.match(left.detail.problems.join('\n'), /left behind: \.practice-export-0123456789abcdef\//);
});

test('files that were there before the export are ignored', async () => {
  const old = 'practice-attempt-20261216-090000.json';
  const fs = fakeFs([{ [old]: 'old' }, { [old]: 'old', [PUBLIC]: PAYLOAD }]);
  const result = await awaitExport({ dir: DIR, before: [old], payload: PAYLOAD, fs, ...clock() });
  assert.equal(result.pass, true, JSON.stringify(result.detail));
});

test('no export at all fails after the timeout', async () => {
  const result = await run(fakeFs([{}]), { timeoutMs: 1000 });
  assert.equal(result.pass, false);
  assert.match(result.detail.problems[0], /no file with the exported bytes within 1000 ms/);
});

test('public names are exactly the ones the shell creates', () => {
  for (const name of [PUBLIC, 'practice-attempt-20261217-101500-2.json']) assert.match(name, PUBLIC_NAME);
  for (const name of ['practice-attempt.json', 'ignored-name.json', 'practice-attempt-20261217-101500.json.part', '.practice-attempt-20261217-101500.json']) {
    assert.doesNotMatch(name, PUBLIC_NAME);
  }
});

test('on a real folder, the shell sequence of stage, link and cleanup passes while it is being watched', async () => {
  // The same steps as export.rs: exclusive staging directory, write, hard link to the public name, then
  // remove the staging name and directory. Run them between polls, many times.
  const root = mkdtempSync(path.join(tmpdir(), 'apcy-export-check-'));
  try {
    for (let i = 0; i < 50; i += 1) {
      const dir = path.join(root, String(i));
      mkdirSync(dir);
      const stage = path.join(dir, STAGE);
      let step = 0;
      const steps = [
        () => mkdirSync(stage),
        () => writeFileSync(path.join(stage, 'attempt.json'), PAYLOAD),
        () => linkSync(path.join(stage, 'attempt.json'), path.join(dir, PUBLIC)),
        () => unlinkSync(path.join(stage, 'attempt.json')),
        () => rmdirSync(stage),
      ];
      let t = 0;
      const result = await awaitExport({ dir, before: [], payload: PAYLOAD, stepMs: 1,
        now: () => t, sleep: async (ms) => { t += ms; if (step < steps.length) steps[step++](); } });
      assert.equal(result.pass, true, JSON.stringify(result.detail));
    }
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});

describe('a change that lands after the export has settled still fails it (#308)', { concurrency: true }, () => {
  // On a real folder and the real clock: the export is already complete when the check starts, and the
  // change comes about 80 ms later, after the staging directory has gone. The check must keep polling
  // for its whole two-second settling interval and judge the folder as it is at the end.
  const STALE = '{"matrix":"ffffffff-5c1d-4e2a-9f10-7a6b8c9d0e1f"}';
  const cases = {
    'a stale overwrite of the public name': (dir) => writeFileSync(path.join(dir, PUBLIC), STALE),
    'a duplicate with the same bytes': (dir) => writeFileSync(path.join(dir, 'practice-attempt-20261217-101500-2.json'), PAYLOAD),
    'an extra hard link to the public file': (dir) => linkSync(path.join(dir, PUBLIC), path.join(dir, '..', `${path.basename(dir)}-link`)),
    'a staging folder': (dir) => mkdirSync(path.join(dir, STAGE)),
  };
  const expected = {
    'a stale overwrite of the public name': /practice-attempt-20261217-101500\.json was read with other bytes/,
    'a duplicate with the same bytes': /2 files with the exported bytes/,
    'an extra hard link to the public file': /has 2 links/,
    'a staging folder': /left behind: \.practice-export-0123456789abcdef\//,
  };
  for (const [name, change] of Object.entries(cases)) {
    test(name, async () => {
      const root = mkdtempSync(path.join(tmpdir(), 'apcy-export-late-'));
      const dir = path.join(root, 'Downloads');
      mkdirSync(dir);
      try {
        writeFileSync(path.join(dir, PUBLIC), PAYLOAD);
        const timer = setTimeout(() => change(dir), 80);
        const started = Date.now();
        const result = await awaitExport({ dir, before: [], payload: PAYLOAD });
        clearTimeout(timer);
        assert.ok(Date.now() - started >= 2000, 'the check polls for the whole settling interval');
        assert.equal(result.pass, false, `${name} passed: ${JSON.stringify(result.detail)}`);
        assert.match(result.detail.problems.join('\n'), expected[name]);
      } finally {
        rmSync(root, { recursive: true, force: true });
      }
    });
  }

  test('without a change the same export passes after the interval', async () => {
    const root = mkdtempSync(path.join(tmpdir(), 'apcy-export-late-'));
    try {
      writeFileSync(path.join(root, PUBLIC), PAYLOAD);
      const result = await awaitExport({ dir: root, before: [], payload: PAYLOAD });
      assert.equal(result.pass, true, JSON.stringify(result.detail));
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });
});
