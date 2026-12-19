// Evaluate the locked graph resolved by Alpine using the existing Rust notice gate.
import { readFile, writeFile } from 'node:fs/promises';
import { dirname } from 'node:path';
import { buildRustNotices, defaultPolicy } from '../native-inventory.mjs';
import { loadPolicy, sha256 } from '../native-inventory-policy.mjs';

const [target] = process.argv.slice(2);
const metadata = JSON.parse(await readFile('/out/cargo-metadata.json', 'utf8'));
const { notices, summary } = await buildRustNotices({
  policy: await loadPolicy(defaultPolicy),
  policyDir: dirname(defaultPolicy),
  policyHash: sha256(await readFile(defaultPolicy)),
  targets: [target],
  metadata: [metadata],
});
await writeFile('/out/rust-notices.txt', '\n' + notices);
await writeFile('/out/rust-crates.json', JSON.stringify(summary, null, 2) + '\n');
console.log(`Rust notice gate: ${summary.crates.runtime.length} runtime crates, ${summary.crates.buildOnly.length} build-only crates (${target})`);
