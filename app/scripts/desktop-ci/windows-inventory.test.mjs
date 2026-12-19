import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { bootstrapper, loader, nsis, temporary, uninstaller } from './windows-inputs.mjs';
import { compareFiles, requireWindowsReview, reviewNotices, scriptInputs, windowsEvidence } from './windows-inventory.mjs';

const map = expected => new Map(Object.entries(expected).map(([path, [, digest]]) => [path, digest]));

test('both NSIS archives require their own complete set of pinned components', () => {
  for (const expected of [temporary, uninstaller]) {
    const problems = [];
    const files = map(expected);
    compareFiles('archive', files, expected, problems);
    assert.deepEqual(problems, []);
    for (const [path, digest] of files) {
      const drift = [];
      compareFiles('archive', new Map(files).set(path, '0'.repeat(64)), expected, drift);
      assert.deepEqual(drift, ['changed archive/' + path]);
      const missing = new Map(files);
      missing.delete(path);
      compareFiles('archive', missing, expected, drift);
      assert.equal(drift[1], 'missing archive/' + path);
      // Duplicate known bytes under an extra name are still unreviewed.
      const extra = compareFiles('archive', new Map(files).set('other.dat', digest), expected, drift);
      assert.equal(drift[2], 'unknown archive/other.dat');
      assert.equal(extra.at(-1).expectedComponent, null);
    }
  }
  assert.equal(temporary['$TEMP/MicrosoftEdgeWebview2Setup.exe'][0], bootstrapper);
  assert.equal(uninstaller['$PLUGINSDIR/LangDLL.dll'][0], nsis);
  assert.equal(temporary['$PLUGINSDIR/LangDLL.dll'], undefined);
});

test('missing, partial and unrelated notices fail and a matching fingerprint cannot grant approval', () => {
  for (const content of ['', 'MIT License\n\nCopyright (c) 2019 - 2022 Tauri', 'Copyright (C) Microsoft Corporation.']) {
    const problems = [];
    const components = reviewNotices(Buffer.from(content), problems);
    assert.ok(problems.includes('missing exact notice ' + nsis + '/COPYING'));
    assert.ok(problems.includes('missing exact notice ' + loader + '/LICENSE.txt'));
    assert.ok(problems.includes('missing exact notice ' + loader + '/NOTICE.txt'));
    assert.equal(problems.length, 5);
    assert.ok(components.every(item => item.approval === null));
    assert.ok(components.every(item => item.notices.every(notice => !notice.present)));
    assert.throws(() => requireWindowsReview({ components, problems: [] }), /MicrosoftEdgeWebview2Setup.*end-user notice/);
  }
  assert.throws(() => requireWindowsReview({ problems: [] }), /inventory blocked/);
});

function folder(context) {
  const root = mkdtempSync(join(tmpdir(), 'windows inventory '));
  context.after(() => rmSync(root, { recursive: true, force: true }));
  return root;
}

test('build path and estimated size may vary, embed mode, actions and include bytes may not', context => {
  const root = folder(context);
  const script = join(root, 'installer.nsi');
  const include = join(root, 'webview2.nsh');
  const input = (mode, dir, size) =>
    '!define INSTALLWEBVIEW2MODE "' + mode + '"\n!define ESTIMATEDSIZE "' + size +
    '"\n!define WEBVIEW2BOOTSTRAPPERPATH "' + dir + '\\MicrosoftEdgeWebview2Setup.exe"';
  writeFileSync(include, 'test');
  writeFileSync(script, input('embedBootstrapper', 'C:\\one', 1));
  const before = scriptInputs(script, []);
  writeFileSync(script, input('embedBootstrapper', 'D:\\two', 2));
  assert.equal(scriptInputs(script, []).canonical.sha256, before.canonical.sha256);
  for (const changed of [input('downloadBootstrapper', 'C:\\one', 1), input('embedBootstrapper', 'C:\\one', 1) + '\nExec bad']) {
    writeFileSync(script, changed);
    assert.notEqual(scriptInputs(script, []).canonical.sha256, before.canonical.sha256);
  }
  writeFileSync(include, 'changed');
  const problems = [];
  const after = scriptInputs(script, problems);
  assert.notEqual(after.includeSet.sha256, before.includeSet.sha256);
  assert.ok(problems.includes('changed NSIS includes'));
  assert.equal(new Set(after.includeSet.expected).size, 2);
});

test('failed inspection preserves only diagnostics, including extra installed files and altered app or notices', async context => {
  const root = folder(context);
  const [payload, installed, release, scripts, diagnostics] = ['payload', 'installed', 'release', 'scripts', 'diagnostics']
    .map(name => join(root, name));
  for (const dir of [payload, installed, release, scripts, diagnostics]) mkdirSync(dir);
  const bundle = join(root, 'setup.exe');
  const script = join(scripts, 'installer.nsi');
  const noticesFile = join(root, 'THIRD-PARTY-LICENSES.txt');
  writeFileSync(bundle, 'synthetic');
  writeFileSync(script, 'Section');
  writeFileSync(noticesFile, 'expected');
  for (const dir of [payload, installed, release]) writeFileSync(join(dir, 'practice-exam.exe'), dir === installed ? 'altered' : 'app');
  writeFileSync(join(payload, 'THIRD-PARTY-LICENSES.txt'), 'altered');
  writeFileSync(join(installed, 'extra.dat'), 'extra');
  const report = await windowsEvidence({ bundle, payload, installed, release, script, diagnostics, noticesFile });
  assert.deepEqual(JSON.parse(readFileSync(join(diagnostics, 'nsis-components-unverified.json'))), report);
  assert.equal(report.status, 'unverified');
  assert.equal(report.binaries, undefined);
  for (const problem of ['changed installer NSIS stub', 'changed installer.nsi', 'changed NSIS includes',
    'changed payload/THIRD-PARTY-LICENSES.txt', 'missing installed/THIRD-PARTY-LICENSES.txt',
    'changed installed/practice-exam.exe', 'unknown installed/extra.dat', 'missing payload/uninstall.exe']) {
    assert.ok(report.problems.includes(problem), problem);
  }
  assert.throws(() => requireWindowsReview(report), /unknown installed\/extra.dat/);
});
