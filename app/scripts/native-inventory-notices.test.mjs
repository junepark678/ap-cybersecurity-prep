// Rust notices before bundling: provenance of reviewed notice files, per-target blocking, the pre-bundle command and
// its agreement with the post-bundle inventory. Uses synthetic metadata and an injected fetch; no network.

import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { buildInventory, buildRustNotices } from './native-inventory.mjs';
import { run } from './native-inventory-rust-notices.mjs';
import { parsePolicy } from './native-inventory-policy.mjs';
import { packageIdentity, rawUrl, verifyUpstream } from './native-inventory-upstream.mjs';

const REGISTRY = 'registry+https://github.com/rust-lang/crates.io-index';
const hash = value => createHash('sha256').update(value).digest('hex');
const COMMIT = 'b'.repeat(40);
const MIT = 'MIT License\n\nCopyright (c) 2026 Someone\n';
const REPO = 'https://github.com/someone/bare';

const basePolicy = (extra = {}) => ({
  schema: 1,
  permissive: ['MIT', 'BSD-3-Clause', 'Apache-2.0'], extended: ['MPL-2.0', 'Unicode-3.0', 'Zlib'], copyleft: ['MPL-2.0'],
  libraries: [], exceptions: {}, registries: [REGISTRY], crates: [], components: [], osProvided: [], installDifferences: [],
  ...extra,
});

async function workspace(t) {
  const dir = await mkdtemp(path.join(os.tmpdir(), 'native inventory notices-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const at = (...parts) => path.join(dir, ...parts);
  const put = async (name, content) => {
    await mkdir(path.dirname(at(name)), { recursive: true });
    await writeFile(at(name), content);
    return at(name);
  };
  return { at, put };
}

// One metadata document per target. crates: [{ name, license, repository, files, kinds }]; every crate is a
// runtime dependency of the shell on every target it is listed for.
async function graph(t, perTarget) {
  const { at, put } = await workspace(t);
  const seen = new Map();
  let lock = '';
  const documents = [];
  for (const crates of perTarget) {
    const packages = [{
      name: 'shell', version: '0.1.0', id: 'path+file:///ws#shell@0.1.0', license: null, source: null, repository: null,
      manifest_path: at('ws', 'Cargo.toml'), targets: [{ kind: ['bin'], name: 'shell' }],
    }];
    for (const spec of crates) {
      const id = REGISTRY + '#' + spec.name + '@1.0.0';
      const dir = 'crates/' + spec.name;
      if (!seen.has(id)) {
        seen.set(id, true);
        for (const [file, text] of Object.entries(spec.files ?? { LICENSE: spec.name + ' licence' })) await put(dir + '/' + file, text);
        await mkdir(at(dir), { recursive: true });
        lock += '[[package]]\nname = "' + spec.name + '"\nversion = "1.0.0"\nsource = "' + REGISTRY + '"\nchecksum = "' +
          hash(spec.name) + '"\n\n';
      }
      packages.push({
        name: spec.name, version: '1.0.0', id, license: spec.license ?? 'MIT', source: REGISTRY, repository: spec.repository ?? null,
        manifest_path: at(dir, 'Cargo.toml'), targets: [{ kind: ['lib'], name: spec.name }],
      });
    }
    documents.push({
      version: 1, packages, workspace_root: at('ws'), workspace_members: [packages[0].id],
      resolve: {
        root: null, nodes: [
          { id: packages[0].id, deps: packages.slice(1).map(pkg => ({ name: pkg.name, pkg: pkg.id, dep_kinds: [{ kind: null, target: null }] })) },
          ...packages.slice(1).map(pkg => ({ id: pkg.id, deps: [] })),
        ],
      },
    });
  }
  return { at, put, lock, documents };
}

const vcs = (sha1 = COMMIT, dir = 'bare') => JSON.stringify({ git: { sha1 }, path_in_vcs: dir });
const upstream = (extra = {}) => ({ repository: REPO, repositoryDeclared: true, commit: COMMIT, crateDir: 'bare', file: 'LICENSE', ...extra });
const review = (notice = {}, extra = {}) => ({
  name: 'bare', version: '1.0.0', applied: ['MIT'], basis: 'ADR 0001 section 7', unmodified: true,
  notice: { path: 'bare.txt', sha256: hash(MIT), upstream: upstream(), ...notice }, ...extra,
});
const bare = (extra = {}) => ({ name: 'bare', repository: REPO, files: { '.cargo_vcs_info.json': vcs() }, ...extra });

async function notices(t, perTarget, { crates = [review()], policyExtra = {}, expectNotices } = {}) {
  const made = await graph(t, perTarget);
  await made.put('policy/bare.txt', MIT);
  return buildRustNotices({
    policy: parsePolicy(basePolicy({ crates, ...policyExtra })), policyDir: made.at('policy'), metadata: made.documents,
    targets: made.documents.map((_, index) => 't' + index), lock: made.lock, expectNotices,
  }).then(result => ({ ...result, made }));
}

test('the policy requires every notice file to say where it came from, exactly once', () => {
  parsePolicy(basePolicy({ crates: [review()] }));
  // Parsing is repeatable on one object, and a notice is only ever read from the policy folder.
  const once = basePolicy({ crates: [review()] });
  parsePolicy(once);
  parsePolicy(once);
  assert.throws(() => parsePolicy(basePolicy({ crates: [review({ root: 'payload' })] })), /read from the policy folder/);
  parsePolicy(basePolicy({ crates: [review({ upstream: undefined, sibling: { crate: 'other', version: '1.0.0', file: 'LICENSE' } })] }));
  parsePolicy(basePolicy({ crates: [review({ upstream: upstream({ crateDir: undefined, file: 'LICENSE' }) })] }));
  assert.throws(() => parsePolicy(basePolicy({ crates: [review({ upstream: undefined })] })), /exactly one of upstream or sibling/);
  assert.throws(() => parsePolicy(basePolicy({ crates: [review({ sibling: { crate: 'o', version: '1', file: 'LICENSE' } })] })), /exactly one/);
  for (const [bad, expected] of [
    [upstream({ repository: 'https://example.com/a/b' }), /github\.com/],
    [upstream({ repository: 'http://github.com/a/b' }), /github\.com/],
    [upstream({ repository: 'https://github.com/a/b/tree/main' }), /github\.com/],
    [upstream({ commit: 'main' }), /40-hex/],
    [upstream({ commit: 'B'.repeat(40) }), /40-hex/],
    [upstream({ repositoryDeclared: undefined }), /repositoryDeclared/],
    [upstream({ file: '../LICENSE' }), /normalized relative/],
    [upstream({ file: 'other/LICENSE' }), /crate folder or a folder above/],
    [upstream({ crateDir: 'a/b', file: 'a/c/LICENSE' }), /crate folder or a folder above/],
    [{ ...upstream(), extra: 1 }, /unknown key extra/],
  ]) {
    assert.throws(() => parsePolicy(basePolicy({ crates: [review({ upstream: bad })] })), expected, JSON.stringify(bad).slice(0, 60));
  }
  assert.throws(() => parsePolicy(basePolicy({ crates: [review({ upstream: undefined, sibling: { crate: 'o', version: '1', file: 'a/b' } })] })), /file name/);
  // A folder above the crate is allowed: workspace crates share one repository-level licence.
  parsePolicy(basePolicy({ crates: [review({ upstream: upstream({ crateDir: 'crates/bare', file: 'LICENSE' }) })] }));
  parsePolicy(basePolicy({ crates: [review({ upstream: upstream({ crateDir: 'crates/bare', file: 'crates/LICENSE' }) })] }));
});

test('a notice taken from upstream must match the commit and folder the published crate records', async t => {
  const good = await notices(t, [[bare()]]);
  assert.match(good.notices, /Used under: MIT/);
  assert.match(good.notices, new RegExp('LICENSE at ' + REPO + ' commit ' + COMMIT));
  assert.deepEqual(good.summary.crates.runtime[0].noticeSource, { upstream: upstream() });
  assert.deepEqual(good.summary.crates.runtime[0].notice, [{ file: 'bare.txt', sha256: hash(MIT) }]);
  for (const [files, repository, expected] of [
    [{ '.cargo_vcs_info.json': vcs('c'.repeat(40)) }, REPO, /commit b+ but the published crate records "c+"/],
    [{ '.cargo_vcs_info.json': vcs(COMMIT, 'elsewhere') }, REPO, /folder "bare" but the published crate records "elsewhere"/],
    [{ '.cargo_vcs_info.json': JSON.stringify({ git: { sha1: COMMIT } }) }, REPO, /records ""/],
    [{ '.cargo_vcs_info.json': '{not json' }, REPO, /cargo_vcs_info\.json, which is missing or unreadable/],
    [{ 'README.md': 'no vcs record' }, REPO, /cargo_vcs_info\.json, which is missing or unreadable/],
    [{ '.cargo_vcs_info.json': vcs() }, 'https://github.com/other/bare', /differs from the declared/],
    [{ '.cargo_vcs_info.json': vcs() }, null, /differs from the declared null/],
  ]) {
    await assert.rejects(notices(t, [[bare({ files, repository })]]), expected, JSON.stringify(files).slice(0, 50));
  }
  // The repository comparison ignores case, a trailing slash and .git.
  await notices(t, [[bare({ repository: REPO.toUpperCase().replace('HTTPS', 'https') + '.git' })]]);
  // A crate that declares no repository needs a review that says so; one that says so but is wrong is refused.
  const undeclared = review({ upstream: upstream({ repositoryDeclared: false }) });
  await notices(t, [[bare({ repository: null })]], { crates: [undeclared] });
  await assert.rejects(notices(t, [[bare()]], { crates: [undeclared] }), /declares no repository but it declares/);
});

test('a reviewed notice changed on disk, or kept for a crate that now ships its own text, is refused', async t => {
  await assert.rejects(notices(t, [[bare()]], { crates: [review({ sha256: hash('something else') })] }), /reviewed notice file changed/);
  await assert.rejects(notices(t, [[bare({ files: { LICENSE: MIT, '.cargo_vcs_info.json': vcs() } })]]),
    /ships licence text, so its reviewed notice file is not used/);
});

test('a sibling notice must equal a licence text another locked crate ships', async t => {
  const sibling = { crate: 'cssparser-like', version: '1.0.0', file: 'LICENSE' };
  const entry = review({ upstream: undefined, sibling });
  const siblingCrate = { name: 'cssparser-like', files: { LICENSE: MIT } };
  const ok = await notices(t, [[bare({ files: {} }), siblingCrate]], { crates: [entry] });
  assert.match(ok.notices, /LICENSE shipped by cssparser-like 1\.0\.0/);
  assert.equal(ok.notices.match(/Copyright \(c\) 2026 Someone/g).length, 1);
  await assert.rejects(notices(t, [[bare({ files: {} }), { ...siblingCrate, files: { LICENSE: 'a different text' } }]], { crates: [entry] }),
    /notice differs from cssparser-like LICENSE/);
  await assert.rejects(notices(t, [[bare({ files: {} })]], { crates: [entry] }), /sibling crate cssparser-like 1\.0\.0 is not in the graph/);
  await assert.rejects(notices(t, [[bare({ files: {} }), { ...siblingCrate, files: { 'LICENSE-MIT': MIT } }]], { crates: [entry] }),
    /cssparser-like does not ship LICENSE/);
});

test('a crate that fails on one target blocks that target and the failure says which', async t => {
  const failing = { name: 'mac-only', license: 'GPL-3.0-only' };
  await assert.rejects(notices(t, [[bare()], [bare(), failing], [failing]]), error => {
    assert.match(error.message, /mac-only 1\.0\.0: licence not approved/);
    assert.match(error.message, /blocked targets: t1 \(1 crate\), t2 \(1 crate\)$/);
    assert.doesNotMatch(error.message, /t0/);
    return true;
  });
});

test('the notices are the same union across targets, in a fixed order, and carry the input hashes', async t => {
  const a = { name: 'aaa', files: { LICENSE: 'a text' } };
  const b = { name: 'bbb', files: { LICENSE: 'b text' } };
  const forward = await notices(t, [[a], [b]], { crates: [] });
  const backward = await notices(t, [[b], [a]], { crates: [] });
  assert.equal(forward.notices, backward.notices);
  assert.match(forward.notices, /links the 2 third-party Rust crates/);
  assert.deepEqual(forward.summary.targets.map(item => item.target), ['t0', 't1']);
  assert.equal(forward.summary.inputs.notices, hash(forward.notices));
  assert.match(forward.summary.inputs.cargoLock, /^[0-9a-f]{64}$/);
});

test('notices made before bundling are the ones the post-bundle inventory derives, and a difference fails it', async t => {
  const made = await graph(t, [[{ name: 'aaa', files: { LICENSE: 'a text' } }]]);
  const options = { policy: parsePolicy(basePolicy()), policyDir: made.at('policy'), metadata: made.documents, targets: ['t0'], lock: made.lock };
  const before = await buildRustNotices(options);
  const native = await made.put('shell.bin', Buffer.concat([Buffer.from('7f454c46', 'hex'), Buffer.from('shell')]));
  const after = await buildInventory({ ...options, native, expectNotices: before.notices });
  assert.equal(after.notices, before.notices);
  assert.equal(after.inventory.inputs.notices, before.summary.inputs.notices);
  assert.deepEqual(after.inventory.crates, before.summary.crates);
  await assert.rejects(buildInventory({ ...options, native, expectNotices: before.notices + 'edited\n' }),
    /Rust notices packed before bundling differ from those derived now/);
  // Not asking leaves the existing behaviour alone.
  assert.equal((await buildInventory({ ...options, native })).notices, before.notices);
});

test('the command emits notices before bundling, never overwrites, and checks a packed copy', async t => {
  const { at, put } = await workspace(t);
  const out = [];
  const log = [];
  const sink = { out: text => out.push(text), log: text => log.push(text) };
  assert.equal(await run(['--help'], sink), 0);
  assert.match(out.pop(), /--verify-upstream/);
  await assert.rejects(run([], sink), /native-inventory-rust-notices\.mjs --manifest/);
  await assert.rejects(run(['--manifest', at('Cargo.toml')], sink), /--target/);
  await assert.rejects(run(['--manifest', at('Cargo.toml'), '--target', 'x', '--check', at('n.txt'), '--output', at('o.txt')], sink), /--check compares/);
  await assert.rejects(run(['--manifest', at('Cargo.toml'), '--target', 'x', 'extra'], sink), /native-inventory-rust-notices\.mjs --manifest/);
  // A broken policy or manifest fails before anything is written.
  await put('bad.policy.json', '{"schema": 2}');
  await assert.rejects(run(['--manifest', at('Cargo.toml'), '--target', 'x', '--policy', at('bad.policy.json'), '--output', at('o.txt')], sink), /policy/);
  await assert.rejects(readFile(at('o.txt')), { code: 'ENOENT' });
});
// The command against a real `cargo metadata --locked` run is in native-inventory-cargo.test.mjs.

test('upstream verification reads the file and the manifest at the pinned commit and refuses any difference', async t => {
  const { at, put } = await workspace(t);
  await put('bare.txt', MIT);
  const notice = { path: 'bare.txt', sha256: hash(MIT), upstream: upstream() };
  const reviews = [{ name: 'bare', version: '1.0.0', notice }];
  const files = {
    [rawUrl(notice.upstream, 'LICENSE')]: MIT,
    [rawUrl(notice.upstream, 'bare/Cargo.toml')]: '# c\n[package]\nname = "bare"\nversion = "1.0.0"\n[dependencies]\nname = "x"\n',
  };
  const serve = served => async url => {
    if (!(url in served)) throw new Error(url + ': HTTP 404');
    return Buffer.from(served[url]);
  };
  const check = (served, list = reviews) => verifyUpstream(list, { policyDir: at('.'), fetchFile: serve(served) });
  assert.deepEqual(await check(files), []);
  assert.equal(rawUrl(notice.upstream, 'a/LICENSE'), 'https://raw.githubusercontent.com/someone/bare/' + COMMIT + '/a/LICENSE');
  assert.match((await check({ ...files, [rawUrl(notice.upstream, 'LICENSE')]: MIT + 'x' }))[0], /has SHA-256 .* not the reviewed/);
  assert.match((await check({ ...files, [rawUrl(notice.upstream, 'bare/Cargo.toml')]: '[package]\nname = "other"\nversion = "1.0.0"\n' }))[0], /names package "other"/);
  assert.match((await check({ ...files, [rawUrl(notice.upstream, 'bare/Cargo.toml')]: '[package]\nname = "bare"\nversion = "2.0.0"\n' }))[0], /is version "2\.0\.0"/);
  assert.match((await check({ [rawUrl(notice.upstream, 'LICENSE')]: MIT }))[0], /cannot verify upstream: .*HTTP 404/);
  // The review's own file is checked too: the notice on disk must be the upstream bytes.
  await put('bare.txt', MIT.replace('2026', '2025'));
  assert.match((await check(files, [{ ...reviews[0], notice: { ...notice, sha256: hash(MIT) } }]))[0], /notice file differs from upstream/);
  // A version inherited from the workspace is read from the repository root.
  await put('bare.txt', MIT);
  const inherited = {
    ...files,
    [rawUrl(notice.upstream, 'bare/Cargo.toml')]: '[package]\nname = "bare"\nversion.workspace = true\n',
    [rawUrl(notice.upstream, 'Cargo.toml')]: '[workspace]\nmembers = ["bare"]\n[workspace.package]\nversion = "1.0.0"\n',
  };
  assert.deepEqual(await check(inherited), []);
  assert.match((await check({ ...inherited, [rawUrl(notice.upstream, 'Cargo.toml')]: '[workspace.package]\nversion = "0.9.0"\n' }))[0], /is version "0\.9\.0"/);
  assert.deepEqual(packageIdentity('[package]\nname = "x"\nversion = { workspace = true }\n[workspace.package]\nversion = "3.1.4"\n'),
    { name: 'x', version: null, inheritsVersion: true, workspaceVersion: '3.1.4' });
});
