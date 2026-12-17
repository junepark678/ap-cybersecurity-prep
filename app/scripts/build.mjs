import { shellHtml } from './shell-html.ts';
import { readPackage } from './read-package.ts';
import { cp, mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { build } from 'esbuild';

const root = resolve('..');
const dist = resolve('dist');
const release = process.argv[2] === '--release';
if (process.argv.length !== (release ? 3 : 2)) throw new Error('usage: node scripts/build.mjs [--release]');

await rm(dist, { recursive: true, force: true });
await mkdir(resolve(dist, 'exams'), { recursive: true });
const htmlPath = resolve(dist, 'index.html');
await writeFile(htmlPath, shellHtml(process.cwd()));

await build({
  entryPoints: ['src/main.tsx'], bundle: true, format: 'iife', target: ['es2020', 'safari16.4', 'chrome111'],
  outfile: resolve(dist, 'app.js'), minify: true, legalComments: 'none'
});

// #96 supplies the release manifest. Until then, embed an empty catalogue.
const ids = release ? [] : ['fx-mini', 'fx-full'];
const exams = [];
for (const [index, id] of ids.entries()) {
  const source = await readPackage(resolve(root, 'exams/fixtures', id, 'package.json'), id);
  const { answers, ...questions } = source;
  const encode = (key, kind, payload) => {
    const envelope = { format: 1, kind, exam_id: id, exam_hash: source.exam_hash, schema_version: source.schema_version, payload };
    const json = JSON.stringify(envelope).replace(/</g, '\\u003c').replace(/[\u007f-\uffff]/g, (char) => `\\u${char.charCodeAt(0).toString(16).padStart(4, '0')}`);
    return `(function(r){r[${JSON.stringify(key)}]=JSON.parse(${JSON.stringify(json)});})(self.APCY_DATA=self.APCY_DATA||{});\n`;
  };
  await writeFile(resolve(dist, 'exams', `${id}.questions.js`), encode(`${id}/questions`, 'questions', questions));
  await writeFile(resolve(dist, 'exams', `${id}.answers.js`), encode(`${id}/answers`, 'answers', answers));
  exams.push({ id, title: source.title, order: index, hash: source.exam_hash, question_count: source.section1.questions.length,
    questions: `exams/${id}.questions.js`, answers: `exams/${id}.answers.js` });
  await cp(resolve(root, 'exams/fixtures', id, 'figures'), resolve(dist, 'exams', id, 'figures'), { recursive: true });
}
const catalogueJson = JSON.stringify({ schema_version: 1, exams }).replace(/</g, '\\u003c').replace(/[\u007f-\uffff]/g, (char) => `\\u${char.charCodeAt(0).toString(16).padStart(4, '0')}`);
await writeFile(resolve(dist, 'exams/catalog.js'), `(function(r){r.catalog=JSON.parse(${JSON.stringify(catalogueJson)});})(self.APCY_DATA=self.APCY_DATA||{});\n`);

const allowedLicences = new Set(['MIT', 'ISC', 'BSD-2-Clause', 'BSD-3-Clause', 'Apache-2.0', '0BSD']);
const require = (await import('node:module')).createRequire(import.meta.url);
const visited = new Set();
const notices = [];
async function collectNotice(packageName, from = import.meta.url) {
  const packageFile = require.resolve(`${packageName}/package.json`, { paths: [resolve('node_modules'), resolve(from, '..')] });
  if (visited.has(packageFile)) return;
  visited.add(packageFile);
  const packageDir = resolve(packageFile, '..');
  const metadata = JSON.parse(await readFile(packageFile, 'utf8'));
  const license = typeof metadata.license === 'string' ? metadata.license : '';
  if (!allowedLicences.has(license)) throw new Error(`Unapproved runtime licence for ${metadata.name}: ${license || 'missing'}`);
  const licenseFile = (await readdir(packageDir)).find((name) => /^(licen[cs]e|copying)(\.|$)/i.test(name));
  if (!licenseFile) throw new Error(`Missing licence text for ${metadata.name}`);
  notices.push(`\n${metadata.name} ${metadata.version} (${license})\n${'='.repeat(metadata.name.length + String(metadata.version).length + license.length + 5)}\n${await readFile(resolve(packageDir, licenseFile), 'utf8')}`);
  for (const dependency of Object.keys(metadata.dependencies ?? {}).sort()) await collectNotice(dependency, packageFile);
}
for (const dependency of Object.keys(JSON.parse(await readFile('package.json', 'utf8')).dependencies).sort()) await collectNotice(dependency);
if (release && process.env.APCY_RUST_NOTICES) {
  const rust = await readFile(process.env.APCY_RUST_NOTICES, 'utf8');
  if (!rust.trim()) throw new Error('Empty Rust notices');
  notices.push(rust);
}
await writeFile(resolve(dist, 'THIRD-PARTY-LICENSES.txt'), `Third-party software included in app.js.\n${notices.join('\n')}`);
