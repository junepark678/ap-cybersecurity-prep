// Invoke the pinned CLI from the app root on every platform, including Windows.
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

const mode = process.argv[2];
if (!['dev', 'release'].includes(mode) || process.argv.length !== 3) {
  throw new Error('usage: node scripts/build-desktop.mjs dev|release');
}
const toolchain = readFileSync('src-tauri/rust-toolchain.toml', 'utf8').match(/^channel\s*=\s*"([^"]+)"/m)?.[1];
if (!toolchain) throw new Error('Missing Rust toolchain pin');
const cli = createRequire(import.meta.url).resolve('@tauri-apps/cli/tauri.js');
const args = ['build'];
if (mode === 'dev') args.push('--no-bundle', '--config', 'src-tauri/tauri.dev.conf.json');
else {
  // No updater needs Tauri's bundle-type patch. AppImage tooling can still
  // rewrite the ELF search path, so scan the executable from each payload.
  args.push('--no-binary-patching');
  if (process.platform === 'darwin') args.push('--target', 'universal-apple-darwin');
}
const result = spawnSync(process.execPath, [cli, ...args, '--', '--locked'], {
  stdio: 'inherit', env: { ...process.env, RUSTUP_TOOLCHAIN: toolchain },
});
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
