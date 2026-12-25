// Unit test for check-android-config.mjs: the committed Android files pass, and
// seeded drift is reported. Run with `pnpm test:desktop`.

import assert from 'node:assert/strict';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

import { scanPage } from './android/scan-apk.mjs';
import { checkAndroidConfig, checkManifest, PROJECT_FILES } from './check-android-config.mjs';

const appDir = join(dirname(fileURLToPath(import.meta.url)), '..');
const project = 'src-tauri/gen/android';

/** A scratch app folder holding only the committed files the check reads. */
function makeRoot(t) {
  const root = mkdtempSync(join(tmpdir(), 'apcy-android-config-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const files = ['src-tauri/tauri.conf.json', 'src-tauri/tauri.android.conf.json', 'src-tauri/build.rs',
    'src-tauri/capabilities/android.json', 'src-tauri/capabilities/main.json', ...PROJECT_FILES.map(file => `${project}/${file}`)];
  for (const file of files) cpSync(join(appDir, file), join(root, file));
  cpSync(join(appDir, 'scripts/android/stub'), join(root, 'scripts/android/stub'), { recursive: true });
  return root;
}

const put = (root, file, content) => {
  mkdirSync(dirname(join(root, file)), { recursive: true });
  writeFileSync(join(root, file), content);
};
const edit = (root, file, from, to) => {
  const text = readFileSync(join(root, file), 'utf8');
  assert.ok(text.includes(from), `seed for ${file} changed nothing`);
  writeFileSync(join(root, file), text.replace(from, to));
};
const manifest = `${project}/app/src/main/AndroidManifest.xml`;
const gradle = `${project}/app/build.gradle.kts`;

test('the committed Android files pass', (t) => {
  assert.deepEqual(checkAndroidConfig(makeRoot(t)), []);
  assert.deepEqual(checkAndroidConfig(appDir), []);
});

test('build output under gen/android is not a committed file', (t) => {
  const root = makeRoot(t);
  for (const file of ['.gradle/x.bin', 'app/build/outputs/a.apk', 'app/tauri.properties',
    'app/src/main/java/dev/apcyprep/practice/generated/Rust.kt', 'app/src/main/jniLibs/x86_64/libx.so']) {
    put(root, `${project}/${file}`, 'output');
  }
  assert.deepEqual(checkAndroidConfig(root), []);
});

// [name, seed, text the report must contain]
const seeds = [
  ['an unexpected file', r => put(r, `${project}/app/src/main/res/layout/extra.xml`, '<x/>'), 'layout/extra.xml: unexpected file'],
  ['a wrapper jar', r => put(r, `${project}/gradle/wrapper/gradle-wrapper.jar`, 'PK'), 'gradle-wrapper.jar: unexpected file'],
  ['a raster launcher icon', r => put(r, `${project}/app/src/main/res/mipmap-hdpi/ic_launcher.png`, Buffer.from('89504e470d0a1a0a', 'hex')), 'ic_launcher.png: raster image'],
  ['a raster under another name', r => put(r, `${project}/settings.gradle`, Buffer.from('89504e470d0a1a0a', 'hex')), 'settings.gradle: raster image'],
  ['a missing file', r => rmSync(join(r, project, 'gradlew')), 'gradlew: missing'],
  ['the INTERNET permission', r => edit(r, manifest, '<application', '<uses-permission android:name="android.permission.INTERNET" />\n<application'), 'asks for no permission'],
  ['backup on', r => edit(r, manifest, 'allowBackup="false"', 'allowBackup="true"'), 'allowBackup'],
  ['cleartext on', r => edit(r, manifest, 'usesCleartextTraffic="false"', 'usesCleartextTraffic="true"'), 'usesCleartextTraffic'],
  ['another target SDK', r => edit(r, gradle, 'targetSdk = 36', 'targetSdk = 37'), 'targetSdk must be 36'],
  ['another minimum SDK', r => edit(r, gradle, 'minSdk = 26', 'minSdk = 24'), 'minSdk must be 26'],
  ['a Play services dependency', r => edit(r, `${project}/gradle/verification-metadata.xml`, '<components>', '<components><component group="com.google.android.gms" name="play-services-base" version="1">'), 'com.google.android.gms'],
  ['a Firebase dependency', r => edit(r, `${project}/gradle/verification-metadata.xml`, '<components>', '<components><component group="com.google.firebase" name="firebase-common" version="1">'), 'com.google.firebase'],
  ['another overlay key', r => edit(r, 'src-tauri/tauri.android.conf.json', '"productName": "Trainer",', '"productName": "Trainer", "identifier": "dev.example.x",'), 'tauri.android.conf.json: must be exactly'],
  ['an extra stub file', r => put(r, 'scripts/android/stub/exam.js', ''), 'must hold exactly'],
  ['an undeclared command', r => edit(r, 'src-tauri/build.rs', '"shell_info",', ''), 'COMMANDS must declare shell_info'],
  ['the command granted beyond Android', r => edit(r, 'src-tauri/capabilities/android.json', '"platforms": ["android"],', ''), 'capabilities/android.json: must be exactly'],
  ['an undeclared Trainer command', r => edit(r, 'src-tauri/build.rs', '"trainer_folder_pick",', ''), 'COMMANDS must declare trainer_folder_pick'],
  ['a Trainer command the phone is not granted', r => edit(r, 'src-tauri/capabilities/main.json', '"allow-trainer-folder-pick",', ''), 'must grant every Trainer command'],
  ['the Trainer commands kept from the phone', r => edit(r, 'src-tauri/capabilities/main.json', '"windows": ["main"],', '"windows": ["main"], "platforms": ["linux"],'), 'must grant every Trainer command'],
  ['the folder plugin gone', r => rmSync(join(r, project, 'app/src/main/java/dev/apcyprep/practice/FolderPlugin.kt')), 'FolderPlugin.kt: missing'],
  ['app files left out of the transfer exclusions', r => edit(r, `${project}/app/src/main/res/xml/data_extraction_rules.xml`, '<device-transfer>\n        <exclude domain="root" />\n        <exclude domain="file" />', '<device-transfer>\n        <exclude domain="root" />'), 'device-transfer must exclude'],
  ['a weaker stub policy', r => edit(r, 'scripts/android/stub/index.html', "connect-src 'none'", "connect-src 'self'"), 'policy meta tag differs'],
];

for (const [name, seed, expected] of seeds) {
  test(`fails on seeded drift: ${name}`, (t) => {
    const root = makeRoot(t);
    seed(root);
    const errors = checkAndroidConfig(root);
    assert.ok(errors.some(line => line.includes(expected)), `expected ${JSON.stringify(expected)}, got:\n${errors.join('\n')}`);
  });
}

/** The shape of `aapt2 dump xmltree`, with only what the check reads. */
function dump({ permissions = ['dev.apcyprep.practice.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION'], exported = 'false' } = {}) {
  const ns = 'http://schemas.android.com/apk/res/android:';
  const element = (tag, attributes) => [`E: ${tag} (line=1)`, ...Object.entries(attributes).map(([name, value]) =>
    `  A: ${name === 'package' ? name : `${ns}${name}(0x01010003)`}=${/^\d+$|^true$|^false$|^@/.test(value) ? value : `"${value}" (Raw: "${value}")`}`)];
  return [
    ...element('manifest', { compileSdkVersion: '36', package: 'dev.apcyprep.practice' }),
    ...element('uses-sdk', { minSdkVersion: '26', targetSdkVersion: '36' }),
    ...permissions.flatMap(name => element('uses-permission', { name })),
    ...element('application', { allowBackup: 'false', dataExtractionRules: '@0x7f120000', usesCleartextTraffic: 'false' }),
    ...element('activity', { name: 'dev.apcyprep.practice.MainActivity', exported: 'true' }),
    ...element('provider', { name: 'androidx.startup.InitializationProvider', exported }),
    ...element('receiver', { name: 'androidx.profileinstaller.ProfileInstallReceiver', exported: 'true', permission: 'android.permission.DUMP' }),
  ].join('\n');
}

test('a built manifest is compared with the expected list', () => {
  assert.deepEqual(checkManifest(dump()), []);
  assert.match(checkManifest(dump({ permissions: ['android.permission.INTERNET'] })).join(), /manifest permissions/);
  assert.match(checkManifest(dump({ exported: 'true' })).join(), /manifest components/);
});

test('the page scan refuses an exam package, which the APK would hide compressed', async (t) => {
  const root = makeRoot(t);
  assert.match(await scanPage(root), /^scripts\/android\/stub: 3 page files, no Python, no exam_hash$/);
  cpSync(join(appDir, '../exams/fixtures/fx-mini/package.json'), join(root, 'scripts/android/stub/data/mock.json'));
  await assert.rejects(scanPage(root), /exam data in scripts\/android\/stub\/data\/mock\.json/);
});
