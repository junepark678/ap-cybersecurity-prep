// Vendored fonts (ADR 0001 section 8, ADR 0002 section 6): the manifest, a small WOFF2 reader, the @font-face
// emitter and the release rule. Node only; nothing here enters the browser bundle.
//
//   src/assets/fonts/fonts.json    the manifest: three roles, each a family with its faces, licence and source
//   src/assets/fonts/<family>/     the WOFF2 files and the family's licence text
//   src/styles/fonts.css           generated from the manifest by `node scripts/vendor-fonts.mjs --css`
//
// A face is one WOFF2 file: one weight, one style and one subset (a unicode-range). The build copies every file to
// dist/fonts/<family>/ and the stylesheet names it by a URL relative to dist/app.css.
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { brotliDecompressSync } from 'node:zlib';

export const appRoot = resolve(import.meta.dirname, '..');
export const fontsRoot = resolve(appRoot, 'src/assets/fonts');
export const defaultManifestPath = resolve(fontsRoot, 'fonts.json');
export const fontsCssPath = resolve(appRoot, 'src/styles/fonts.css');

/** The three type roles of the clean spec (UI-TYPE-01 to UI-TYPE-03) and the symbol face behind all three, with the custom property each sets. */
export const ROLES = { ui: '--font-ui', reading: '--font-reading', code: '--font-code', symbols: '--font-symbols' };
export const ALLOWED_FONT_LICENCES = new Set(['OFL-1.1', 'Apache-2.0']);

// ---------------------------------------------------------------------------------------------------- WOFF2 reading

// The 63 known table tags of the WOFF2 table directory, by index (WOFF2 specification, section 5.1).
const KNOWN_TAGS = ['cmap', 'head', 'hhea', 'hmtx', 'maxp', 'name', 'OS/2', 'post', 'cvt ', 'fpgm', 'glyf', 'loca', 'prep',
  'CFF ', 'VORG', 'EBDT', 'EBLC', 'gasp', 'hdmx', 'kern', 'LTSH', 'PCLT', 'VDMX', 'vhea', 'vmtx', 'BASE', 'GDEF', 'GPOS', 'GSUB',
  'EBSC', 'JSTF', 'MATH', 'CBDT', 'CBLC', 'COLR', 'CPAL', 'SVG ', 'sbix', 'acnt', 'avar', 'bdat', 'bloc', 'bsln', 'cvar', 'fdsc',
  'feat', 'fmtx', 'fvar', 'gvar', 'hsty', 'just', 'lcar', 'mort', 'morx', 'opbd', 'prop', 'trak', 'Zapf', 'Silf', 'Glat', 'Gloc',
  'Feat', 'Sill'];

function readBase128(bytes, at) {
  let value = 0;
  for (let index = 0; index < 5; index += 1) {
    const byte = bytes[at.offset++];
    if (index === 0 && byte === 0x80) throw new Error('WOFF2: UIntBase128 with a leading zero');
    value = value * 128 + (byte & 0x7f);
    if (!(byte & 0x80)) return value;
  }
  throw new Error('WOFF2: UIntBase128 longer than five bytes');
}

/** Decodes a WOFF2 file into its sfnt tables (transformed tables stay transformed; we only read name and cmap). */
export function readWoff2Tables(buffer) {
  const bytes = new Uint8Array(buffer);
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (view.getUint32(0) !== 0x774f4632) throw new Error('not a WOFF2 file (signature)');
  const numTables = view.getUint16(12);
  const compressedSize = view.getUint32(20);
  const at = { offset: 48 };
  const entries = [];
  for (let index = 0; index < numTables; index += 1) {
    const flags = bytes[at.offset++];
    let tag;
    if ((flags & 0x3f) === 0x3f) { tag = String.fromCharCode(...bytes.subarray(at.offset, at.offset + 4)); at.offset += 4; }
    else tag = KNOWN_TAGS[flags & 0x3f];
    const version = flags >> 6;
    const originalLength = readBase128(bytes, at);
    const transformed = tag === 'glyf' || tag === 'loca' ? version === 0 : version !== 0;
    const length = transformed ? readBase128(bytes, at) : originalLength;
    entries.push({ tag, length, transformed });
  }
  const stream = brotliDecompressSync(bytes.subarray(at.offset, at.offset + compressedSize));
  const tables = new Map();
  let offset = 0;
  for (const entry of entries) {
    tables.set(entry.tag.trim(), { data: stream.subarray(offset, offset + entry.length), transformed: entry.transformed });
    offset += entry.length;
  }
  return tables;
}

/** Name records (platform 3, Windows, UTF-16BE) by name id: 0 copyright, 1 family, 2 subfamily, 5 version. */
export function readNames(tables) {
  const name = tables.get('name')?.data;
  if (!name) throw new Error('font has no name table');
  const view = new DataView(name.buffer, name.byteOffset, name.byteLength);
  const count = view.getUint16(2);
  const storage = view.getUint16(4);
  const names = {};
  for (let index = 0; index < count; index += 1) {
    const record = 6 + index * 12;
    const [platform, , language, id, length, offset] = [0, 2, 4, 6, 8, 10].map(step => view.getUint16(record + step));
    if (platform !== 3 || (language !== 0x409 && names[id] !== undefined)) continue;
    let text = '';
    for (let char = 0; char < length; char += 2) text += String.fromCharCode(view.getUint16(storage + offset + char));
    names[id] = text;
  }
  return names;
}

/** Every code point the font maps to a glyph (cmap formats 4 and 12, the Unicode subtables). */
export function readCodePoints(tables) {
  const cmap = tables.get('cmap')?.data;
  if (!cmap) throw new Error('font has no cmap table');
  const view = new DataView(cmap.buffer, cmap.byteOffset, cmap.byteLength);
  const points = new Set();
  const count = view.getUint16(2);
  for (let index = 0; index < count; index += 1) {
    const platform = view.getUint16(4 + index * 8);
    const encoding = view.getUint16(6 + index * 8);
    if (!(platform === 0 || (platform === 3 && (encoding === 1 || encoding === 10)))) continue;
    const table = view.getUint32(8 + index * 8);
    const format = view.getUint16(table);
    if (format === 4) {
      const segments = view.getUint16(table + 6) / 2;
      const ends = table + 14, starts = ends + segments * 2 + 2, deltas = starts + segments * 2, ranges = deltas + segments * 2;
      for (let segment = 0; segment < segments; segment += 1) {
        const end = view.getUint16(ends + segment * 2), start = view.getUint16(starts + segment * 2);
        const delta = view.getInt16(deltas + segment * 2), rangeOffset = view.getUint16(ranges + segment * 2);
        for (let point = start; point <= end && point !== 0xffff; point += 1) {
          let glyph;
          if (rangeOffset === 0) glyph = (point + delta) & 0xffff;
          else {
            const glyphAt = ranges + segment * 2 + rangeOffset + (point - start) * 2;
            glyph = view.getUint16(glyphAt);
            if (glyph !== 0) glyph = (glyph + delta) & 0xffff;
          }
          if (glyph !== 0) points.add(point);
        }
      }
    } else if (format === 12) {
      const groups = view.getUint32(table + 12);
      for (let group = 0; group < groups; group += 1) {
        const start = view.getUint32(table + 16 + group * 12), end = view.getUint32(table + 20 + group * 12);
        for (let point = start; point <= end; point += 1) points.add(point);
      }
    }
  }
  return points;
}

export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

// ------------------------------------------------------------------------------------------------------- manifest

export function readManifest(path = process.env.APCY_FONT_MANIFEST ? resolve(process.env.APCY_FONT_MANIFEST) : defaultManifestPath) {
  return { path, manifest: JSON.parse(readFileSync(path, 'utf8')) };
}

/** Parses "U+0000-00FF,U+0131" into [[0, 255], [305, 305]]. */
export function parseUnicodeRange(range) {
  return range.split(',').map(part => {
    const match = /^U\+([0-9A-F]+)(?:-([0-9A-F]+))?$/i.exec(part.trim());
    if (!match) throw new Error(`bad unicode-range part "${part}"`);
    return [Number.parseInt(match[1], 16), Number.parseInt(match[2] ?? match[1], 16)];
  });
}

const cssString = value => `"${String(value).replace(/["\\]/g, '\\$&')}"`;

/** The @font-face rules for every vendored face, in manifest order. URLs are relative to dist/app.css. */
export function fontFaceCss(manifest) {
  const lines = ['/* Generated by app/scripts/vendor-fonts.mjs from src/assets/fonts/fonts.json. Do not edit; run `node scripts/vendor-fonts.mjs --css`. */',
    '/* ADR 0001 section 8 and ADR 0002 section 6: vendored WOFF2 only, by relative URL; no local(), no data: URI. */',
  ];
  for (const [role, family] of Object.entries(manifest.roles)) {
    lines.push(`/* ${role}: ${family.family} (${family.licence}), ${family.requirement} */`);
    for (const face of family.faces) {
      lines.push(`@font-face { font-family: ${cssString(family.family)}; font-style: ${face.style}; font-weight: ${face.weight}; font-display: block;`,
        `  src: url(${cssString(`fonts/${family.directory}/${face.file}`)}) format("woff2");`,
        `  unicode-range: ${face.unicodeRange}; }`);
    }
  }
  lines.push('');
  return lines.join('\n');
}

/**
 * Checks the manifest against the files on disk and returns the files to copy into dist/fonts. In a release build
 * every role must resolve to at least one vendored WOFF2 face whose bytes match the recorded hash (ADR 0002 section 6),
 * and the build fails otherwise. A development build reports the same problems as warnings and copies what exists.
 */
export function checkFonts(manifest, { release = false, root = fontsRoot } = {}) {
  const problems = [];
  const copies = [];
  const tokens = readFileSync(resolve(appRoot, 'src/styles/tokens.css'), 'utf8');
  for (const role of Object.keys(ROLES)) {
    const family = manifest.roles?.[role];
    if (!family) { problems.push(`role ${role} names no family`); continue; }
    const token = ROLES[role];
    const primary = tokens.match(new RegExp('^\\s*' + token + ':\\s*"([^"]+)"', 'm'))?.[1];
    if (!primary || primary !== family.family)
      problems.push(`role ${role}: ${token} must name the vendored family ${family.family}`);
    if (!ALLOWED_FONT_LICENCES.has(family.licence)) problems.push(`role ${role}: ${family.family} has licence ${family.licence}, which is not OFL-1.1 or Apache-2.0`);
    if (!family.licenceFile || !existsSync(resolve(root, family.directory, family.licenceFile))) problems.push(`role ${role}: ${family.family} has no licence file`);
    let usable = 0;
    for (const face of family.faces ?? []) {
      const path = resolve(root, family.directory, face.file);
      if (!face.file.endsWith('.woff2')) { problems.push(`role ${role}: ${face.file} is not a WOFF2 file`); continue; }
      const missing = ['fontVersion', 'sha256', 'weight', 'style', 'unicodeRange'].filter(key => face[key] === undefined || face[key] === '');
      if (missing.length) { problems.push(`role ${role}: ${face.file} does not record ${missing.join(', ')}`); continue; }
      if (!existsSync(path)) { problems.push(`role ${role}: ${family.directory}/${face.file} is missing`); continue; }
      const bytes = readFileSync(path);
      if (sha256(bytes) !== face.sha256) { problems.push(`role ${role}: ${family.directory}/${face.file} does not match its recorded sha256`); continue; }
      usable += 1;
      copies.push({ from: path, to: `fonts/${family.directory}/${face.file}` });
    }
    if (usable === 0) problems.push(`role ${role} has no vendored WOFF2 face`);
    if (family.licenceFile && existsSync(resolve(root, family.directory, family.licenceFile)))
      copies.push({ from: resolve(root, family.directory, family.licenceFile), to: `fonts/${family.directory}/${family.licenceFile}` });
  }
  if (release && problems.length) throw new Error(`Release build refused (ADR 0002 section 6):\n- ${problems.join('\n- ')}`);
  return { problems, copies };
}
