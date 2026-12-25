// Config freeze for the Tauri desktop shell (ADR 0002 sections 3, 4, 5 and 9).
//
// Fails when the committed shell configuration drifts from what the record
// rules: the identifier and storage-scoping settings that decide where
// attempts live, the policy string, the one capability, the commands the page
// may call, the window and the title. Reads files only; needs no build, no cargo and no network.
//
// Usage: node scripts/check-desktop-config.mjs [appDir]
// Exit 0 when clean, 1 with one line per finding otherwise.

import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import { ANDROID_COMMANDS } from './check-android-config.mjs';

export const IDENTIFIER = 'dev.apcyprep.practice';
export const DEV_IDENTIFIER = 'dev.apcyprep.practice.dev';
export const PRODUCT_NAME = 'Practice Exam';
export const ZOOM_PERMISSION = 'core:webview:allow-set-webview-zoom';
/** The desktop shell's own commands (ADR 0010 section 3.7). Android's are pinned in check-android-config.mjs. */
export const TRAINER_COMMANDS = [
  'trainer_private_list',
  'trainer_private_read',
  'trainer_private_append',
  'trainer_private_replace',
  'trainer_folder_status',
  'trainer_folder_pick',
  'trainer_folder_forget',
  'trainer_folder_list',
  'trainer_folder_read',
  'trainer_folder_append',
  'trainer_folder_replace',
  'trainer_device_info',
  'trainer_keep_awake',
];
export const PERMISSIONS = [ZOOM_PERMISSION, ...TRAINER_COMMANDS.map((name) => `allow-${name.replaceAll('_', '-')}`)];
/** Key of the window title in the text catalogue under `src/text/`. */
export const CATALOGUE_TITLE_ID = 'windowTitle';
/** Keys that would move the webview data folder, and so strand stored attempts. */
const STORAGE_KEYS = ['dataDirectory', 'profileIdentifier', 'dataStoreIdentifier'];
const SHELL_PINS = {
  serde: '=1.0.230',
  tauri: '=2.13.1',
  'tauri-plugin-single-instance': '=2.5.5',
  'tauri-build': '=2.8.1',
  // Linux only, already in the tree through tauri; used by src/platform.rs.
  gtk: '=0.19.0',
  webkit2gtk: '=3.1.0',
};
const TOOLCHAIN = '1.100.1';

const readText = (path) => readFileSync(path, 'utf8');

function readJson(path, errors, label) {
  try {
    const data = JSON.parse(readText(path));
    if (data === null || typeof data !== 'object' || Array.isArray(data)) {
      errors.push(`${label}: expected a JSON object`);
      return null;
    }
    return data;
  } catch (error) {
    errors.push(`${label}: cannot read or parse (${error.code ?? error.message})`);
    return null;
  }
}

/** Every key at any depth. */
function* keysDeep(value) {
  if (Array.isArray(value)) {
    for (const item of value) yield* keysDeep(item);
  } else if (value && typeof value === 'object') {
    for (const [key, inner] of Object.entries(value)) {
      yield key;
      yield* keysDeep(inner);
    }
  }
}

/** RFC 7396 merge patch, which is how Tauri applies `--config`. */
export function mergePatch(base, patch) {
  if (patch === null || typeof patch !== 'object' || Array.isArray(patch)) return patch;
  const out = base && typeof base === 'object' && !Array.isArray(base) ? { ...base } : {};
  for (const [key, value] of Object.entries(patch)) {
    if (value === null) delete out[key];
    else out[key] = mergePatch(out[key], value);
  }
  return out;
}

const decodeEntities = (text) =>
  text
    .replace(/&quot;/g, '"')
    .replace(/&#x27;|&#39;|&apos;/g, "'")
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&amp;/g, '&');

/** The policy meta tag, the first fetchable element, and the document title. */
export function readHtml(html) {
  const metas = [...html.matchAll(/<meta\b[^>]*>/gi)].map((m) => ({ tag: m[0], index: m.index }));
  const policy = metas.filter(({ tag }) => /http-equiv\s*=\s*["']?content-security-policy["']?/i.test(tag));
  const content = (tag) => {
    const match = /\bcontent\s*=\s*(?:"([^"]*)"|'([^']*)')/i.exec(tag);
    return match ? decodeEntities(match[1] ?? match[2]) : null;
  };
  const fetchable = /<(?:script|link|img|iframe|object|embed|style|audio|video|source|base)\b/i.exec(html);
  const title = /<title\b[^>]*>([\s\S]*?)<\/title>/i.exec(html);
  return {
    policies: policy.map(({ tag }) => content(tag)),
    policyIndex: policy[0]?.index ?? -1,
    fetchableIndex: fetchable?.index ?? -1,
    title: title ? decodeEntities(title[1]).trim() : null,
  };
}

/** The window title string in the text catalogue (`src/text/`), or null. */
export function readCatalogueTitle(textDir, id = CATALOGUE_TITLE_ID) {
  if (!existsSync(textDir)) return null;
  const pattern = new RegExp(
    String.raw`(?:^|[\s,{])["'\`]?${id.replace(/\./g, '\\.')}["'\`]?\s*:\s*(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'|\`((?:[^\`\\]|\\.)*)\`)`,
    'm',
  );
  // Development galleries have their own windowTitle and never ship.
  const file = join(textDir, 'catalogue.ts');
  if (existsSync(file)) {
    const match = pattern.exec(readText(file));
    if (match) return (match[1] ?? match[2] ?? match[3]).replace(/\\(["'`\\])/g, '$1');
  }
  return null;
}

function checkWindow(config, errors, label) {
  const windows = config?.app?.windows;
  if (!Array.isArray(windows) || windows.length !== 1) {
    errors.push(`${label}: app.windows must hold exactly one window`);
    return null;
  }
  const [win] = windows;
  const want = {
    label: 'main',
    create: false,
    width: 1280,
    height: 768,
    minWidth: 960,
    minHeight: 540,
    center: true,
    decorations: true,
    preventOverflow: true,
    resizable: true,
    maximizable: true,
    fullscreen: false,
    maximized: false,
    theme: 'Light',
    devtools: false,
    zoomHotkeysEnabled: true,
  };
  for (const [key, value] of Object.entries(want)) {
    if (win[key] !== value) errors.push(`${label}: window ${key} must be ${JSON.stringify(value)}, found ${JSON.stringify(win[key])}`);
  }
  return win;
}

function checkFrozen(config, errors, label) {
  for (const key of keysDeep(config)) {
    if (STORAGE_KEYS.includes(key)) errors.push(`${label}: ${key} is forbidden; it moves the webview data folder (ADR 0002 section 4)`);
  }
  if (config?.app?.withGlobalTauri !== false) errors.push(`${label}: app.withGlobalTauri must be false`);
  for (const key of ['assetProtocol', 'freezePrototype', 'dangerousDisableAssetCspModification', 'devCsp']) {
    if (config?.app?.security && key in config.app.security) errors.push(`${label}: app.security.${key} must stay at its default`);
  }
  if (config?.build?.frontendDist !== '../dist') errors.push(`${label}: build.frontendDist must be "../dist"`);
  for (const key of ['devUrl', 'beforeDevCommand', 'beforeBuildCommand', 'beforeBundleCommand']) {
    if (config?.build && key in config.build) errors.push(`${label}: build.${key} is forbidden; the scripts order the steps`);
  }
  const caps = config?.app?.security?.capabilities;
  if (caps !== undefined && JSON.stringify(caps) !== '["main"]') errors.push(`${label}: app.security.capabilities must be absent or ["main"]`);
  if (config?.plugins && Object.keys(config.plugins).length > 0) errors.push(`${label}: plugins must be empty (the page calls no plugin)`);
  if (config?.bundle?.createUpdaterArtifacts) errors.push(`${label}: no updater artifacts (ADR 0002 section 8)`);
}

function checkCapabilities(dir, errors) {
  if (!existsSync(dir)) {
    errors.push('capabilities/: missing');
    return;
  }
  const names = readdirSync(dir).sort();
  // android.json applies to Android only; check-android-config.mjs pins all of it.
  const desktop = names.filter((name) => name !== 'android.json');
  if (desktop.length !== 1 || desktop[0] !== 'main.json') {
    errors.push(`capabilities/ must hold exactly main.json, found [${names.join(', ')}]`);
    if (!names.includes('main.json')) return;
  }
  const capability = readJson(join(dir, 'main.json'), errors, 'capabilities/main.json');
  if (!capability) return;
  const allowed = new Set(['$schema', 'identifier', 'description', 'windows', 'permissions']);
  for (const key of Object.keys(capability)) {
    if (!allowed.has(key)) errors.push(`capabilities/main.json: unexpected key ${key}`);
  }
  if (JSON.stringify(capability.windows) !== '["main"]') errors.push('capabilities/main.json: windows must be exactly ["main"]');
  if (JSON.stringify(capability.permissions) !== JSON.stringify(PERMISSIONS)) {
    errors.push(`capabilities/main.json: permissions must be exactly [${PERMISSIONS.join(', ')}]`);
  }
}

/**
 * The commands are named in three places in the crate: declared in build.rs (so that each needs a permission),
 * defined with `#[tauri::command]` and registered with `generate_handler!`. All three must be the pinned list.
 */
function checkCommands(tauriDir, errors) {
  const source = join(tauriDir, 'src');
  const files = existsSync(source) ? readdirSync(source, { recursive: true }).filter((name) => name.endsWith('.rs')) : [];
  const code = (path) => readText(path).replace(/\/\/.*$/gm, '');
  const rust = files.map((name) => code(join(source, name))).join('\n');
  const build = join(tauriDir, 'build.rs');
  const declared = existsSync(build)
    ? [...code(build).matchAll(/const COMMANDS[^=]*=\s*&\[([^\]]*)\]/g)].flatMap((m) => [...m[1].matchAll(/"([^"]*)"/g)].map((s) => s[1]))
    : [];
  const attribute = /#\[(?:tauri::)?command\b[^\]]*\]\s*(?:#\[[^\]]*\]\s*)*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?fn\s+(\w+)/g;
  const found = {
    'declared in build.rs': declared,
    'defined under src/': [...rust.matchAll(attribute)].map((m) => m[1]),
    'registered with generate_handler!': [...rust.matchAll(/generate_handler!\s*\[([^\]]*)\]/g)]
      .flatMap((m) => m[1].split(',').map((item) => item.trim().split('::').pop()).filter(Boolean)),
  };
  const pinned = JSON.stringify([...TRAINER_COMMANDS, ...ANDROID_COMMANDS].sort());
  for (const [where, names] of Object.entries(found)) {
    if (JSON.stringify([...names].sort()) !== pinned) {
      errors.push(`commands ${where} must be exactly the pinned list, found [${names.join(', ')}]`);
    }
  }
}

function checkCargo(tauriDir, errors) {
  const cargoPath = join(tauriDir, 'Cargo.toml');
  if (!existsSync(cargoPath)) return void errors.push('Cargo.toml: missing');
  const lines = readText(cargoPath).split('\n').map((line) => line.replace(/#.*$/, '').trim());
  const text = lines.join('\n');
  if (/devtools/.test(text)) errors.push('Cargo.toml: the devtools feature must never be enabled');
  const sections = new Map();
  let current = null;
  for (const line of lines) {
    const header = /^\[(.+)\]$/.exec(line);
    if (header) sections.set((current = header[1]), []);
    else if (current && line) sections.get(current).push(line);
  }
  const linuxSection = `target.'cfg(target_os = "linux")'.dependencies`;
  const dependencySections = [
    ['dependencies', ['serde', 'tauri', 'tauri-plugin-single-instance']],
    ['build-dependencies', ['tauri-build']],
    [linuxSection, ['gtk', 'webkit2gtk']],
  ];
  for (const header of sections.keys()) {
    if (/dependencies/.test(header) && !dependencySections.some(([name]) => name === header)) {
      errors.push(`Cargo.toml: unexpected dependency table [${header}]`);
    }
  }
  for (const [section, wanted] of dependencySections) {
    const found = (sections.get(section) ?? []).map((line) => /^([\w-]+)\s*=/.exec(line)?.[1]).filter(Boolean);
    if (JSON.stringify([...found].sort()) !== JSON.stringify([...wanted].sort())) {
      errors.push(`Cargo.toml: [${section}] must hold exactly [${wanted.join(', ')}], found [${found.join(', ')}]`);
    }
    for (const name of wanted) {
      const line = (sections.get(section) ?? []).find((l) => l.startsWith(`${name} `) || l.startsWith(`${name}=`));
      if (line && !line.includes(`"${SHELL_PINS[name]}"`)) errors.push(`Cargo.toml: ${name} must be pinned to "${SHELL_PINS[name]}"`);
    }
  }
  const toolchainPath = join(tauriDir, 'rust-toolchain.toml');
  if (!existsSync(toolchainPath) || !new RegExp(`channel\\s*=\\s*"${TOOLCHAIN.replace(/\./g, '\\.')}"`).test(readText(toolchainPath))) {
    errors.push(`rust-toolchain.toml: channel must be "${TOOLCHAIN}"`);
  }
  if (!existsSync(join(tauriDir, 'Cargo.lock'))) errors.push('Cargo.lock: missing (it is committed and every cargo call uses --locked)');
}

/**
 * @param {{ appDir: string, htmlFiles?: string[], titleId?: string }} options
 * @returns {{ ok: boolean, errors: string[] }}
 */
export function checkDesktopConfig({ appDir, htmlFiles = ['index.html'], titleId = CATALOGUE_TITLE_ID }) {
  const errors = [];
  const manifest = readJson(join(appDir, 'package.json'), errors, 'package.json');
  if (manifest?.devDependencies?.['@tauri-apps/cli'] !== '2.13.1') errors.push('package.json: pin @tauri-apps/cli to 2.13.1');
  if (manifest?.packageManager !== 'pnpm@12.29.0') errors.push('package.json: pin pnpm to 12.29.0');
  const nodeVersion = join(appDir, '.node-version');
  if (!existsSync(nodeVersion) || readText(nodeVersion).trim() !== '26.15.0') errors.push('.node-version: pin Node to 26.15.0');
  const tauriDir = join(appDir, 'src-tauri');
  for (const file of existsSync(tauriDir) ? readdirSync(tauriDir) : []) {
    // The Android overlay is checked by check-android-config.mjs.
    if (['tauri.conf.json', 'tauri.dev.conf.json', 'tauri.android.conf.json'].includes(file)) continue;
    if (/^tauri(?:\..+)?\.conf\.json5?$/i.test(file) || /^tauri(?:\..+)?\.toml$/i.test(file)) {
      errors.push(`${file}: unexpected Tauri configuration override`);
    }
  }
  const base = readJson(join(tauriDir, 'tauri.conf.json'), errors, 'tauri.conf.json');
  const overlay = readJson(join(tauriDir, 'tauri.dev.conf.json'), errors, 'tauri.dev.conf.json');

  if (base) {
    if (base.identifier !== IDENTIFIER) errors.push(`tauri.conf.json: identifier must be ${IDENTIFIER}, found ${JSON.stringify(base.identifier)}`);
    if (base.productName !== PRODUCT_NAME) errors.push(`tauri.conf.json: productName must be ${PRODUCT_NAME}`);
    checkFrozen(base, errors, 'tauri.conf.json');
    if (base.bundle?.active !== false || Object.hasOwn(base.bundle, 'targets')) {
      errors.push('tauri.conf.json: Tauri bundling must be disabled');
    }
    if (['linux', 'macOS', 'windows'].some(key => Object.hasOwn(base.bundle ?? {}, key))) {
      errors.push('tauri.conf.json: platform bundle options are forbidden');
    }
    const win = checkWindow(base, errors, 'tauri.conf.json');

    const csp = base.app?.security?.csp;
    if (typeof csp !== 'string' || csp === '') errors.push('tauri.conf.json: app.security.csp must be the policy string');
    const catalogueTitle = readCatalogueTitle(join(appDir, 'src', 'text'), titleId);
    if (catalogueTitle === null) errors.push(`src/text/: no ${titleId} entry for the window title`);
    else if (win && win.title !== catalogueTitle) errors.push(`window title ${JSON.stringify(win?.title)} differs from the catalogue ${JSON.stringify(catalogueTitle)}`);
    if (win && win.title !== PRODUCT_NAME) errors.push(`tauri.conf.json: window title must be ${PRODUCT_NAME}`);

    for (const file of htmlFiles) {
      const path = join(appDir, file);
      if (!existsSync(path)) {
        errors.push(`${file}: missing`);
        continue;
      }
      const html = readHtml(readText(path));
      if (html.policies.length !== 1) errors.push(`${file}: must carry exactly one policy meta tag, found ${html.policies.length}`);
      else if (html.policies[0] !== csp) errors.push(`${file}: policy meta tag differs from tauri.conf.json app.security.csp`);
      if (html.policyIndex >= 0 && html.fetchableIndex >= 0 && html.fetchableIndex < html.policyIndex) {
        errors.push(`${file}: a fetchable element precedes the policy meta tag`);
      }
      if (html.title !== (win?.title ?? null)) errors.push(`${file}: <title> ${JSON.stringify(html.title)} differs from the window title`);
    }
  }

  if (overlay) {
    const keys = Object.keys(overlay).sort();
    if (JSON.stringify(keys) !== '["identifier","productName"]') {
      errors.push(`tauri.dev.conf.json: may set only identifier and productName, found [${keys.join(', ')}]`);
    }
    if (overlay.identifier !== DEV_IDENTIFIER) errors.push(`tauri.dev.conf.json: identifier must be ${DEV_IDENTIFIER}`);
    if (typeof overlay.productName !== 'string' || !overlay.productName.startsWith(`${PRODUCT_NAME} `) || overlay.productName === PRODUCT_NAME) {
      errors.push(`tauri.dev.conf.json: productName must be "${PRODUCT_NAME}" plus a suffix`);
    }
    if (base) {
      const merged = mergePatch(base, overlay);
      checkFrozen(merged, errors, 'merged dev configuration');
      checkWindow(merged, errors, 'merged dev configuration');
    }
  }

  checkCapabilities(join(tauriDir, 'capabilities'), errors);
  checkCommands(tauriDir, errors);
  checkCargo(tauriDir, errors);
  return { ok: errors.length === 0, errors };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const appDir = resolve(process.argv[2] ?? join(dirname(fileURLToPath(import.meta.url)), '..'));
  const { ok, errors } = checkDesktopConfig({ appDir });
  for (const error of errors) console.error(`check-desktop-config: ${error}`);
  console.log(ok ? 'check-desktop-config: ok' : `check-desktop-config: ${errors.length} finding(s)`);
  process.exit(ok ? 0 : 1);
}
