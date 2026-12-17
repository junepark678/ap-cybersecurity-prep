import { fileURLToPath } from 'node:url';
import { checks } from '../../desktop-smoke/checks.mjs';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { parse } from 'yaml';

const workflow = parse(readFileSync(new URL('../../../.github/workflows/desktop.yml', import.meta.url), 'utf8'));
const { changes, 'desktop-smoke': linux, 'desktop-smoke-windows': windows, 'desktop-bundle': bundle } = workflow.jobs;
const commands = job => job.steps.map(step => step.run).filter(Boolean).join('\n');

test('only the Jammy bundle installs both GCC owners at the AppImage manifest version before packaging', () => {
  const review = JSON.parse(readFileSync(new URL('../native-inventory-linux/appimage-review.json', import.meta.url), 'utf8'));
  const gcc = review.ubuntu.find(entry => entry.name === 'gcc-12');
  const step = bundle.steps.find(step => step.run?.includes('libatomic1:amd64='));
  assert.equal(step.if, "runner.os == 'Linux'");
  assert.ok(step.run.includes('sudo apt-get install'));
  assert.ok(step.run.includes('--no-remove'));
  for (const pkg of gcc.packages) {
    const pin = pkg + ':amd64=' + gcc.version;
    assert.ok(step.run.split(/\s+/).includes(pin), pin);
    assert.ok(!commands(linux).includes(pin));
  }
  const build = commands(bundle);
  assert.ok(build.indexOf('apt-get update') < build.indexOf(step.run));
  assert.ok(build.indexOf(step.run) < build.indexOf('pnpm desktop:build'));
});

test('ADR 0002 triggers, required jobs and matrix', () => {
  assert.deepEqual(workflow.on, {
    pull_request: { paths: ['app/**', '.github/workflows/desktop.yml'] },
    push: { branches: ['main', 'cand/**'] }, workflow_dispatch: null,
  });
  assert.equal(changes.if, "github.event_name == 'pull_request'");
  assert.equal(windows.if, "github.event_name == 'push'");
  for (const job of [linux, bundle]) {
    assert.equal(job.needs, 'changes');
    assert.match(job.if, /!cancelled\(\)/); // Push and dispatch skip the PR-only changes job.
    assert.ok(!job['continue-on-error']);
  }
  assert.match(linux.if, /github.event_name == 'push' \|\| needs.changes.outputs.smoke == 'true'/);
  assert.match(bundle.if, /github.event_name != 'pull_request' \|\| needs.changes.outputs.bundle == 'true'/);
  assert.equal(linux['runs-on'], 'ubuntu-24.04');
  assert.equal(windows['runs-on'], 'windows-latest');
  assert.equal(windows['continue-on-error'], true);
  assert.equal(bundle.strategy['fail-fast'], false);
  assert.deepEqual(bundle.strategy.matrix.include, [
    { os: 'ubuntu-22.04', arch: 'x86_64' }, { os: 'macos-latest', arch: 'universal' },
    { os: 'windows-latest', arch: 'x86_64' },
  ]);
});

test('the actual PR diff handles changes, deletions, renames and a bad comparison', {
  skip: process.platform !== 'linux',
}, context => {
  const cwd = mkdtempSync(join(tmpdir(), 'desktop diff '));
  context.after(() => rmSync(cwd, { recursive: true, force: true }));
  const git = (...args) => execFileSync('git', ['-c', 'user.name=test', '-c', 'user.email=test@example.com',
    '-c', 'commit.gpgSign=false', ...args], { cwd, encoding: 'utf8' }).trim();
  const output = join(cwd, '.git/outputs');
  const diff = changes.steps.find(step => step.id === 'diff');
  const run = (base, head) => {
    writeFileSync(output, '');
    execFileSync('bash', ['-eo', 'pipefail', '-c', diff.run], {
      cwd, stdio: 'pipe', env: { ...process.env, BASE: base, HEAD_SHA: head, GITHUB_OUTPUT: output },
    });
    return readFileSync(output, 'utf8');
  };
  const commit = () => {
    git('add', '-A');
    git('commit', '--quiet', '--allow-empty', '-m', 'test');
    return git('rev-parse', 'HEAD');
  };
  git('init', '--quiet');
  let base = commit();
  for (const [file, smoke, packageIt] of [
    ['docs/note', false, false], ['app/src/page with spaces.ts', true, false],
    ['.github/workflows/desktop.yml', false, true], ['app/src-tauri/src/main.rs', true, true],
  ]) {
    mkdirSync(dirname(join(cwd, file)), { recursive: true });
    writeFileSync(join(cwd, file), file);
    const head = commit();
    assert.equal(run(base, head), 'smoke=' + smoke + '\nbundle=' + packageIt + '\n');
    base = head;
  }
  renameSync(join(cwd, 'app/src-tauri/src/main.rs'), join(cwd, 'moved'));
  assert.equal(run(base, commit()), 'smoke=true\nbundle=true\n');
  assert.throws(() => run('does-not-exist', base));
});

test('actions are pinned, credentials read-only, installs frozen, and caches scoped', () => {
  assert.deepEqual(workflow.permissions, { contents: 'read' });
  assert.equal(workflow.env.TAURI_DRIVER_VERSION, '2.2.0');
  for (const job of Object.values(workflow.jobs)) {
    for (const step of job.steps) {
      if (step.uses) assert.match(step.uses, /^[\w-]+\/[\w-]+@[a-f0-9]{40}$/);
      if (step.uses?.startsWith('actions/checkout@')) assert.equal(step.with['persist-credentials'], false);
      assert.ok(!step['continue-on-error']);
    }
    if (job === changes) continue;
    const caches = job.steps.filter(step => step.uses?.startsWith('actions/cache@')).map(step => step.with);
    const cache = name => caches.find(({ key }) => key.startsWith(name));
    assert.match(cache('pnpm-').key, /outputs.node.*outputs.pnpm.*app\/pnpm-lock.yaml/);
    assert.match(cache('cargo-').key, /runner.os.*runner.arch.*Cargo.lock.*rust-toolchain.toml/);
    assert.match(cache('cargo-').path, /!.*build\/practice-exam/);
    assert.match(cache('tauri-driver-').key, /TAURI_DRIVER_VERSION/);
    for (const { path } of caches) assert.doesNotMatch(path, /dist\/|bundle\/|exams\/|profile/i);
    assert.match(commands(job), /pnpm install --frozen-lockfile/);
    for (const cargo of commands(job).match(/^cargo .*/gm)) assert.match(cargo, /--locked/);
  }
});

test('run real smoke and gate upload on successful package verification', () => {
  for (const job of [linux, windows]) {
    assert.match(commands(job), /pnpm desktop:dev-build[\s\S]+node desktop-smoke\/smoke.mjs/);
    assert.match(commands(job), /--report .*--artifacts-dir|--report .*\n +--artifacts-dir/);
    assert.equal(job.steps.at(-1).if, 'always()');
  }
  assert.match(commands(linux), /xvfb-run .*dbus-run-session/);
  assert.match(commands(windows), /edge-driver.ps1[\s\S]+--shared-profile/);
  assert.match(commands(bundle), /bundles.mjs notices[\s\S]+pnpm desktop:build[\s\S]+bundles.mjs tools[\s\S]+bundles.mjs verify/);
  const [diagnostics, upload] = bundle.steps.slice(-2);
  assert.equal(diagnostics.if, 'failure()');
  assert.match(diagnostics.with.path, /desktop\/evidence\/$/);
  assert.ok(upload.uses.startsWith('actions/upload-artifact@'));
  assert.equal(upload.if, undefined);
  assert.equal(upload.with['if-no-files-found'], 'error');
  assert.match(upload.with.name, /github.sha.*runner.os.*matrix.arch/);
});

test('Linux requires the external drop probes and their GTK build dependencies', context => {
  for (const pkg of ['libgtk-3-dev', 'libx11-dev', 'libxtst-dev']) assert.ok(commands(linux).includes(pkg));
  const dir = mkdtempSync(join(tmpdir(), 'desktop-report-'));
  context.after(() => rmSync(dir, { recursive: true, force: true }));
  const report = join(dir, 'report.json');
  const checker = fileURLToPath(new URL('./check-smoke.mjs', import.meta.url));
  const check = gap => {
    const results = checks.map(({ id }) => ({
      id, status: ['app.export-import', gap].includes(id) ? 'gap' : 'pass',
    }));
    writeFileSync(report, JSON.stringify({ platform: 'linux', options: { only: null }, results }));
    execFileSync(process.execPath, [checker, report], { stdio: 'pipe' });
  };
  check();
  for (const probe of ['nav.drop', 'blob.drop', 'fonts.loaded']) assert.throws(() => check(probe), new RegExp(probe));
});

test('Linux omits the static loader archive only during packaging', { skip: process.platform !== 'linux' }, context => {
  const cwd = mkdtempSync(join(tmpdir(), 'loader tools '));
  context.after(() => rmSync(cwd, { recursive: true, force: true }));
  const script = bundle.steps.find(step => step.id === 'package').run
    .replace('archive=/usr/lib/x86_64-linux-gnu/gdk-pixbuf-2.0/2.10.0/loaders/io-wmf.a', 'archive=loaders/io-wmf.a');
  mkdirSync(join(cwd, 'loaders'));
  const archive = join(cwd, 'loaders/io-wmf.a');
  writeFileSync(archive, 'static');
  writeFileSync(join(cwd, 'loaders/io-wmf.so'), 'runtime');
  const run = code => execFileSync('bash', ['-eo', 'pipefail', '-c', `
    sudo() { "$@"; }
    pnpm() {
      test "$1" = desktop:build
      test ! -e loaders/io-wmf.a
      test -f loaders/io-wmf.so
      return ${code}
    }
    ${script}
  `], { cwd, env: { ...process.env, RUNNER_OS: 'Linux', TMPDIR: cwd } });
  run(0);
  assert.equal(readFileSync(archive, 'utf8'), 'static');
  assert.throws(() => run(3), { status: 3 });
  assert.equal(readFileSync(archive, 'utf8'), 'static');
  rmSync(archive);
  run(0);
});
