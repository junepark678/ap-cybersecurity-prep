import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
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

test('rejects a release bundle that imports a development-only profile definition', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release profile-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<script src="./app.js"></script>');
  const profiles = fileURLToPath(new URL('../src/content/generated/profiles.ts', import.meta.url));
  const entry = path.join(root, 'entry.ts');
  await writeFile(entry, `import { PROFILE_SAT_1 } from ${JSON.stringify(profiles)};\nconsole.log(PROFILE_SAT_1);\n`);
  await build({
    entryPoints: [entry], outfile: path.join(root, 'app.js'), bundle: true, format: 'iife',
    target: 'es2020', minify: true, define: { __APCY_RELEASE__: 'true' }
  });
  const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  assert.equal(result.status, 1, result.stdout);
  assert.match(result.stderr, /development profile in release: sat\/1/);
});

test('allows a non-release profile id used only in a string comparison', async t => {
  const root = await mkdtemp(path.join(os.tmpdir(), 'release profile comparison-'));
  t.after(() => rm(root, { recursive: true, force: true }));
  await writeFile(path.join(root, 'index.html'), '<script src="./app.js"></script>');
  await writeFile(path.join(root, 'app.js'), 'if (profile === "sat/1") useSatRouting();');
  const result = spawnSync(process.execPath, [script, root], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
});
