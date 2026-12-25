#!/usr/bin/env node
// Writes the two lists of what ships in the APK. NOTICE.md and tests/test_project_notices.py are checked against them.
//
// apk-crates.txt: the runtime crates of both Android targets, from the locked Cargo graph and the reviewed notice
//   policy, which fails on a crate with an unreviewed licence or without a licence text.
// apk-libraries.txt: the Java and Kotlin libraries of the release APK, from the dependency model that the Android
//   Gradle plugin wrote during the last `tools/android.sh build`.
//
// Each list names the hash of the lock file it was made from, so that the test fails when the lock file changes.
// Usage, from anywhere: node app/scripts/android/apk-dependencies.mjs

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
console.log(`apk-dependencies: ${crates.length} crates, ${libraries.length} libraries`);
