import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { appendFileSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

const pin = readFileSync('src-tauri/rust-toolchain.toml', 'utf8');
const channel = pin.match(/^channel\s*=\s*"(\d+\.\d+\.\d+)"/m)?.[1];
assert.equal(channel, '1.100.1');
assert.equal(process.versions.node, '26.15.0');
assert.equal(JSON.parse(readFileSync('package.json')).packageManager, 'pnpm@12.29.0');

const targets = process.platform === 'darwin' ? ['--target', 'aarch64-apple-darwin,x86_64-apple-darwin'] : [];
execFileSync('rustup', ['toolchain', 'install', channel, '--profile', 'minimal',
  '--component', 'rustfmt,clippy', ...targets], { stdio: 'inherit' });
const cache = process.platform === 'win32' ? process.env.LOCALAPPDATA
  : process.platform === 'darwin' ? join(homedir(), 'Library/Caches')
  : process.env.XDG_CACHE_HOME || join(homedir(), '.cache');
appendFileSync(process.env.GITHUB_ENV, 'RUSTUP_TOOLCHAIN=' + channel + '\n');
appendFileSync(process.env.GITHUB_ENV, 'APCY_RUST_NOTICES=' + join(process.env.RUNNER_TEMP, 'rust-notices.txt') + '\n');
appendFileSync(process.env.GITHUB_OUTPUT,
  'node=' + process.versions.node + '\npnpm=12.29.0\ntools=' + join(cache, 'tauri') + '\n');
