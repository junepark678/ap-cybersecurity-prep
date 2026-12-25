import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { copyFile, mkdir, mkdtemp, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';

const script = fileURLToPath(new URL('./check-release-content.mjs', import.meta.url));
test('release requires an entry point and excludes development content at any depth', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release tree-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  const run = () => spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  await mkdir(path.join(root, 'assets'));
  await writeFile(path.join(root, 'assets', 'app.js'), 'console.log("art gallery");');
  assert.match(run().stderr, /index\.html/);
  await writeFile(path.join(root, 'index.html'), '<script src="./assets/app.js"></script>');
  const clean = run();
  assert.equal(clean.status, 0, clean.stderr);
  for (const [name, contents] of [
    ['exam-fixture-8.js', ''],
    ['fx-mini.questions.js', ''],
    ['data.js', 'JSON.parse("{\\"id\\":\\"fx-full\\"}")'],
    ['Gallery.HTML', ''],
    ['app.js.MAP', ''],
    ['chunk.js', '//# sourceMappingURL=data:application/json;base64,e30='],
    ['chunk.css', '/*# sourceMappingURL=style.css.map */'],
    ['catalog.js', 'window.catalog = [{"id":"fixture-short"}]'],
    ['app.js', 'const profile = "fixture-branch/1"'],
    ['app.js', 'const profile = "fixture-paper/1"'],
    ['main.js', 'import("./gallery.js")'],
  ]) {
    const file = name === 'app.js' ? path.join(root, name) : path.join(root, 'assets', name);
    await writeFile(file, contents);
    const result = run();
    assert.equal(result.status, 1, name);
    assert.match(result.stderr, /development|source map/);
    await rm(file);
  }
  await mkdir(path.join(root, 'assets', 'fixtures'));
  assert.match(run().stderr, /development/);
});

test('refuses every file of the Trainer fixture, under the path a release would give it', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release trainer-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<!doctype html>');
  const fixture = fileURLToPath(new URL('../e2e/fixtures/trainer/', import.meta.url));
  const names = (await readdir(fixture, { recursive: true, withFileTypes: true })).filter(entry => entry.isFile())
    .map(entry => path.relative(fixture, path.join(entry.parentPath, entry.name)));
  assert.ok(names.includes(path.join('compiled', 'index.js')));
  for (const name of names) {
    // compiled/ is what would be copied to dist/trainer/.
    const release = path.join(root, 'trainer', name.replace(/^compiled[\\/]/, ''));
    await mkdir(path.dirname(release), { recursive: true });
    await copyFile(path.join(fixture, name), release);
    const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
    assert.equal(result.status, 1, name);
    assert.match(result.stderr, /development|forbidden path/, name);
    await rm(path.join(root, 'trainer'), { recursive: true });
  }
});

test('rejects a release bundle that imports the development-only AB profile definition', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release profile-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<script src="./app.js"></script>');
  const profiles = fileURLToPath(new URL('../src/content/generated/profiles.ts', import.meta.url));
  const entry = path.join(root, 'entry.ts');
  await writeFile(entry, `import { PROFILE_CALCULUS_AB_1 } from ${JSON.stringify(profiles)};\nconsole.log(PROFILE_CALCULUS_AB_1);\n`);
  await build({
    entryPoints: [entry], outfile: path.join(root, 'app.js'), bundle: true, format: 'iife',
    target: 'es2020', minify: true, define: { __APCY_RELEASE__: 'true' }
  });
  const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  assert.equal(result.status, 1, result.stdout);
  assert.match(result.stderr, /development profile in release: calculus-ab\/1/);
});

test('allows a release bundle to import the SAT profile definition', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release SAT profile-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<script src="./app.js"></script>');
  const profiles = fileURLToPath(new URL('../src/content/generated/profiles.ts', import.meta.url));
  const entry = path.join(root, 'entry.ts');
  await writeFile(entry, `import { PROFILE_SAT_1 } from ${JSON.stringify(profiles)};\nconsole.log(PROFILE_SAT_1);\n`);
  await build({ entryPoints: [entry], outfile: path.join(root, 'app.js'), bundle: true, format: 'iife', target: 'es2020', minify: true, define: { __APCY_RELEASE__: 'true' } });
  const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
});

test('allows a non-release profile id used only in a string comparison', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release profile comparison-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<script src="./app.js"></script>');
  await writeFile(path.join(root, 'app.js'), 'if (profile === "sat/1") useSatRouting();');
  const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
});

test('derives newly registered profiles from source and rejects a directly imported profile JSON', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release profile source-'));
  const dist = path.join(root, 'dist');
  const isolated = path.join(root, 'app', 'scripts');
  const registered = path.join(root, 'profiles', 'lab');
  await mkdir(isolated, { recursive: true });
  await mkdir(path.join(root, 'app', 'src', 'content', 'generated'), { recursive: true });
  await copyFile(script, path.join(isolated, 'check-release-content.mjs'));
  await copyFile(fileURLToPath(new URL('./check-no-python-files.mjs', import.meta.url)), path.join(isolated, 'check-no-python-files.mjs'));
  await copyFile(fileURLToPath(new URL('../src/content/generated/profiles.ts', import.meta.url)), path.join(root, 'app', 'src', 'content', 'generated', 'profiles.ts'));
  // Registration follows profiles/<id>.json; use the slash ID path expected by the generator.
  const profilePath = path.join(registered, '1.json');
  const existing = fileURLToPath(new URL('../../profiles/fixture-branch/1.json', import.meta.url));
  const profile = JSON.parse(await readFile(existing, 'utf8'));
  profile.id = 'lab/1';
  await mkdir(registered, { recursive: true });
  await mkdir(path.join(root, 'profiles', 'fixture-branch'), { recursive: true });
  await copyFile(existing, path.join(root, 'profiles', 'fixture-branch', '1.json'));
  await writeFile(profilePath, JSON.stringify(profile));
  t.after(() => rm(root, { recursive: true, force: true }));
  await mkdir(dist);
  await writeFile(path.join(dist, 'index.html'), '<script src="./app.js"></script>');
  const entry = path.join(dist, 'entry.js');
  await writeFile(entry, `import profile from ${JSON.stringify(profilePath)} with { type: 'json' };\nconsole.log(profile);\n`);
  await build({ entryPoints: [entry], outfile: path.join(dist, 'app.js'), bundle: true, format: 'iife', target: 'es2020', minify: true });
  const result = spawnSync(process.execPath, [path.join(isolated, 'check-release-content.mjs'), dist], { encoding: 'utf8' });
  assert.equal(result.status, 1, result.stdout);
  assert.match(result.stderr, /development profile in release: lab\/1/);
});

test('rejects a profile-shaped object whose development ID comes from a variable', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release profile variable-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<script src="./app.js"></script>');
  await writeFile(path.join(root, 'app.js'), [
    `const profileId = 'calculus-ab/1';`,
    `const profile = {id: profileId, subjects: [], scoring: 'test', policies: {}};`
  ].join('\n'));
  const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  assert.equal(result.status, 1, result.stdout);
  assert.match(result.stderr, /development profile in release: calculus-ab\/1/);
});

test('ignores unrelated IDs and ternary values that mention a development profile', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release profile unrelated-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<script src="./app.js"></script>');
  await writeFile(path.join(root, 'app.js'), [
    `const label = {id: 'sat/1', label: 'SAT'};`,
    `const id = active ? 'lab/1' : 'cyber/1';`,
    `const choice = {id: active ? 'lab/1' : 'cyber/1', label: 'profile'};`
  ].join('\n'));
  const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
});
