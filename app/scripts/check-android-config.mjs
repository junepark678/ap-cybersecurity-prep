// Freeze for the Android shell (#541): the Tauri overlay, the files committed
// under src-tauri/gen/android, the placeholder page, the commands the phone's
// page gets and the permissions that grant them, the resolved Gradle
// dependencies and, with --apk, the manifest of built APKs. Restricted marks
// in these files are `apcy guard`'s to refuse, as everywhere under app/.
//
// Usage: node scripts/check-android-config.mjs [appDir]
//        node scripts/check-android-config.mjs --apk FILE...   (needs $ANDROID_HOME)
// Exit 0 when clean, 1 with one line per finding otherwise.

import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

const PACKAGE = 'dev.apcyprep.practice';
const SDK = { compileSdk: 36, minSdk: 26, targetSdk: 36 };
/** androidx.core defines and uses this for its own broadcasts; it is private to this package. */
const PERMISSIONS = [`${PACKAGE}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`];
/** Everything another app or the system can see or start: [element, name, exported, permission]. */
const COMPONENTS = [
  ['activity', `${PACKAGE}.MainActivity`, true, null],
  ['provider', 'androidx.startup.InitializationProvider', false, null],
  // From androidx.profileinstaller; only the shell may send to it (DUMP).
  ['receiver', 'androidx.profileinstaller.ProfileInstallReceiver', true, 'android.permission.DUMP'],
];

const OVERLAY = {
  $schema: 'https://schema.tauri.app/config/2',
  productName: 'Trainer',
  build: { frontendDist: '../scripts/android/stub' },
  app: { windows: [{ label: 'main', create: false, title: 'Trainer' }] },
};

/** The Trainer's commands (ADR 0010 section 3.7), the same on Linux and Android. capabilities/main.json grants them on both. */
export const TRAINER_COMMANDS = [
  'trainer_private_list',
  'trainer_private_read',
  'trainer_private_append',
  'trainer_private_replace',
  'trainer_folder_status',
  'trainer_folder_pick',
  'trainer_folder_forget',
  'trainer_folder_list',
  'trainer_folder_read',
  'trainer_folder_append',
  'trainer_folder_replace',
  'trainer_device_info',
  'trainer_keep_awake',
];
/** The commands only the Android shell has: build.rs declares them, capabilities/android.json alone grants them. */
export const ANDROID_COMMANDS = ['shell_info'];
export const permission = name => `allow-${name.replaceAll('_', '-')}`;
const CAPABILITY = {
  identifier: 'android',
  windows: ['main'],
  platforms: ['android'],
  permissions: ANDROID_COMMANDS.map(permission),
};

/** data_extraction_rules.xml: what neither a cloud backup nor a device transfer may copy. */
const EXCLUDED = ['root', 'file', 'database', 'sharedpref', 'external'];

const MAIN = 'app/src/main';
export const PROJECT_FILES = [
  '.gitignore',
  'app/.gitignore',
  'app/build.gradle.kts',
  `${MAIN}/AndroidManifest.xml`,
  `${MAIN}/java/dev/apcyprep/practice/FolderPlugin.kt`,
  `${MAIN}/java/dev/apcyprep/practice/MainActivity.kt`,
  `${MAIN}/res/drawable/ic_launcher_foreground.xml`,
  `${MAIN}/res/mipmap-anydpi-v26/ic_launcher.xml`,
  `${MAIN}/res/values/colors.xml`,
  `${MAIN}/res/values/strings.xml`,
  `${MAIN}/res/values/themes.xml`,
  `${MAIN}/res/xml/data_extraction_rules.xml`,
  'build.gradle.kts',
  'buildSrc/build.gradle.kts',
  'buildSrc/src/main/java/dev/apcyprep/practice/kotlin/BuildTask.kt',
  'buildSrc/src/main/java/dev/apcyprep/practice/kotlin/RustPlugin.kt',
  'gradle.properties',
  'gradle/verification-metadata.xml',
  'gradlew',
  'settings.gradle',
];

/** Build output that the .gitignore files under gen/android leave untracked. */
function isBuildOutput(path, isDirectory) {
  const name = path.slice(path.lastIndexOf('/') + 1);
  if (isDirectory) {
    return ['.gradle', '.kotlin', '.tauri', 'build'].includes(name) || (name === 'generated' && path.startsWith(`${MAIN}/`));
  }
  return (path.startsWith(`${MAIN}/jniLibs/`) && name.endsWith('.so')) || [
    `${MAIN}/assets/tauri.conf.json`, 'app/proguard-tauri.pro', 'app/tauri.build.gradle.kts', 'app/tauri.properties',
    'local.properties', 'tauri.settings.gradle',
  ].includes(path);
}

const RASTER_NAME = /\.(?:a?png|jpe?g|gif|bmp|tiff?|webp|avif|hei[cf]|ico)$/i;
const RASTER_MAGIC = /^(?:89504e47|ffd8ff|47494638|52494646.{8}57454250)/;
const GOOGLE_SERVICES = /(?:group="|\bname=")(?:com\.google\.android\.gms|com\.google\.firebase|com\.google\.android\.play\b|play-services|firebase-)[^"]*/;

const read = path => readFileSync(path, 'utf8');

function* projectFiles(root, prefix = '') {
  for (const entry of readdirSync(join(root, prefix), { withFileTypes: true })) {
    const path = prefix + entry.name;
    if (isBuildOutput(path, entry.isDirectory())) continue;
    if (entry.isDirectory()) yield* projectFiles(root, `${path}/`);
    else yield path;
  }
}

function checkProject(dir, errors) {
  if (!existsSync(dir)) return void errors.push('gen/android: missing');
  const found = [...projectFiles(dir)].sort();
  for (const path of found) {
    if (!PROJECT_FILES.includes(path)) errors.push(`gen/android/${path}: unexpected file`);
    const bytes = readFileSync(join(dir, path));
    if (RASTER_NAME.test(path) || RASTER_MAGIC.test(bytes.subarray(0, 12).toString('hex'))) {
      errors.push(`gen/android/${path}: raster image (the launcher icon is a vector drawable)`);
    }
  }
  for (const path of PROJECT_FILES) if (!found.includes(path)) errors.push(`gen/android/${path}: missing`);

  const text = path => (found.includes(path) ? read(join(dir, path)) : '');
  const gradle = text('app/build.gradle.kts');
  for (const [key, value] of Object.entries({ ...SDK, ndkVersion: '"29.0.13846066"' })) {
    const values = [...gradle.matchAll(new RegExp(`^\\s*${key}\\s*=\\s*(\\S+)\\s*$`, 'gm'))].map(match => match[1]);
    if (!isDeepStrictEqual(values, [String(value)])) errors.push(`app/build.gradle.kts: ${key} must be ${value}`);
  }
  const manifest = text(`${MAIN}/AndroidManifest.xml`);
  if (/<uses-permission/.test(manifest)) errors.push('AndroidManifest.xml: the app asks for no permission');
  for (const setting of ['android:allowBackup="false"', 'android:usesCleartextTraffic="false"']) {
    if (!manifest.includes(setting)) errors.push(`AndroidManifest.xml: needs ${setting}`);
  }
  const rules = text(`${MAIN}/res/xml/data_extraction_rules.xml`);
  for (const section of ['cloud-backup', 'device-transfer']) {
    const body = new RegExp(`<${section}>([\\s\\S]*?)</${section}>`).exec(rules)?.[1] ?? '';
    const excluded = [...body.matchAll(/<exclude domain="([^"]*)" \/>/g)].map(match => match[1]);
    if (!isDeepStrictEqual(excluded, EXCLUDED)) errors.push(`data_extraction_rules.xml: ${section} must exclude ${EXCLUDED.join(', ')}`);
  }
  // Lists every artifact the build downloads, so it covers the whole dependency tree.
  const banned = GOOGLE_SERVICES.exec(text('gradle/verification-metadata.xml'));
  if (banned) errors.push(`verification-metadata.xml: Google service dependency ${banned[0].split('"')[1]}`);
}

function checkStub(appDir, csp, errors) {
  const dir = join(appDir, 'scripts', 'android', 'stub');
  const files = existsSync(dir) ? readdirSync(dir).sort() : [];
  if (!isDeepStrictEqual(files, ['index.html', 'stub.css', 'stub.js'])) {
    return void errors.push(`scripts/android/stub: must hold exactly index.html, stub.css, stub.js, found [${files.join(', ')}]`);
  }
  if (!read(join(dir, 'index.html')).includes(`http-equiv="Content-Security-Policy" content="${csp}"`)) {
    errors.push('scripts/android/stub/index.html: policy meta tag differs from tauri.conf.json');
  }
}

function checkCommands(tauriDir, errors) {
  const build = read(join(tauriDir, 'build.rs')).replace(/\/\/.*$/gm, '');
  const declared = /const COMMANDS[^=]*=\s*&\[([^\]]*)\]/.exec(build)?.[1] ?? '';
  for (const name of [...TRAINER_COMMANDS, ...ANDROID_COMMANDS]) {
    if (!declared.includes(`"${name}"`)) errors.push(`build.rs: COMMANDS must declare ${name}`);
  }
  // A capability without `platforms` applies to Android too.
  const main = JSON.parse(read(join(tauriDir, 'capabilities', 'main.json')));
  if (main.platforms !== undefined || !isDeepStrictEqual(main.windows, ['main'])
    || !TRAINER_COMMANDS.every(name => main.permissions?.includes(permission(name)))) {
    errors.push('capabilities/main.json: must grant every Trainer command to the main window on every platform');
  }
  const { description, ...capability } = JSON.parse(read(join(tauriDir, 'capabilities', 'android.json')));
  if (!isDeepStrictEqual(capability, CAPABILITY)) {
    errors.push(`capabilities/android.json: must be exactly ${JSON.stringify(CAPABILITY)} and a description`);
  }
}

export function checkAndroidConfig(appDir) {
  const errors = [];
  const tauriDir = join(appDir, 'src-tauri');
  if (!isDeepStrictEqual(JSON.parse(read(join(tauriDir, 'tauri.android.conf.json'))), OVERLAY)) {
    errors.push(`tauri.android.conf.json: must be exactly ${JSON.stringify(OVERLAY)}`);
  }
  checkProject(join(tauriDir, 'gen', 'android'), errors);
  checkCommands(tauriDir, errors);
  checkStub(appDir, JSON.parse(read(join(tauriDir, 'tauri.conf.json'))).app.security.csp, errors);
  return errors;
}

/** The elements of `aapt2 dump xmltree` output, with their attributes by local name. */
function xmlTree(dump) {
  const elements = [];
  for (const line of dump.split('\n')) {
    const element = /^\s*E: (\S+)/.exec(line);
    if (element) elements.push({ tag: element[1], attributes: {} });
    const attribute = /^\s*A: (?:\S*:)?([A-Za-z]+)(?:\(0x[0-9a-f]+\))?=(?:"([^"]*)"|(\S+))/.exec(line);
    if (attribute && elements.length) elements.at(-1).attributes[attribute[1]] = attribute[2] ?? attribute[3];
  }
  return elements;
}

export function summariseManifest(dump) {
  const elements = xmlTree(dump);
  const all = tag => elements.filter(element => element.tag === tag).map(element => element.attributes);
  const manifest = all('manifest')[0] ?? {};
  const usesSdk = all('uses-sdk')[0] ?? {};
  const application = all('application')[0] ?? {};
  return {
    package: manifest.package,
    compileSdk: Number(manifest.compileSdkVersion),
    minSdk: Number(usesSdk.minSdkVersion),
    targetSdk: Number(usesSdk.targetSdkVersion),
    permissions: [...all('uses-permission'), ...all('uses-permission-sdk-23')].map(entry => entry.name).sort(),
    allowBackup: application.allowBackup,
    deviceTransferRules: 'dataExtractionRules' in application,
    cleartextTraffic: application.usesCleartextTraffic,
    debuggable: application.debuggable ?? 'false',
    components: elements
      .filter(element => ['activity', 'activity-alias', 'service', 'receiver', 'provider'].includes(element.tag))
      .map(({ tag, attributes }) => [tag, attributes.name, attributes.exported === 'true', attributes.permission ?? null])
      .sort((a, b) => a.join().localeCompare(b.join())),
  };
}

export const EXPECTED_MANIFEST = {
  package: PACKAGE,
  ...SDK,
  permissions: PERMISSIONS,
  allowBackup: 'false',
  deviceTransferRules: true,
  cleartextTraffic: 'false',
  debuggable: 'false',
  components: COMPONENTS,
};

export function checkManifest(dump) {
  const summary = summariseManifest(dump);
  return Object.keys(EXPECTED_MANIFEST)
    .filter(key => !isDeepStrictEqual(summary[key], EXPECTED_MANIFEST[key]))
    .map(key => `manifest ${key} is ${JSON.stringify(summary[key])}, expected ${JSON.stringify(EXPECTED_MANIFEST[key])}`);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const errors = [];
  if (process.argv[2] === '--apk') {
    const aapt2 = join(process.env.ANDROID_HOME, 'build-tools', '36.0.0', 'aapt2');
    for (const apk of process.argv.slice(3)) {
      const dump = execFileSync(aapt2, ['dump', 'xmltree', '--file', 'AndroidManifest.xml', apk], { encoding: 'utf8' });
      console.log(`${apk}\n${dump}${JSON.stringify(summariseManifest(dump), null, 2)}`);
      errors.push(...checkManifest(dump).map(error => `${apk}: ${error}`));
    }
    if (process.argv.length < 4) errors.push('--apk needs a file');
  } else {
    errors.push(...checkAndroidConfig(resolve(process.argv[2] ?? join(dirname(fileURLToPath(import.meta.url)), '..'))));
  }
  for (const error of errors) console.error(`check-android-config: ${error}`);
  console.log(errors.length ? `check-android-config: ${errors.length} finding(s)` : 'check-android-config: ok');
  process.exit(errors.length ? 1 : 0);
}
