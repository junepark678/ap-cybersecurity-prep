#!/usr/bin/env node
// Vendors the three type roles and the symbol face behind them (#73) and regenerates src/styles/fonts.css.
//
//   node scripts/vendor-fonts.mjs --from <dir>   copy faces from unpacked release packages, then write the manifest and css
//   node scripts/vendor-fonts.mjs --css          rewrite src/styles/fonts.css from the committed manifest only
//
// <dir> holds one folder per package, each the unpacked npm tarball (`npm pack @fontsource/<name>@<version>`, then
// `tar -xzf` into <dir>/<name>/). The package's integrity string is passed on the command line as recorded by
// `npm pack --json`, so the manifest names exactly which release the files came from.
import { copyFileSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { defaultManifestPath, fontFaceCss, fontsCssPath, fontsRoot, readCodePoints, readNames, readWoff2Tables, sha256 } from './fonts.mjs';

// The decisions name the families and weights: DEC-04 (Roboto 400, 500, 700), DEC-05 (Noto Serif 400 and 700, upright
// and italic), DEC-06 (Roboto Mono 400 and 700). Glyph coverage is ours: latin, latin-ext and greek for every role,
// and the math subset for the reading face, where students type symbols from the special-character picker. None of
// the three draws set, logic or most arrow and relation symbols, and ADR 0002 section 6 rules out a system symbol
// font, so every role's stack continues with Noto Sans Math (OFL-1.1, the same release channel). Its package
// stylesheet declares only a Latin unicode-range although the file maps the whole mathematical repertoire, so that
// face's range is read from its own cmap (`rangeFromCmap`).
const PLAN = {
  ui: { family: 'Roboto', package: 'roboto', directory: 'roboto', requirement: 'UI-TYPE-01, DEC-04', weights: [400, 500, 700], styles: ['normal'], subsets: ['latin', 'latin-ext', 'greek'] },
  reading: { family: 'Noto Serif', package: 'noto-serif', directory: 'noto-serif', requirement: 'UI-TYPE-02, DEC-05', weights: [400, 700], styles: ['normal', 'italic'], subsets: ['latin', 'latin-ext', 'greek', 'math'] },
  code: { family: 'Roboto Mono', package: 'roboto-mono', directory: 'roboto-mono', requirement: 'UI-TYPE-03, DEC-06', weights: [400, 700], styles: ['normal'], subsets: ['latin', 'latin-ext', 'greek'] },
  symbols: { family: 'Noto Sans Math', package: 'noto-sans-math', directory: 'noto-sans-math', requirement: 'UI-FRQ-08 (symbols behind every role)', weights: [400], styles: ['normal'], subsets: ['latin'], rangeFromCmap: true },
};

/** Code points as a compact unicode-range: "U+0020-007E,U+00A0,...". */
function rangeOf(points) {
  const sorted = [...points].sort((a, b) => a - b);
  const parts = [];
  const hex = point => point.toString(16).toUpperCase().padStart(4, '0');
  for (let index = 0; index < sorted.length;) {
    let end = index;
    while (end + 1 < sorted.length && sorted[end + 1] === sorted[end] + 1) end += 1;
    parts.push(end === index ? `U+${hex(sorted[index])}` : `U+${hex(sorted[index])}-${hex(sorted[end])}`);
    index = end + 1;
  }
  return parts.join(',');
}

function unicodeRangeOf(packageDir, file) {
  // The package's own stylesheet for the weight and style declares the unicode-range of each subset file.
  const [, weight, style] = /-(\d+)-(normal|italic)\.woff2$/.exec(file);
  const css = readFileSync(resolve(packageDir, `${weight}${style === 'italic' ? '-italic' : ''}.css`), 'utf8');
  const block = css.split('@font-face').find(rule => rule.includes(`/${file})`));
  const range = block && /unicode-range:\s*([^;]+);/.exec(block)?.[1];
  if (!range) throw new Error(`no unicode-range for ${file}`);
  return range.replace(/\s+/g, '');
}

function vendor(from, integrities) {
  const manifest = {
    note: 'Vendored by app/scripts/vendor-fonts.mjs for #73. Each face is one WOFF2 file copied unchanged from the named package release.',
    roles: {},
  };
  for (const [role, plan] of Object.entries(PLAN)) {
    const packageDir = resolve(from, plan.package, 'package');
    const meta = JSON.parse(readFileSync(resolve(packageDir, 'package.json'), 'utf8'));
    const target = resolve(fontsRoot, plan.directory);
    rmSync(target, { recursive: true, force: true });
    mkdirSync(target, { recursive: true });
    copyFileSync(resolve(packageDir, 'LICENSE'), resolve(target, 'OFL.txt'));
    const faces = [];
    for (const weight of plan.weights) for (const style of plan.styles) for (const subset of plan.subsets) {
      const file = `${plan.package}-${subset}-${weight}-${style}.woff2`;
      const bytes = readFileSync(resolve(packageDir, 'files', file));
      const tables = readWoff2Tables(bytes);
      const names = readNames(tables);
      copyFileSync(resolve(packageDir, 'files', file), resolve(target, file));
      faces.push({
        file, weight, style, subset, unicodeRange: plan.rangeFromCmap ? rangeOf(readCodePoints(tables)) : unicodeRangeOf(packageDir, file), sha256: sha256(bytes), bytes: bytes.length,
        fontVersion: names[5], nameTableFamily: names[1], glyphs: readCodePoints(tables).size,
      });
    }
    manifest.roles[role] = {
      family: plan.family, directory: plan.directory, requirement: plan.requirement,
      licence: meta.license, licenceFile: 'OFL.txt', copyright: readNames(readWoff2Tables(readFileSync(resolve(target, faces[0].file))))[0],
      source: { package: meta.name, version: meta.version, integrity: integrities[plan.package], repository: meta.repository?.url, upstream: meta.homepage },
      faces,
    };
  }
  writeFileSync(defaultManifestPath, `${JSON.stringify(manifest, null, 2)}\n`);
  return manifest;
}

const args = process.argv.slice(2);
let manifest;
if (args[0] === '--from' && args[1]) {
  const integrities = Object.fromEntries(args.slice(2).map(pair => [pair.slice(0, pair.indexOf('=')), pair.slice(pair.indexOf('=') + 1)]));
  for (const plan of Object.values(PLAN)) if (!integrities[plan.package]) throw new Error(`pass ${plan.package}=<integrity> from npm pack --json`);
  manifest = vendor(resolve(args[1]), integrities);
} else if (args[0] === '--css' && args.length === 1) {
  manifest = JSON.parse(readFileSync(defaultManifestPath, 'utf8'));
} else {
  throw new Error('usage: node scripts/vendor-fonts.mjs --from <dir> <package>=<integrity>... | --css');
}
writeFileSync(fontsCssPath, fontFaceCss(manifest));
console.log(`vendor-fonts: wrote ${fontsCssPath} (${Object.values(manifest.roles).reduce((sum, family) => sum + family.faces.length, 0)} faces)`);
