// Gate the Alpine inventory and the exact AppDir notices before sealing.
import assert from 'node:assert/strict';
import { join } from 'node:path';
import { readRegular, sha256, walk } from '../check-no-python-files.mjs';
import { binaryType, checkRuntime } from '../native-binary.mjs';
import { checkData } from '../native-scan.mjs';
import { requireText, reviewedPackages } from './apk-policy.mjs';

const [report, doc, webNotices, rustNotices, projectNotice, lock] = process.argv.slice(2);
const runtimePolicy = await readRegular(new URL('./runtime-policy.json', import.meta.url));
const { components } = JSON.parse(runtimePolicy);
const packaged = name => readRegular(join(doc, name));
const table = await readRegular(join(report, 'alpine-packages.tsv'));
assert.deepEqual(await packaged('ALPINE-PACKAGES.tsv'), table, 'packaged Alpine table changed');
assert.deepEqual(await packaged('NOTICE.md'), await readRegular(projectNotice), 'project notice changed');
assert.deepEqual(await packaged('THIRD-PARTY-LICENSES.txt'),
  Buffer.concat([await readRegular(webNotices), await readRegular(rustNotices)]), 'combined notices changed');
assert.deepEqual(await packaged('appimage-runtime/components.json'), runtimePolicy, 'outer runtime policy changed');
const attribution = await packaged('appimage-runtime/ATTRIBUTION.txt');
assert.deepEqual(attribution, await readRegular(join(report, 'runtime-attribution.txt')), 'outer runtime attribution changed');
assert.deepEqual([...attribution.toString().matchAll(/^  \* (.+), licensed/gm)].map(match => match[1]),
  components.filter(component => component.listedInHelp !== false).map(component => component.name),
  'outer runtime component list changed');
for (const { name, licence, notices } of components) {
  requireText(doc, licence);
  assert.ok(notices?.length, 'no pinned outer runtime notices for ' + name);
  for (const { file, sha256: digest } of notices) {
    assert.equal(sha256(await packaged('appimage-runtime/' + file)), digest, 'outer runtime notice changed: ' + file);
  }
}

const notices = new Map();
for (const line of (await readRegular(join(report, 'notice-files.tsv'))).toString().trimEnd().split('\n')) {
  const [name, hash] = line.split('\t');
  assert.match(name, /^licenses\/[^/]+\/(?:doc|licenses)\//);
  assert.ok(!name.split('/').some(part => part === '..' || part === '.'), 'unsafe package notice path');
  assert.match(hash, /^[a-f0-9]{64}$/);
  assert.ok(!notices.has(name), 'duplicate package notice: ' + name);
  notices.set(name, hash);
  assert.equal(sha256(await packaged(name)), hash, 'package notice changed: ' + name);
}
const expected = (await readRegular(join(report, 'notice-paths.tsv'))).toString().trimEnd().split('\n');
assert.deepEqual([...notices.keys()], expected.map(line => line.split('\t')[0]), 'package notices do not match the APK file list');
const packages = reviewedPackages(table, await readRegular(lock), doc);
console.log(`${packages.size} Alpine packages accepted by the notice gate`);

await walk(join(doc, '../../../..'), (name, file, bytes) => {
  const prefix = 'usr/share/doc/practice-exam/';
  if (name.startsWith(prefix + 'licenses/') && name !== prefix + 'licenses/flite/ADVERTISING.txt') {
    assert.ok(notices.has(name.slice(prefix.length)), 'unreviewed package notice: ' + name);
  }
  if (binaryType(bytes)) {
    assert.equal(binaryType(bytes), 'ELF', name);
    checkRuntime(name, bytes);
  } else checkData(name, bytes);
}, { native: true });
console.log('AppDir passed the no-Python path, launcher and binary checks');
