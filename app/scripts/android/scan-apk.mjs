// Scans what goes into the Android APKs for Python, with the desktop's scanners,
// and for exam data: the phone build holds no mock exam (#541).
// - The page folder (frontendDist in tauri.android.conf.json) as it is in the
//   source the APKs were built from. The build compresses these files into the
//   native library, where a byte search would not find their contents.
// - Every entry of each APK as unzipped, which may only be one of those an APK
//   of this shell has.
// Exam data is found by the exam_hash field that every compiled exam package,
// plan and key file carries.
// Usage: node scripts/android/scan-apk.mjs APK...
// Needs unzip and readelf.

import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkApkLicences } from '../licences.mjs';
import { checkText, checkWebFile, decodeText, walk } from '../check-no-python-files.mjs';
import { binaryType, checkRuntime, inspectBinary } from '../native-binary.mjs';

// The app's own library, and the one of Compose (androidx.graphics:graphics-path), which reads the outline of a
// shape where the system cannot (before Android 14).
const LIBRARIES = ['libandroidx.graphics.path.so', 'libpractice_exam_lib.so'];
const ENTRIES = /^(?:AndroidManifest\.xml|resources\.arsc|classes\d*\.dex|lib\/(?:arm64-v8a|x86_64)\/lib(?:practice_exam_lib|androidx\.graphics\.path)\.so|assets\/(?:tauri\.conf\.json|dexopt\/baseline\.profm?)|res\/.+|META-INF\/.+|DebugProbesKt\.bin|kotlin-tooling-metadata\.json|kotlin\/[\w/]+\.kotlin_builtins)$/;

function refuseExamData(name, content) {
  if (content.includes('exam_hash')) throw new Error(`exam data in ${name}`);
}

/** Scans the page folder and returns what was found, for the log. */
export async function scanPage(appDir) {
  const tauriDir = join(appDir, 'src-tauri');
  const { build } = JSON.parse(await readFile(join(tauriDir, 'tauri.android.conf.json'), 'utf8'));
  const page = resolve(tauriDir, build.frontendDist);
  const folder = relative(appDir, page);
  const files = await walk(page, (name, _file, bytes) => {
    refuseExamData(`${folder}/${name}`, checkWebFile(name, bytes) ?? bytes);
  });
  return `${folder}: ${Object.keys(files).length} page files, no Python, no exam_hash`;
}

async function scanApk(apk) {
  const root = await mkdtemp(join(tmpdir(), 'apk-scan-'));
  try {
    execFileSync('unzip', ['-q', apk, '-d', root]);
    const libraries = [];
    const entries = await walk(root, (name, file, bytes) => {
      if (!ENTRIES.test(name)) throw new Error(`${apk}: unexpected entry ${name}`);
      // Kotlin's DebugProbesKt.bin is a Java class, which shares Mach-O's magic.
      if (binaryType(bytes) === 'ELF') {
        libraries.push(`${name} needs ${inspectBinary(file, bytes).imports.join(' ')}`);
      } else {
        const text = decodeText(bytes);
        if (text === null) checkRuntime(name, bytes);
        else checkText(name, text);
      }
      refuseExamData(`${apk}: ${name}`, bytes);
    });
    const found = libraries.map(line => line.split(' ')[0].split('/').pop()).sort();
    if (found.join(' ') !== LIBRARIES.join(' ')) throw new Error(`${apk}: expected the native libraries ${LIBRARIES.join(' and ')}, found ${found.join(' ') || 'none'}`);
    return `${apk}: ${Object.keys(entries).length} entries, no Python, no exam_hash in the unzipped bytes; ${libraries.sort().join('; ')}`;
  } finally {
    await rm(root, { recursive: true, force: true });
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (process.argv.length < 3) throw new Error('usage: node scripts/android/scan-apk.mjs APK...');
  console.log(`scan-apk: ${await scanPage(fileURLToPath(new URL('../..', import.meta.url)))}`);
  // The Licences page of the APK must name every crate and library on the two lists.
  console.log(`scan-apk: ${await checkApkLicences(fileURLToPath(new URL('../../dist-trainer', import.meta.url)))}`);
  for (const apk of process.argv.slice(2)) console.log(`scan-apk: ${await scanApk(apk)}`);
}
