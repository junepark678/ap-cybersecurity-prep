// Prepare the local desktop release input from a sealed AppImage and its
// actual launch captures. Keep the incomplete staging tree out of intake.
import assert from 'node:assert/strict';
import { copyFile, mkdir, mkdtemp, readFile, rename, rm, writeFile } from 'node:fs/promises';
import { basename, dirname, join, resolve } from 'node:path';
import { readRegular, sha256 } from '../check-no-python-files.mjs';
import { install, checksums } from '../desktop-ci/install.mjs';
import { checkPage } from '../desktop-ci/release.mjs';
import { defaultPolicy } from '../native-inventory.mjs';
import { compareTrees, scanNative } from '../native-scan.mjs';
import { appImageInventory, docDir, target } from './appimage-inventory.mjs';

const [cache, matrix, dest, commit, expectedLock] = process.argv.slice(2);
assert.match(commit, /^[0-9a-f]{40}$/);
assert.match(expectedLock, /^[0-9a-f]{64}$/);
const readJSON = async file => JSON.parse(await readRegular(file));
const writeJSON = (file, data) => writeFile(file, JSON.stringify(data, null, 2) + '\n', { flag: 'wx' });
const report = join(cache, 'out/work-release/report');
const packageName = 'Practice_Exam-release-x86_64.AppImage';
const image = join(cache, 'out', packageName);
const bundle = { name: packageName, sha256: sha256(await readRegular(image)) };
const runtimePolicy = await readRegular(new URL('./runtime-policy.json', import.meta.url));
const runtime = JSON.parse(runtimePolicy);
const lock = await readRegular(new URL('./apk.lock', import.meta.url));
const build = await readJSON(join(report, 'appimage-build.json'));
assert.ok(build.clean && build.commit === commit, 'rebuild the AppImage from the clean reviewed commit');
assert.equal(build.apkLock, expectedLock, 'AppImage APK lock differs from the reviewed commit');
assert.equal(sha256(lock), expectedLock, 'checkout lock differs from the reviewed commit');
assert.equal(build.appimage, bundle.sha256, 'AppImage changed after sealing');
assert.equal(build.runtime, runtime.sha256, 'unreviewed type-2 runtime');
assert.equal(sha256((await readRegular(image)).subarray(0, runtime.size)), runtime.sha256, 'unexpected AppImage runtime bytes');
const launch = await readJSON(join(matrix, 'result.json'));
assert.equal(launch.appimage?.sha256, bundle.sha256, 'matrix launched a different AppImage');
assert.equal(launch.appimage?.file, basename(image));
assert.equal(launch.distro, 'fedora45');
assert.equal(launch.session, 'x11');
assert.ok(launch.checks?.['page: the packaged release catalogue and rendered content match']?.pass,
  'matrix did not verify the packaged release page');
assert.ok(launch.checks?.['processes: program and both WebKit helpers run through the bundled loader']?.pass &&
  launch.checks?.['processes: no host library or executable code is mapped']?.pass, 'matrix did not verify bundled helpers');

const releaseData = await readRegular(join(cache, 'web/release-data.json'));
const { catalogue, hashes, expected } = JSON.parse(releaseData);
assert.deepEqual(expected.catalogue, catalogue);
checkPage(await readJSON(join(matrix, 'appimage-page.json')), expected);
const embedded = await readJSON(join(report, 'embedded-check.json'));
assert.equal(embedded.releaseData, sha256(releaseData), 'web release assets changed after the embedding check');
const rust = await readJSON(join(report, 'rust-crates.json'));
const rustNotices = await readRegular(join(cache, 'out/rust-notices.txt'));
assert.equal(rust.generator, 'native-inventory-rust-notices');
assert.equal(rust.schema, 1);
assert.deepEqual(rust.targets.map(row => row.target), [target]);
assert.equal(rust.inputs.policy, sha256(await readRegular(defaultPolicy)), 'Rust policy changed after the build');
assert.equal(rust.inputs.cargoLock, sha256(await readRegular(new URL('../../src-tauri/Cargo.lock', import.meta.url))),
  'Cargo lock changed after the build');
assert.equal(rustNotices[0], 10, 'expected a separator before Rust notices');
assert.equal(rust.inputs.notices, sha256(rustNotices.subarray(1)), 'Rust notices changed after the locked review');

const destination = resolve(dest);
await mkdir(dirname(destination), { recursive: true });
const staging = await mkdtemp(join(dirname(destination), '.desktop-evidence-'));
try {
  const root = join(staging, 'desktop-' + commit + '-Linux-x86_64');
  const evidence = join(root, 'evidence');
  await mkdir(evidence, { recursive: true });
  const copy = join(root, packageName);
  await copyFile(image, copy);
  const { installed, native } = install(copy, staging);
  const inventory = await appImageInventory({ installed, bundle, report, lock, rust, runtime, runtimePolicy });
  assert.equal(embedded.native, inventory.inputs.native.sha256, 'embedded release data belongs to a different shell');
  const inventoryFile = join(root, 'appimage-inventory.json');
  await writeJSON(inventoryFile, inventory);
  const scan = await scanNative({ bundle: copy, installed, native, inventory: inventoryFile,
    report: join(root, 'appimage-verification.json') });

  // Compare the scanner's independent extraction with the files checked and
  // recorded at sealing. The scanner already compares both extracted trees.
  const payload = Object.create(null);
  for (const line of (await readFile(join(report, 'payload.sha256'), 'utf8')).trimEnd().split('\n')) {
    const [, digest, name] = /^([a-f0-9]{64})  \.\/(.+)$/.exec(line) ?? [];
    assert.ok(name && !Object.hasOwn(payload, name), 'invalid sealed payload entry');
    payload[name] = digest;
  }
  const links = (await readFile(join(report, 'payload.links'), 'utf8')).trimEnd();
  for (const line of links ? links.split('\n') : []) {
    const [, name, link] = /^\.\/(.+?) -> (.+)$/.exec(line) ?? [];
    assert.ok(name && !Object.hasOwn(payload, name), 'invalid sealed link entry');
    payload[name] = 'link:' + sha256(link);
  }
  compareTrees(payload, scan.files);
  const notices = await readRegular(join(installed, docDir, 'THIRD-PARTY-LICENSES.txt'));
  const web = await readRegular(join(cache, 'web/dist-release/THIRD-PARTY-LICENSES.txt'));
  assert.deepEqual(notices, Buffer.concat([web, rustNotices]), 'sealed notices differ from web and Rust inputs');
  await writeFile(join(root, 'THIRD-PARTY-LICENSES.txt'), notices);
  await writeJSON(join(root, 'verification.json'), {
    commit, targets: [target], formats: ['appimage'], verified: ['appimage-verification.json'],
    catalogue, embeddedAssets: hashes,
  });
  await writeJSON(join(evidence, 'expected-page.json'), expected);
  for (const name of ['appimage-page.json', 'appimage-window.png']) {
    await copyFile(join(matrix, name), join(evidence, name));
  }
  await copyFile(join(matrix, 'driver-first.log'), join(evidence, 'appimage-driver.log'));
  await copyFile(join(matrix, 'result.json'), join(evidence, 'matrix.json'));
  for (const name of ['appimage-build.json', 'alpine-packages.tsv', 'file-owners.tsv', 'rust-crates.json', 'notice-files.tsv']) {
    await copyFile(join(report, name), join(evidence, name));
  }
  await writeFile(join(root, 'SHA256SUMS'), checksums(root, '**/*'));
  await rm(join(staging, 'installed'), { recursive: true });
  await rename(staging, destination);
  console.log('Release evidence: ' + join(destination, basename(root)));
} finally {
  await rm(staging, { recursive: true, force: true });
}
