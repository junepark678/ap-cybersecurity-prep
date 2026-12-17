#!/usr/bin/env node
// Emits the Rust notices for THIRD-PARTY-LICENSES.txt before the app is bundled (ADR 0002 section 8).
//
// The notices must exist before `tauri build` so they can be packed into every installer, but the full inventory
// (native-inventory.mjs) needs the compiled binary and the extracted bundle, which exist only afterwards. This command
// does the crate half alone, from the same locked Cargo metadata and the same reviewed policy, so the notices written
// here are byte-identical to the ones native-inventory.mjs derives after bundling; pass them back with
// `--expect-notices` there to prove the packed notices match the bundled build.
//
// It fails closed exactly as the inventory does: one unreviewed licence, missing text, or unverifiable notice
// provenance on any target stops it and nothing is written.

import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';
import { buildRustNotices, defaultPolicy } from './native-inventory.mjs';
import { loadPolicy, sha256 } from './native-inventory-policy.mjs';
import { verifyUpstream } from './native-inventory-upstream.mjs';

export const usage = [
  'node scripts/native-inventory-rust-notices.mjs --manifest CARGO_TOML --target TRIPLE [--target TRIPLE ...]',
  '    [--output RUST_NOTICES_TXT] [--crates CRATES_JSON] [--check RUST_NOTICES_TXT] [--verify-upstream]',
  '    [--package NAME] [--feature NAME ...] [--no-default-features] [--policy FILE]',
  '',
  '  --target            required, repeats; pass every target the bundles build (a universal macOS build passes both',
  '                      aarch64-apple-darwin and x86_64-apple-darwin). A crate linked on any target is included.',
  '  --output            write the notices here (created exclusively; an earlier file is never overwritten).',
  '                      Without --output or --check the notices go to standard output.',
  '  --crates            write the crate inventory (runtime, build-only, first-party, per-target counts, input hashes).',
  '  --check             compare with an existing notices file instead of writing; exit 1 when it differs.',
  '  --verify-upstream   also re-read each reviewed notice at its pinned upstream commit over the network.',
  '',
  'Run it from anywhere; cargo runs in the manifest folder so rust-toolchain.toml and .cargo/config.toml apply.',
  'Append the output to THIRD-PARTY-LICENSES.txt before bundling, then give it to native-inventory.mjs',
  'as --expect-notices after bundling.',
].join('\n');

export async function run(argv, { out = text => process.stdout.write(text), log = text => console.error(text) } = {}) {
  const { values, positionals } = parseArgs({
    args: argv, allowPositionals: true,
    options: {
      manifest: { type: 'string' }, target: { type: 'string', multiple: true }, package: { type: 'string' },
      feature: { type: 'string', multiple: true }, 'no-default-features': { type: 'boolean' }, policy: { type: 'string' },
      output: { type: 'string' }, crates: { type: 'string' }, check: { type: 'string' }, 'verify-upstream': { type: 'boolean' },
      help: { type: 'boolean', short: 'h' },
    },
  });
  if (values.help) {
    out(usage + '\n');
    return 0;
  }
  if (positionals.length || !values.manifest || !values.target?.length) throw new Error(usage);
  if (values.check && (values.output || values.crates)) throw new Error('--check compares and writes nothing; drop --output and --crates');
  const resolve = value => value && path.resolve(value);
  const policyFile = resolve(values.policy ?? defaultPolicy);
  const policy = await loadPolicy(policyFile);
  const { notices, summary } = await buildRustNotices({
    policy, policyDir: path.dirname(policyFile), policyHash: sha256(await readFile(policyFile)),
    manifest: resolve(values.manifest), targets: values.target, package: values.package,
    features: values.feature, noDefaultFeatures: values['no-default-features'],
  });
  if (values['verify-upstream']) {
    const used = new Set(summary.crates.runtime.filter(item => item.noticeSource?.upstream).map(item => item.name + '@' + item.version));
    const reviews = policy.crates.filter(item => item.notice?.upstream && used.has(item.name + '@' + item.version));
    const problems = await verifyUpstream(reviews, { policyDir: path.dirname(policyFile) });
    if (problems.length) throw new Error('upstream verification failed:\n' + problems.map(line => '  - ' + line).join('\n'));
    log('native-inventory-rust-notices: verified ' + reviews.length + ' upstream notice file' + (reviews.length === 1 ? '' : 's'));
  }
  if (values.check) {
    const found = await readFile(resolve(values.check), 'utf8');
    if (found !== notices) {
      log('native-inventory-rust-notices: ' + values.check + ' differs from the notices derived now (sha256 ' + sha256(found) + ' versus ' + summary.inputs.notices + ')');
      return 1;
    }
    log('native-inventory-rust-notices: ' + values.check + ' is current (sha256 ' + summary.inputs.notices + ')');
    return 0;
  }
  // Never overwrite an earlier file: stale notices must not pass for this build.
  if (values.crates) await writeFile(resolve(values.crates), JSON.stringify(summary, null, 2) + '\n', { flag: 'wx' });
  if (values.output) await writeFile(resolve(values.output), notices, { flag: 'wx' });
  else out(notices);
  log('native-inventory-rust-notices: ' + summary.crates.runtime.length + ' runtime crates for ' +
    summary.targets.map(item => item.target).join(', ') + '; notices sha256 ' + summary.inputs.notices);
  return 0;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  run(process.argv.slice(2)).then(code => { process.exitCode = code; }, error => {
    console.error('native-inventory-rust-notices: ' + error.message);
    process.exitCode = 1;
  });
}
