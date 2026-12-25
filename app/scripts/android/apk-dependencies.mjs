#!/usr/bin/env node
// Writes the two lists of what ships in the APK, and the licences of the second. NOTICE.md and
// tests/test_project_notices.py are checked against the lists, and the app's Licences page holds both.
//
// apk-crates.txt: the runtime crates of both Android targets, from the locked Cargo graph and the reviewed notice
//   policy, which fails on a crate with an unreviewed licence or without a licence text.
// apk-libraries.txt: the Java and Kotlin libraries of the release APK, from the dependency model that the Android
//   Gradle plugin wrote during the last `tools/android.sh build`.
// apk-library-licences.json: for each of those libraries the licence and notice files inside it, from the artifacts that
//   Gradle fetched, without the ones that only repeat Apache-2.0.txt. jackson-core brings FastDoubleParser's
//   notice, which asks for the MIT licence and does not hold it: that text is in FastDoubleParser-MIT.txt. A library whose POM, or its parent's, names another
//   licence than Apache 2.0 stops the script.
//
// Each list names the hash of the lock file it was made from, so that the test fails when the lock file changes.
// Usage, from anywhere: node app/scripts/android/apk-dependencies.mjs

import { execFileSync } from 'node:child_process';
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { buildRustNotices, defaultPolicy } from '../native-inventory.mjs';
import { loadPolicy, sha256 } from '../native-inventory-policy.mjs';

const app = resolve(import.meta.dirname, '../..');
const header = async (source, what) => `# ${what}\n# Written by scripts/android/apk-dependencies.mjs; do not edit.\n` +
  `# ${source} sha256 ${sha256(await readFile(join(app, source)))}\n`;

const { summary } = await buildRustNotices({
  policy: await loadPolicy(defaultPolicy), manifest: join(app, 'src-tauri/Cargo.toml'),
  targets: ['aarch64-linux-android', 'x86_64-linux-android'],
});
const crates = summary.crates.runtime.map(({ name, version, applied }) => `${name} ${version} ${applied.join(' AND ')}`);
await writeFile(join(app, 'scripts/android/apk-crates.txt'),
  await header('src-tauri/Cargo.lock', 'Rust crates in the APK: name, version, licence used.') + crates.join('\n') + '\n');

const cache = process.env.APCY_ANDROID_CACHE ?? join(process.env.XDG_CACHE_HOME ?? join(homedir(), '.cache'), 'apcy-android');
const built = join(cache, 'src/app/src-tauri/gen/android');
const metadata = 'src-tauri/gen/android/gradle/verification-metadata.xml';
const builtFrom = await readFile(join(built, 'gradle/verification-metadata.xml')).catch(() => null);
if (!builtFrom || sha256(builtFrom) !== sha256(await readFile(join(app, metadata))))
  throw new Error(`apk-libraries.txt left as it was: run tools/android.sh build first, then this again (looked in ${built})`);

const models = join(built, 'app/build/intermediates/lint_vital_report_lint_model/arm64Release');
const [task] = await readdir(models);
const model = await readFile(join(models, task, 'arm64Release-artifact-dependencies.xml'), 'utf8');
// `package` is the runtime classpath. `:@@:tauri-android` is the Kotlin library inside the tauri crate, listed there.
const libraries = [...new Set(/<package\s+roots="([^"]*)"/.exec(model)[1].split(','))]
  .filter(name => !name.startsWith(':')).map(name => name.split('@')[0]).sort();
await writeFile(join(app, 'scripts/android/apk-libraries.txt'),
  await header(metadata, 'Java and Kotlin libraries in the APK: group:artifact:version.') + libraries.join('\n') + '\n');

const artifacts = join(cache, 'deps/gradle/caches/modules-2/files-2.1');
async function filesOf(coordinates) {
  const folder = join(artifacts, ...coordinates.split(':'));
  return (await readdir(folder, { recursive: true, withFileTypes: true })).filter(file => file.isFile()).map(file => join(file.parentPath, file.name)).sort();
}
async function licencesOf(coordinates) {
  const pom = await readFile((await filesOf(coordinates)).find(file => file.endsWith('.pom')), 'utf8');
  const named = [...pom.matchAll(/<license>([\s\S]*?)<\/license>/g)].map(match => match[1]);
  const parent = /<parent>([\s\S]*?)<\/parent>/.exec(pom)?.[1];
  if (named.length || !parent) return named;
  return licencesOf(['groupId', 'artifactId', 'version'].map(tag => new RegExp(`<${tag}>\\s*([^<\\s]+)`).exec(parent)[1]).join(':'));
}
const unzip = (...args) => execFileSync('unzip', args, { encoding: 'utf8', maxBuffer: 1 << 28 });
const terms = text => text.replace(/\s+/g, ' ').split('END OF TERMS AND CONDITIONS')[0].trim();
const apache = terms(await readFile(join(app, 'scripts/android/Apache-2.0.txt'), 'utf8'));
const fastDoubleParser = await readFile(join(app, 'scripts/android/FastDoubleParser-MIT.txt'), 'utf8');
const kept = {};
for (const library of libraries) {
  const licences = await licencesOf(library);
  if (!licences.length || !licences.every(licence => /apache\.org\/licenses\/LICENSE-2\.0/i.test(licence))) throw new Error(`${library} is not under Apache 2.0 alone: ${licences.join(' ')}`);
  const texts = (await filesOf(library)).filter(file => /\.[ja]ar$/.test(file) && !file.endsWith('-sources.jar')).flatMap(file =>
    unzip('-Z1', file).split('\n').filter(name => /(?:licen[cs]e|notice|copying)[^/]*$/i.test(name) && !name.endsWith('.class')).map(name => unzip('-p', file, name)));
  if (texts.some(text => text.startsWith('# FastDoubleParser'))) texts.push(fastDoubleParser);
  kept[library] = [...new Set(texts)].filter(text => terms(text) !== apache);
}
await writeFile(join(app, 'scripts/android/apk-library-licences.json'), JSON.stringify(kept, null, 1) + '\n');
console.log(`apk-dependencies: ${crates.length} crates, ${libraries.length} libraries`);
