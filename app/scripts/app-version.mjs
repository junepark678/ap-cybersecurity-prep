// The version the app shows and writes into its `device` record (#606), the same for both apps: the version in
// tauri.conf.json, the time of the commit in minutes, which is the APK's version code, and the commit.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const app = resolve(import.meta.dirname, '..');

/** `<commit time in seconds> <commit>`, which a build from exported files is told in APCY_COMMIT. */
function commit(env) {
  if (env.APCY_COMMIT) return env.APCY_COMMIT;
  try {
    return execFileSync('git', ['log', '-1', '--format=%ct %H'], { cwd: app, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return null;
  }
}

/** At most 32 characters, as the record allows. */
export function appVersion(release, env = process.env, found = release ? commit(env) : null) {
  const { version } = JSON.parse(readFileSync(resolve(app, 'src-tauri/tauri.conf.json'), 'utf8'));
  if (!release) return `${version} (development)`;
  if (!found) {
    console.warn('build: this release is made outside git and without APCY_COMMIT, so it does not say which build it is');
    return `${version} (unknown build)`;
  }
  const [, seconds, hash] = /^(\d+) ([0-9a-f]{40})$/.exec(found) ?? [];
  if (!hash) throw new Error(`APCY_COMMIT is not "<seconds> <commit>": ${found}`);
  return `${version}-${env.APCY_VERSION_CODE || Math.floor(seconds / 60)} (${hash.slice(0, 7)})`;
}
