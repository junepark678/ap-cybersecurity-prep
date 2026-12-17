// The isolated profile of a smoke run (ADR 0002 sections 4 and 7).
//
// The app is started with a home folder, data, config, cache and runtime
// folders that exist only for this run, under the system temporary folder. Its
// webview data therefore lands in `<data>/<identifier>/`, never in the
// developer's own profile, and a download goes to the profile's Downloads
// folder. The run also refuses to start unless the identifier is the
// development one, so a release build cannot be pointed at real attempts.

import { chmodSync, existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { basename, isAbsolute, join, relative, resolve } from 'node:path';

import { TOKEN_VAR } from './procfs.mjs';

export const RELEASE_IDENTIFIER = 'dev.apcyprep.practice';
export const DEV_IDENTIFIER = 'dev.apcyprep.practice.dev';

/** The real user's data root, before any override: where a stray write would land. */
export function realDataRoot(env = process.env) {
  return env.XDG_DATA_HOME && isAbsolute(env.XDG_DATA_HOME) ? env.XDG_DATA_HOME : join(homedir(), '.local', 'share');
}

/** Names of the app data folders (release and dev identifiers) present under `root`. */
export function appFoldersIn(root) {
  if (!existsSync(root)) return [];
  return readdirSync(root).filter((name) => name === RELEASE_IDENTIFIER || name.startsWith(`${RELEASE_IDENTIFIER}.`)).sort();
}

export function isInside(parent, child) {
  const rel = relative(resolve(parent), resolve(child));
  return rel !== '' && !rel.startsWith('..') && !isAbsolute(rel);
}

/**
 * Create the profile folders and the environment the app is launched with.
 *
 * @param {{identifier: string, token: string, base?: string, platform?: string, inherit?: NodeJS.ProcessEnv, requireDev?: boolean}} options
 */
export function createProfile({ identifier, token, base = tmpdir(), platform = process.platform, inherit = process.env, requireDev = true }) {
  if (requireDev && identifier !== DEV_IDENTIFIER) {
    throw new Error(`refusing identifier ${identifier}: the smoke runs the development build (${DEV_IDENTIFIER}) only`);
  }
  if (platform !== 'linux') {
    throw new Error(`the profile is redirected through XDG variables, which exist on Linux only (platform ${platform})`);
  }
  const root = mkdtempSync(join(resolve(base), 'apcy-smoke-'));
  if (isInside(homedir(), root) && !isInside(tmpdir(), root)) {
    rmSync(root, { recursive: true, force: true });
    throw new Error(`refusing a profile inside the real home folder: ${root}`);
  }
  const home = join(root, 'home');
  const dirs = {
    root,
    home,
    data: join(home, '.local', 'share'),
    config: join(home, '.config'),
    cache: join(home, '.cache'),
    downloads: join(home, 'Downloads'),
    runtime: join(root, 'runtime'),
    logs: join(root, 'logs'),
  };
  for (const dir of Object.values(dirs)) mkdirSync(dir, { recursive: true });
  chmodSync(dirs.runtime, 0o700);
  // `dirs::download_dir` reads this file; without it the shell falls back to `$HOME/Downloads`.
  writeFileSync(join(dirs.config, 'user-dirs.dirs'), 'XDG_DOWNLOAD_DIR="$HOME/Downloads"\n');

  const env = {};
  for (const name of ['PATH', 'DISPLAY', 'XAUTHORITY', 'DBUS_SESSION_BUS_ADDRESS', 'LANG', 'LC_ALL', 'TMPDIR']) {
    if (inherit[name] !== undefined) env[name] = inherit[name];
  }
  // Libraries the webview needs to find its own resources are not user data.
  for (const name of ['LD_LIBRARY_PATH', 'GIO_EXTRA_MODULES', 'GST_PLUGIN_SYSTEM_PATH']) {
    if (inherit[name] !== undefined) env[name] = inherit[name];
  }
  Object.assign(env, {
    HOME: dirs.home,
    XDG_DATA_HOME: dirs.data,
    XDG_CONFIG_HOME: dirs.config,
    XDG_CACHE_HOME: dirs.cache,
    XDG_STATE_HOME: join(home, '.local', 'state'),
    XDG_RUNTIME_DIR: dirs.runtime,
    XDG_DOWNLOAD_DIR: dirs.downloads,
    GDK_BACKEND: 'x11',
    NO_AT_BRIDGE: '1',
    LIBGL_ALWAYS_SOFTWARE: inherit.LIBGL_ALWAYS_SOFTWARE ?? '1',
    [TOKEN_VAR]: token,
  });
  const dataFolder = join(dirs.data, identifier);
  return {
    ...dirs,
    identifier,
    token,
    env,
    dataFolder,
    localStorageFile: join(dataFolder, 'localstorage', 'tauri_localhost_0.localstorage'),
    cleanup() {
      rmSync(root, { recursive: true, force: true });
    },
  };
}

/** Throws unless the profile is what the smoke promises: fresh, temporary, and not the real one. */
export function assertIsolated(profile, { realHome = homedir(), realData = realDataRoot() } = {}) {
  const problems = [];
  if (profile.shared) {
    if (profile.identifier !== DEV_IDENTIFIER) problems.push('the data folder is not the development identifier\'s');
    if (basename(profile.dataFolder) !== DEV_IDENTIFIER) problems.push('the data folder name is not the development identifier');
    if (problems.length) throw new Error(`profile is not isolated: ${problems.join('; ')}`);
    return true;
  }
  if (resolve(profile.home) === resolve(realHome)) problems.push('profile HOME is the real home');
  if (resolve(profile.data) === resolve(realData)) problems.push('profile data root is the real data root');
  if (profile.env.HOME !== profile.home) problems.push('HOME is not redirected');
  if (profile.env.XDG_DATA_HOME !== profile.data) problems.push('XDG_DATA_HOME is not redirected');
  if (!isInside(profile.root, profile.data)) problems.push('data root is outside the profile');
  if (profile.identifier === RELEASE_IDENTIFIER) problems.push('the release identifier is in use');
  if (problems.length) throw new Error(`profile is not isolated: ${problems.join('; ')}`);
  return true;
}

/**
 * Windows: the webview data folder and Downloads come from known-folder APIs that no
 * environment variable redirects, so the profile cannot be moved to a temporary folder. The
 * run instead uses the development identifier's own folder under LOCALAPPDATA, which is
 * separate from the release identifier's, and the user's Downloads folder (the run deletes
 * only the export files it created). The caller must say so (`acknowledged`), and the dev
 * folder must not hold data unless the caller asked for it to be reset: the smoke starts
 * from nothing and removes what it made. Intended for a throwaway CI runner.
 */
export function createSharedProfile({ identifier, token, inherit = process.env, base = tmpdir(), acknowledged = false, resetDevData = false }) {
  if (identifier !== DEV_IDENTIFIER) {
    throw new Error(`refusing identifier ${identifier}: the smoke runs the development build (${DEV_IDENTIFIER}) only`);
  }
  if (!acknowledged) {
    throw new Error('this platform cannot redirect its profile; pass --shared-profile to run against the development identifier\'s own folders');
  }
  const localAppData = inherit.LOCALAPPDATA;
  const userProfile = inherit.USERPROFILE;
  if (!localAppData || !userProfile) throw new Error('LOCALAPPDATA and USERPROFILE must be set');
  const root = mkdtempSync(join(resolve(base), 'apcy-smoke-'));
  const dirs = { root, inbox: join(root, 'inbox'), logs: join(root, 'logs') };
  for (const dir of [dirs.inbox, dirs.logs]) mkdirSync(dir, { recursive: true });
  const dataFolder = join(localAppData, identifier);
  if (basename(dataFolder) !== DEV_IDENTIFIER) throw new Error('the data folder is not the development identifier\'s');
  if (existsSync(dataFolder)) {
    if (!resetDevData) {
      rmSync(root, { recursive: true, force: true });
      throw new Error(`${dataFolder} already holds data; pass --reset-dev-profile to delete it before the run`);
    }
    rmSync(dataFolder, { recursive: true, force: true });
  }
  return {
    ...dirs,
    shared: true,
    identifier,
    token,
    env: { ...inherit, [TOKEN_VAR]: token },
    home: userProfile,
    data: localAppData,
    downloads: join(userProfile, 'Downloads'),
    dataFolder,
    localStorageFile: null,
    cleanup() {
      rmSync(root, { recursive: true, force: true });
      if (basename(dataFolder) === DEV_IDENTIFIER) rmSync(dataFolder, { recursive: true, force: true });
    },
  };
}
