// Scans built APKs with the desktop's no-Python scanners and allows only the
// entries an APK of this shell has, so that no exam data rides along (#541).
// The page is compiled into the library from scripts/android/stub, which
// check-android-config.mjs pins. Usage: node scripts/android/scan-apk.mjs APK...
// Needs unzip and readelf.

import { execFileSync } from 'node:child_process';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { checkText, decodeText, walk } from '../check-no-python-files.mjs';
import { binaryType, checkRuntime, inspectBinary } from '../native-binary.mjs';

const ENTRIES = /^(?:AndroidManifest\.xml|resources\.arsc|classes\d*\.dex|lib\/(?:arm64-v8a|x86_64)\/libpractice_exam_lib\.so|assets\/(?:tauri\.conf\.json|dexopt\/baseline\.profm?)|res\/.+|META-INF\/.+|DebugProbesKt\.bin|kotlin-tooling-metadata\.json|kotlin\/[\w/]+\.kotlin_builtins)$/;

if (process.argv.length < 3) throw new Error('usage: node scripts/android/scan-apk.mjs APK...');
for (const apk of process.argv.slice(2)) {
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
      if (bytes.includes('exam_hash')) throw new Error(`${apk}: exam data in ${name}`);
    });
    if (libraries.length !== 1) throw new Error(`${apk}: expected one native library, found ${libraries.length}`);
    console.log(`scan-apk: ${apk}: ${Object.keys(entries).length} entries, no Python, no exam data; ${libraries[0]}`);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
}
