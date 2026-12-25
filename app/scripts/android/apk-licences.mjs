#!/usr/bin/env node
// Writes the licences of what the APK holds beside the page, for its Licences page (#606): the Rust crates, from the
// sources that Cargo fetched, and the Java and Kotlin libraries. tools/android.sh runs it in the build image before it
// builds the page, which takes the file by APCY_APK_LICENCES. A package without a licence text stops it, by name.
// Usage: node scripts/android/apk-licences.mjs OUTPUT.json

import { writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { apkLicences } from '../licences.mjs';
import { defaultPolicy, resolveCrates } from '../native-inventory.mjs';
import { loadPolicy } from '../native-inventory-policy.mjs';

if (process.argv.length !== 3) throw new Error('usage: node scripts/android/apk-licences.mjs OUTPUT.json');
const policy = await loadPolicy(defaultPolicy), problems = [];
const { evaluated } = await resolveCrates({
  policy, manifest: resolve(import.meta.dirname, '../../src-tauri/Cargo.toml'), targets: ['aarch64-linux-android', 'x86_64-linux-android'],
}, problems);
if (problems.length) throw new Error(`apk-licences:\n${problems.join('\n')}`);
const groups = await apkLicences(evaluated, policy.copyleft);
await writeFile(process.argv[2], JSON.stringify(groups));
console.log(`apk-licences: ${groups.map(({ id, packages }) => `${packages.length} ${id}`).join(', ')}`);
