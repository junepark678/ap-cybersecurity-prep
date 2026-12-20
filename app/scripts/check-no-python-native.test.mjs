import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmod, copyFile, mkdir, mkdtemp, readFile, rm, symlink, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import { checkText, sha256 } from './check-no-python-files.mjs';
import { checkRuntime, run } from './native-binary.mjs';
import { compareTrees, knownResource, reconcile } from './native-scan.mjs';

const cli = fileURLToPath(new URL('./check-no-python.mjs', import.meta.url));
const available = (...tools) => tools.every(tool => !spawnSync(tool, ['--version']).error);
const linux = process.platform === 'linux';
const cliRun = (...args) => spawnSync(process.execPath, [cli, ...args], { encoding: 'utf8' });

async function workspace(t) {
  const dir = await mkdtemp(path.join(os.tmpdir(), 'native test-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  return (...parts) => path.join(dir, ...parts);
}

test('rejects native signatures and frozen runtimes under unrelated names', async t => {
  const file = (await workspace(t))('tool');
  for (const marker of ['Py_BytesMain', 'libpython3.12.so.1.0', 'python312.dll', 'Python.framework',
    'PyInstaller', '_MEIPASS', '__nuitka', 'PyInit_site']) {
    await writeFile(file, Buffer.concat([Buffer.from([0x7f, 0x45, 0x4c, 0x46]), Buffer.from(marker, 'utf16le')]));
    const result = cliRun('--native', file);
    assert.equal(result.status, 1);
    assert.match(result.stderr, /Python binary signature/, marker);
  }
  await writeFile(file, Buffer.from([0xff, 0xfe, 0x00]));
  assert.match(cliRun('--native', file).stderr, /expected an ELF binary/);
  await writeFile(file, '\x7fELF');
  assert.equal(cliRun('--native', file).status, 1);
});

test('the AppImage launcher filename alone never exempts a binary from inspection', () => {
  assert.throws(() => checkRuntime('/tmp/AppRun.wrapped', Buffer.from('PYTHONHOME=%s/usr/')), /Python binary signature/);
});

test('checks AppImage launchers and scripts without matching prose', () => {
  for (const name of ['AppRun', 'apprun-hooks/gtk.sh']) {
    assert.throws(() => checkText(name, 'exec python3 file'), /Python launcher/);
  }
  checkText('manual.txt', 'Python is a programming language.');
});

test('requires resolved runtime names and exact provenance for every binary', () => {
  const binaries = { native: { sha256: 'hash' } };
  const good = { runtime: ['tauri'], binaries: { hash: 'shell' } };
  reconcile(good, binaries);
  assert.throws(() => reconcile({ ...good, runtime: ['pyo3'] }, binaries), /dependency/);
  assert.throws(() => reconcile({ ...good, binaries: {} }, binaries), /unaccounted/);
  assert.throws(() => reconcile(good, {}), /missing/);
  assert.throws(() => reconcile({ ...good, runtime: [] }, binaries), /runtime names/);
});

test('installation differences need a reason and exact before and after hashes', () => {
  const change = { path: 'example', extracted: null, installed: 'hash', reason: 'generated on install' };
  const after = { 'example': 'hash' };
  compareTrees({}, after, [change]);
  assert.throws(() => compareTrees({}, after), /unexplained/);
  assert.throws(() => compareTrees({}, after, [{ ...change, reason: '' }]), /unexplained/);
  assert.throws(() => compareTrees({}, after, [{ ...change, installed: 'old' }]), /unexplained/);
  assert.throws(() => compareTrees({}, {}, [change]), /stale/);
});

test('a real ELF and a renamed interpreter', { skip: !linux || !available('readelf', 'python3') }, async t => {
  const dir = await workspace(t);
  const clean = cliRun('--native', '/bin/true');
  assert.equal(clean.status, 0, clean.stderr);
  assert.equal(JSON.parse(clean.stdout).binaries.native.type, 'ELF');
  const interpreter = run('python3', ['-c', 'import sys; print(sys.executable)']).stdout.trim();
  await copyFile(interpreter, dir('renamed'));
  assert.match(cliRun('--native', dir('renamed')).stderr, /Python binary signature/);
});

test('rejects an actual ELF NEEDED dependency on libpython', { skip: !linux || !available('cc', 'readelf') }, async t => {
  const dir = await workspace(t);
  const library = dir('runtime.so');
  run('cc', ['-x', 'c', '-', '-shared', '-Wl,-soname,libpython3.12.so', '-o', library], { input: 'void example(void){}' });
  run('cc', ['-x', 'c', '-', '-x', 'none', library, '-o', dir('shell')],
    { input: 'extern void example(void); int main(void){example(); return 0;}' });
  assert.match(run('readelf', ['-d', dir('shell')]).stdout, /NEEDED.*libpython/);
  assert.match(cliRun('--native', dir('shell')).stderr, /Python binary signature/);
});

test('scans ELF launcher, real SquashFS, nested archives and installed tree, then verifies final artifacts', {
  skip: !linux || !available('readelf', 'unsquashfs', 'mksquashfs', 'bsdtar'),
}, async t => {
  const dir = await workspace(t);
  const native = dir('shell');
  const installed = dir('AppDir');
  const bundle = dir('Practice.AppImage');
  const inventory = dir('inventory.json');
  const report = dir('report.json');
  const args = ['--native', native, '--bundle', bundle];
  const scan = () => cliRun(...args, '--installed', installed, '--inventory', inventory, '--report', report);
  await mkdir(dir("AppDir", "usr", "bin"), { recursive: true });
  await copyFile('/bin/true', native);
  await copyFile(native, dir('AppDir', 'usr', 'bin', 'practice-exam'));
  await symlink('usr/bin/practice-exam', dir('AppDir', 'AppRun'));
  const typeDir = dir('AppDir', 'usr', 'lib', 'girepository-1.0');
  await mkdir(typeDir, { recursive: true });
  const typelib = path.join(typeDir, 'Example.typelib');
  await writeFile(typelib, Buffer.from('GOBJ\nMETADATA\r\n\x1a\x04\0'));
  const launcher = await readFile(native);
  launcher.write('AI\x02', 8);
  const pack = async () => {
    run('mksquashfs', [installed, dir('image'), '-processors', '1', '-noappend', '-no-progress']);
    const image = Buffer.concat([launcher, await readFile(dir('image'))]);
    await writeFile(bundle, image);
    await writeFile(inventory, JSON.stringify({
      runtime: ['shell'], binaries: { [sha256(await readFile(native))]: 'shell', [sha256(image)]: 'launcher' },
    }));
  };
  await pack();
  assert.equal(cliRun(...args).status, 1);
  const clean = scan();
  assert.equal(clean.status, 0, clean.stderr);
  assert.equal(cliRun(...args, '--verify', report).status, 0);
  await writeFile(typelib, Buffer.from('other\0'));
  assert.match(scan().stderr, /unknown opaque sidecar/);
  await writeFile(typelib, Buffer.from('GOBJ\nMETADATA\r\n\x1a\x04\0'));
  await writeFile(dir('AppDir', 'notes'), 'Python is a language.');
  assert.match(scan().stderr, /unexplained installed tree difference/);
  await chmod(dir('AppDir', 'notes'), 0);
  assert.match(scan().stderr, /expected readable regular file/);
  await chmod(dir('AppDir', 'notes'), 0o644);
  await symlink('../shell', dir('AppDir', 'external'));
  assert.match(scan().stderr, /external symlink/);
  await rm(dir('AppDir', 'external'));
  await writeFile(dir('AppDir', 'opaque'), Buffer.from([0, 1, 2]));
  await pack();
  assert.match(scan().stderr, /unknown opaque sidecar/);
  assert.match(cliRun(...args, '--verify', report).stderr, /SHA-256/);
  await rm(dir('AppDir', 'opaque'));
  await writeFile(dir('AppDir', 'archive.zip'), 'broken');
  await pack();
  assert.match(scan().stderr, /unreadable or unsupported/);
  await rm(dir('AppDir', 'archive.zip'));
  await writeFile(dir('cache.PYC'), 'bad');
  run('bsdtar', ['-cf', dir('nested.tar'), '-C', dir(), 'cache.PYC']);
  await writeFile(dir('AppDir', 'nested.tar.gz'), gzipSync(await readFile(dir('nested.tar'))));
  await pack();
  assert.match(scan().stderr, /cache\.PYC: forbidden path/);
});

test('unrecognized bitmap and static archive data are rejected', () => {
  const image = Buffer.from('BM\0\0other bitmap');
  assert.equal(knownResource('other.bmp', image), false);
  assert.equal(knownResource('io-wmf.a', Buffer.from('!<arch>\n')), false);
});
