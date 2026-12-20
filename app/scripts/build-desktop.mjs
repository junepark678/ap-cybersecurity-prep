// Invoke the pinned CLI from the app root.
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';

if (process.argv[2] !== 'dev' || process.argv.length !== 3) {
  throw new Error('usage: node scripts/build-desktop.mjs dev');
}
const toolchain = readFileSync('src-tauri/rust-toolchain.toml', 'utf8').match(/^channel\s*=\s*"([^"]+)"/m)?.[1];
if (!toolchain) throw new Error('Missing Rust toolchain pin');
const cli = createRequire(import.meta.url).resolve('@tauri-apps/cli/tauri.js');
const args = ['build', '--no-bundle', '--config', 'src-tauri/tauri.dev.conf.json'];
const result = spawnSync(process.execPath, [cli, ...args, '--', '--locked'], {
  stdio: 'inherit', env: { ...process.env, RUSTUP_TOOLCHAIN: toolchain },
});
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
