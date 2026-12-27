// The bench of the new calculator (#717) as one file: styles and script inline, the fonts as data, a state to start with.
// For showing it where there is no server. Run `node scripts/build.mjs` first.
//
//   node scripts/calculator-demo.mjs [--out dist/calculator-demo.html] [--query "look=phone&theme=dark"] [--seed state.json] [--empty]
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const args = process.argv.slice(2);
const option = (name, fallback) => {
  const at = args.indexOf(name);
  if (at < 0) return fallback;
  const [, value] = args.splice(at, 2);
  if (value === undefined) throw new Error(`${name} needs a value`);
  return value;
};
const out = resolve(option('--out', 'dist/calculator-demo.html'));
const query = option('--query', 'look=phone');
const seedFile = option('--seed', null);
const empty = args.includes('--empty');
if (args.length !== Number(empty)) throw new Error('usage: node scripts/calculator-demo.mjs [--out file] [--query "look=phone"] [--seed state.json] [--empty]');

// A parabola, a line through the origin, and the slider that turns it.
const START = {
  v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables: [],
  expressions: [{ id: 'e1', text: 'y=x^2-4x+1', visible: true }, { id: 'e2', text: 'y=ax', visible: true }, { id: 'e3', text: 'a = 1', visible: true }],
};
const seed = empty ? null : seedFile ? JSON.parse(await readFile(seedFile, 'utf8')) : START;

const dist = resolve('dist');
const load = async name => {
  try { return await readFile(resolve(dist, name), 'utf8'); }
  catch { throw new Error(`dist/${name} is missing: run node scripts/build.mjs first`); }
};
const [css, js] = await Promise.all([load('gallery-calculator.css'), load('gallery-calculator.js')]);

// Only the faces the calculator draws with, and of those the Latin and Greek parts.
const KEPT = /\/(?:roboto-(?:latin|greek)-(?:400|500|700)-normal|noto-sans-math-latin-400-normal|noto-serif-latin-400-(?:normal|italic))\.woff2$/;
const faces = [];
const withoutFaces = css.replace(/@font-face\s*\{[^}]*\}/g, face => { faces.push(face); return ''; });
const inlined = await Promise.all(faces.map(async face => {
  const url = /url\(\s*"?([^)"]+)"?\s*\)/.exec(face)?.[1];
  if (!url || !KEPT.test(url)) return '';
  const data = await readFile(resolve(dist, url));
  return face.replace(/url\([^)]*\)/, `url(data:font/woff2;base64,${data.toString('base64')})`);
}));

const attribute = value => value.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
const html = `<!doctype html>
<html lang="en" data-query="${attribute(`?new&bare&${query}`)}"${seed ? ` data-seed="${attribute(JSON.stringify(seed))}"` : ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Calculator</title>
<style>${inlined.join('\n')}${withoutFaces.replace(/<\/style/gi, '<\\/style')}</style>
<style>html, body { min-height: 480px; margin: 0; }</style>
</head>
<body>
<div id="lab"></div>
<script>${js.replace(/<\/script/gi, '<\\/script')}</script>
</body>
</html>
`;
await writeFile(out, html);
console.log(`${out}: ${html.length} bytes, ${inlined.filter(Boolean).length} fonts`);
