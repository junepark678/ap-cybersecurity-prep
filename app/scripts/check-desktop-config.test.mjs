// Unit test for check-desktop-config.mjs: the committed shell files pass, and
// every seeded drift is reported. Run with `pnpm test:desktop`.

import assert from 'node:assert/strict';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

import { checkDesktopConfig, mergePatch, readCatalogueTitle, readHtml } from './check-desktop-config.mjs';

const appDir = join(dirname(fileURLToPath(import.meta.url)), '..');
const shipped = join(appDir, 'src-tauri');
const CSP = JSON.parse(readFileSync(join(shipped, 'tauri.conf.json'), 'utf8')).app.security.csp;

const indexHtml = (csp = CSP, title = 'Practice Exam') => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="${csp}">
<title>${title}</title>
<link rel="stylesheet" href="app.css">
<script src="exams/catalog.js"></script>
<script src="app.js"></script>
</head>
<body></body>
</html>
`;

/** A scratch app folder holding the committed shell files and a synthetic page and catalogue. */
function makeRoot(t) {
  const root = mkdtempSync(join(tmpdir(), 'apcy-desktop-config-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  mkdirSync(join(root, 'src-tauri', 'capabilities'), { recursive: true });
  for (const file of ['package.json', '.node-version']) cpSync(join(appDir, file), join(root, file));
  for (const file of ['tauri.conf.json', 'tauri.dev.conf.json', 'Cargo.toml', 'rust-toolchain.toml', 'capabilities/main.json', 'build.rs', 'src']) {
    cpSync(join(shipped, file), join(root, 'src-tauri', file), { recursive: true });
  }
  writeFileSync(join(root, 'src-tauri', 'Cargo.lock'), '# stand-in\n');
  mkdirSync(join(root, 'src', 'text'), { recursive: true });
  writeFileSync(join(root, 'src', 'text', 'catalogue.ts'), "export const text = {\n  windowTitle: 'Practice Exam',\n  other: 'x',\n};\n");
  writeFileSync(join(root, 'index.html'), indexHtml());
  return root;
}

const edit = (root, rel, change) => {
  const path = join(root, rel);
  const text = readFileSync(path, 'utf8');
  const next = change(text);
  assert.notEqual(next, text, `seed for ${rel} changed nothing`);
  writeFileSync(path, next);
};
const editJson = (root, rel, change) =>
  edit(root, rel, (text) => {
    const json = JSON.parse(text);
    change(json);
    return `${JSON.stringify(json, null, 2)}\n`;
  });

test('the committed shell files pass against a synthetic page and catalogue', (t) => {
  const result = checkDesktopConfig({ appDir: makeRoot(t) });
  assert.deepEqual(result.errors, []);
  assert.equal(result.ok, true);
});

test('the real app folder passes once the page and catalogue exist', { skip: !existsSync(join(appDir, 'index.html')) || !existsSync(join(appDir, 'src', 'text')) }, () => {
  const result = checkDesktopConfig({ appDir });
  assert.deepEqual(result.errors, []);
});

// [name, seed, text the report must contain]
const seeds = [
  ['an additional bundle target', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.bundle.targets = ['deb'])), 'Tauri bundling must be disabled'],
  ['platform bundle options in the base config', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.bundle.windows = {})), 'platform bundle options are forbidden'],
  ['a floating CLI', (r) => editJson(r, 'package.json', (p) => (p.devDependencies['@tauri-apps/cli'] = '^2.13.1')), 'pin @tauri-apps/cli'],
  ['another pnpm version', (r) => editJson(r, 'package.json', (p) => (p.packageManager = 'pnpm@12.28.0')), 'pin pnpm'],
  ['another Node version', (r) => edit(r, '.node-version', () => '26.14.0'), 'pin Node'],
  ['a different identifier', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.identifier = 'dev.apcyprep.other')), 'identifier must be dev.apcyprep.practice'],
  ['a dataDirectory', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.windows[0].dataDirectory = 'data')), 'dataDirectory is forbidden'],
  ['a profileIdentifier', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.windows[0].profileIdentifier = Array(16).fill(1))), 'profileIdentifier is forbidden'],
  ['a dataStoreIdentifier', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.windows[0].dataStoreIdentifier = Array(16).fill(1))), 'dataStoreIdentifier is forbidden'],
  ['a dataDirectory in the dev overlay', (r) => editJson(r, 'src-tauri/tauri.dev.conf.json', (c) => (c.app = { windows: [{ dataDirectory: 'x' }] })), 'dataDirectory is forbidden'],
  ['a CSP string that differs from the meta tag', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.security.csp = `${c.app.security.csp}; frame-src 'none'`)), 'policy meta tag differs'],
  ['a meta tag that differs from the CSP string', (r) => edit(r, 'index.html', (t) => t.replace("'none'; script-src", "'self'; script-src")), 'policy meta tag differs'],
  ['no policy meta tag', (r) => edit(r, 'index.html', (t) => t.replace(/<meta http-equiv[^>]*>\n/, '')), 'exactly one policy meta tag'],
  ['a script before the policy meta tag', (r) => edit(r, 'index.html', (t) => t.replace('<meta http-equiv', '<script src="a.js"></script>\n<meta http-equiv')), 'precedes the policy meta tag'],
  ['a second capability file', (r) => writeFileSync(join(r, 'src-tauri/capabilities/extra.json'), '{"identifier":"extra","windows":["main"],"permissions":[]}'), 'exactly main.json'],
  ['a second permission', (r) => editJson(r, 'src-tauri/capabilities/main.json', (c) => c.permissions.push('core:window:allow-close')), 'permissions must be exactly'],
  ['a command without its permission', (r) => editJson(r, 'src-tauri/capabilities/main.json', (c) => c.permissions.pop()), 'permissions must be exactly'],
  ['a command added under src/', (r) => writeFileSync(join(r, 'src-tauri/src/extra.rs'), '#[tauri::command(async)]\npub async fn read_anything() {}\n'), 'defined under src/'],
  ['a command added to the handler', (r) => edit(r, 'src-tauri/src/trainer/mod.rs', (t) => t.replace('trainer_keep_awake,\n', 'trainer_keep_awake,\n            read_anything,\n')), 'registered with generate_handler!'],
  ['a command added to build.rs', (r) => edit(r, 'src-tauri/build.rs', (t) => t.replace('"trainer_keep_awake",', '"trainer_keep_awake",\n    "read_anything",')), 'declared in build.rs'],
  ['a command no longer declared', (r) => edit(r, 'src-tauri/build.rs', (t) => t.replace(/^ *"trainer_folder_pick",\n/m, '')), 'declared in build.rs'],
  ['an unpinned serde', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => t.replace('"=1.0.230"', '"1"')), 'serde must be pinned'],
  ['an object permission with a scope', (r) => editJson(r, 'src-tauri/capabilities/main.json', (c) => (c.permissions = [{ identifier: 'core:webview:allow-set-webview-zoom', allow: [] }])), 'permissions must be exactly'],
  ['a capability for every window', (r) => editJson(r, 'src-tauri/capabilities/main.json', (c) => (c.windows = ['*'])), 'windows must be exactly'],
  ['a remote capability', (r) => editJson(r, 'src-tauri/capabilities/main.json', (c) => (c.remote = { urls: ['https://example.com'] })), 'unexpected key remote'],
  ['withGlobalTauri true', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.withGlobalTauri = true)), 'withGlobalTauri must be false'],
  ['a window title that differs from the catalogue', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.windows[0].title = 'Mock Exam')), 'differs from the catalogue'],
  ['a catalogue title that differs from the window', (r) => edit(r, 'src/text/catalogue.ts', (t) => t.replace("windowTitle: 'Practice Exam'", "windowTitle: 'Mock Exam'")), 'differs from the catalogue'],
  ['no catalogue title', (r) => edit(r, 'src/text/catalogue.ts', (t) => t.replace('windowTitle', 'otherTitle')), 'no windowTitle entry'],
  ['an index.html title that differs', (r) => edit(r, 'index.html', (t) => t.replace('<title>Practice Exam</title>', '<title>Mock Exam</title>')), '<title>'],
  ['devtools on', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.windows[0].devtools = true)), 'devtools must be false'],
  ['zoom hotkeys off', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.windows[0].zoomHotkeysEnabled = false)), 'zoomHotkeysEnabled'],
  ['a smaller minimum width', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.windows[0].minWidth = 800)), 'minWidth'],
  ['a window created from config at startup', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => delete c.app.windows[0].create), 'create'],
  ['a second window', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => c.app.windows.push({ label: 'two' })), 'exactly one window'],
  ['a devUrl', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.build.devUrl = 'http://localhost:5173')), 'devUrl'],
  ['a beforeBuildCommand', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.build.beforeBuildCommand = 'pnpm build')), 'beforeBuildCommand'],
  ['another frontendDist', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.build.frontendDist = '../src')), 'frontendDist'],
  ['an enabled asset protocol', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.app.security.assetProtocol = { enable: true })), 'assetProtocol'],
  ['a plugin section', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.plugins = { fs: {} })), 'plugins must be empty'],
  ['updater artifacts', (r) => editJson(r, 'src-tauri/tauri.conf.json', (c) => (c.bundle.createUpdaterArtifacts = true)), 'updater'],
  ['a different dev identifier', (r) => editJson(r, 'src-tauri/tauri.dev.conf.json', (c) => (c.identifier = 'dev.apcyprep.practice')), 'identifier must be dev.apcyprep.practice.dev'],
  ['a dev overlay with no suffix', (r) => editJson(r, 'src-tauri/tauri.dev.conf.json', (c) => (c.productName = 'Practice Exam')), 'plus a suffix'],
  ['a dev overlay that sets more than two keys', (r) => editJson(r, 'src-tauri/tauri.dev.conf.json', (c) => (c.build = { devUrl: 'http://localhost:1' })), 'only identifier and productName'],
  ['the devtools cargo feature', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => t.replace('features = [] }\ntauri-plugin', 'features = ["devtools"] }\ntauri-plugin')), 'devtools feature'],
  ['a second plugin', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => t.replace('tauri-plugin-single-instance = "=2.5.5"', 'tauri-plugin-single-instance = "=2.5.5"\ntauri-plugin-fs = "2"')), '[dependencies] must hold exactly'],
  ['a second Linux-only dependency', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => t.replace('webkit2gtk = "=3.1.0"', 'webkit2gtk = "=3.1.0"\nreqwest = "0.12"')), 'must hold exactly [gtk, webkit2gtk]'],
  ['an unexpected target dependency table', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => `${t}\n[target.'cfg(windows)'.dependencies]\nwinreg = "0.55"\n`), 'unexpected dependency table'],
  ['an unpinned webkit2gtk', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => t.replace('"=3.1.0"', '"3"')), 'webkit2gtk must be pinned'],
  ['an unpinned gtk', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => t.replace('"=0.19.0"', '"0.19"')), 'gtk must be pinned'],
  ['an unpinned tauri', (r) => edit(r, 'src-tauri/Cargo.toml', (t) => t.replace('"=2.13.1"', '"2"')), 'tauri must be pinned'],
  ['another toolchain', (r) => edit(r, 'src-tauri/rust-toolchain.toml', (t) => t.replace('1.100.1', 'stable')), 'rust-toolchain.toml'],
  ['a missing Cargo.lock', (r) => rmSync(join(r, 'src-tauri/Cargo.lock')), 'Cargo.lock: missing'],
  ['an unparseable configuration', (r) => writeFileSync(join(r, 'src-tauri/tauri.conf.json'), '{ nope'), 'cannot read or parse'],
];

for (const [name, seed, expected] of seeds) {
  test(`fails on seeded drift: ${name}`, (t) => {
    const root = makeRoot(t);
    seed(root);
    const result = checkDesktopConfig({ appDir: root });
    assert.equal(result.ok, false, 'the check must fail');
    assert.ok(
      result.errors.some((line) => line.includes(expected)),
      `expected a finding containing ${JSON.stringify(expected)}, got:\n${result.errors.join('\n')}`,
    );
  });
}

test('an HTML title and meta tag are read with attributes in any order and entity escapes', () => {
  const html = `<meta content='default-src &#39;none&#39;' http-equiv="content-security-policy"><title> A &amp; B </title>`;
  const read = readHtml(html);
  assert.deepEqual(read.policies, ["default-src 'none'"]);
  assert.equal(read.title, 'A & B');
});

test('development gallery titles neither override nor replace the release title', t => {
  const root = makeRoot(t);
  const dir = join(root, 'src', 'text');
  writeFileSync(join(dir, 'block-gallery.ts'), "export const gallery = { windowTitle: 'Content block gallery' };");
  assert.equal(readCatalogueTitle(dir), 'Practice Exam');
  rmSync(join(dir, 'catalogue.ts'));
  assert.equal(readCatalogueTitle(dir), null);
});

test('the catalogue title is found in quoted and bare key forms', (t) => {
  const root = makeRoot(t);
  for (const entry of ["windowTitle: 'T1'", "'windowTitle': \"T1\"", '"windowTitle": `T1`', "windowTitle:\n    'T1'"]) {
    writeFileSync(join(root, 'src', 'text', 'catalogue.ts'), `export const text = {\n  ${entry},\n};\n`);
    assert.equal(readCatalogueTitle(join(root, 'src', 'text')), 'T1', entry);
  }
  assert.equal(readCatalogueTitle(join(root, 'nowhere')), null);
});

test('merge patch follows RFC 7396', () => {
  assert.deepEqual(mergePatch({ a: 1, b: { c: 2, d: 3 }, e: [1] }, { b: { c: null, f: 4 }, e: [2] }), { a: 1, b: { d: 3, f: 4 }, e: [2] });
});

for (const file of ['tauri.windows.conf.json', 'tauri.macos.conf.json5', 'tauri.linux.conf.json',
  'Tauri.windows.toml', 'Tauri.toml', 'tauri.conf.json5']) {
  test(`reject unreviewed configuration ${file}`, t => {
    const root = makeRoot(t);
    writeFileSync(join(root, 'src-tauri', file), '{"identifier":"dev.example.other"}');
    assert.ok(checkDesktopConfig({ appDir: root }).errors.some(error => error.includes(file)));
  });
}

for (const file of ['tauri.conf.json', 'tauri.dev.conf.json', 'capabilities/main.json']) {
  test(`require an object in ${file}`, t => {
    const root = makeRoot(t);
    for (const value of [null, false, 0, '', []]) {
      writeFileSync(join(root, 'src-tauri', file), JSON.stringify(value));
      assert.ok(checkDesktopConfig({ appDir: root }).errors.includes(`${file}: expected a JSON object`));
    }
  });
}
