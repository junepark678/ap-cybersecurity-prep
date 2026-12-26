import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { afterEach, describe, expect, it } from 'vitest';
import { checkFonts, fontFaceCss, fontsCssPath, fontsRoot, parseUnicodeRange, readCodePoints, readManifest, readNames, readWoff2Tables, sha256, type FontFace, type FontRole } from './fonts.mjs';
import { shellHtml } from './shell-html';

type Face = FontFace;
type Role = FontRole;
const { manifest } = readManifest();
const appRoot = resolve(import.meta.dirname, '..');
const temporary: string[] = [];
const scratch = () => { const directory = mkdtempSync(join(tmpdir(), 'apcy-fonts-')); temporary.push(directory); return directory; };
afterEach(() => { for (const directory of temporary.splice(0)) rmSync(directory, { recursive: true, force: true }); });

const text = (value: string) => [...value].map(char => char.codePointAt(0)!);
const ASCII = Array.from({ length: 0x7f - 0x20 }, (_, index) => 0x20 + index);
const PUNCTUATION = text('‘’“”–—…•·±×÷€£');
const GREEK = text('αβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΦΨΩ');
const MATH = text('→←↔≤≥≠≈∑√∞∫∂∆∈∉∪∩⊂⊆');
const LATIN_EXT = text('ĀāĐđĞğİıŁłŐőŠšŽž');

describe('vendored fonts (ADR 0002 section 6)', () => {
  it('pass the build check: three roles, an allowed licence with its file, and every face matching its hash', () => {
    expect(Object.keys(manifest.roles)).toEqual(['ui', 'reading', 'code', 'symbols']);
    const { problems, copies } = checkFonts(manifest, { release: true });
    expect(problems).toEqual([]);
    const faces = Object.values(manifest.roles).flatMap(role => role.faces);
    expect(copies).toHaveLength(faces.length + 4);
    for (const role of Object.values(manifest.roles)) {
      expect(role.licence).toBe('OFL-1.1');
      expect(role.source.version).toBe('5.3.1');
      expect(readFileSync(join(fontsRoot, role.directory, role.licenceFile), 'utf8')).toMatch(/SIL OPEN FONT LICENSE Version 1\.1/);
      expect(role.source.integrity).toMatch(/^sha512-[A-Za-z0-9+/]+=*$/);
    }
  });

  it('record version, hash, weight, style and range for every face, and nothing on disk is unlisted', () => {
    for (const role of Object.values(manifest.roles)) {
      const listed = role.faces.map(face => face.file).sort();
      expect(readdirSync(join(fontsRoot, role.directory)).filter(file => file !== role.licenceFile).sort()).toEqual(listed);
      for (const face of role.faces) {
        const bytes = readFileSync(join(fontsRoot, role.directory, face.file));
        expect(sha256(bytes)).toBe(face.sha256);
        const names = readNames(readWoff2Tables(bytes));
        expect(names[1], face.file).toBe(face.nameTableFamily);
        expect(names[1].startsWith(role.family)).toBe(true);
        expect(names[5], face.file).toBe(face.fontVersion);
        expect([400, 500, 700]).toContain(face.weight);
        expect(['normal', 'italic']).toContain(face.style);
      }
    }
  });

  const coverage = (role: Role, weight: number, style: string) => {
    const points = new Set<number>();
    for (const face of role.faces.filter(candidate => candidate.weight === weight && candidate.style === style))
      for (const point of readCodePoints(readWoff2Tables(readFileSync(join(fontsRoot, role.directory, face.file))))) points.add(point);
    return points;
  };
  const missing = (points: Set<number>, wanted: number[]) => wanted.filter(point => !points.has(point)).map(point => String.fromCodePoint(point));

  it.each([
    ['ui', [[400, 'normal'], [500, 'normal'], [700, 'normal']]],
    ['reading', [[400, 'normal'], [400, 'italic'], [700, 'normal'], [700, 'italic']]],
    ['code', [[400, 'normal'], [700, 'normal']]],
  ] as const)('the %s role covers Latin, extended Latin, typographic punctuation and Greek in each face it uses', (name, faces) => {
    const role = manifest.roles[name];
    for (const [weight, style] of faces) {
      const points = coverage(role, weight, style);
      expect(missing(points, [...ASCII, ...PUNCTUATION, ...LATIN_EXT, ...GREEK]), `${role.family} ${weight} ${style}`).toEqual([]);
    }
  });

  it('the symbol face behind every role covers arrows, relations and set and logic operators, and its range is its cmap', () => {
    const symbols = manifest.roles.symbols;
    const points = coverage(symbols, 400, 'normal');
    expect(missing(points, [...MATH, ...text('⇒⇔∀∃¬∧∨⊕⊻')])).toEqual([]);
    const declared = new Set(parseUnicodeRange(symbols.faces[0].unicodeRange).flatMap(([from, to]) => Array.from({ length: to - from + 1 }, (_, index) => from + index)));
    expect([...declared].sort((a, b) => a - b)).toEqual([...points].sort((a, b) => a - b));
    // The three families themselves lack these, which is why the symbol face exists.
    expect(missing(coverage(manifest.roles.ui, 400, 'normal'), text('≤∧⊕')).length).toBeGreaterThan(0);
  });

  it('fonts.css is generated from the manifest: relative WOFF2 URLs only, no local() and no data: URI', () => {
    const css = readFileSync(fontsCssPath, 'utf8');
    expect(css).toBe(fontFaceCss(manifest));
    const rules = css.replace(/\/\*[\s\S]*?\*\//g, '');
    expect(rules).not.toMatch(/local\(|data:|https?:|url\(\s*["']?\//);
    const urls = [...css.matchAll(/url\("([^"]+)"\) format\("woff2"\)/g)].map(match => match[1]);
    expect(urls).toHaveLength(Object.values(manifest.roles).reduce((sum, role) => sum + role.faces.length, 0));
    for (const url of urls) expect(url).toMatch(/^fonts\/[a-z-]+\/[a-z0-9-]+\.woff2$/);
  });

  it('the page policy loads fonts from the app only, never from a data: URI', () => {
    for (const html of [shellHtml(appRoot), readFileSync(join(appRoot, 'gallery.html'), 'utf8')]) {
      const policy = /content="([^"]*font-src[^"]*)"/.exec(html)?.[1] ?? '';
      expect(policy).toMatch(/font-src 'self';/);
      expect(policy).not.toMatch(/font-src[^;]*data:/);
    }
  });

  it('the check names each problem it finds', () => {
    const copy = structuredClone(manifest);
    copy.roles.ui.faces[0].sha256 = '0'.repeat(64);
    copy.roles.reading.licence = 'Proprietary';
    delete (copy.roles.code.faces[0] as Partial<Face>).fontVersion;
    const { problems } = checkFonts(copy);
    expect(problems).toEqual(expect.arrayContaining([
      expect.stringMatching(/roboto-latin-400-normal\.woff2 does not match its recorded sha256/),
      expect.stringMatching(/Noto Serif has licence Proprietary/),
      expect.stringMatching(/does not record fontVersion/),
    ]));
    const empty = structuredClone(manifest);
    empty.roles.code.faces = [];
    expect(checkFonts(empty).problems).toEqual(['role code has no vendored WOFF2 face']);
    expect(() => checkFonts(empty, { release: true })).toThrow(/Release build refused \(ADR 0002 section 6\)/);
  });
});

describe('release build', () => {
  const build = (env: Record<string, string>) => spawnSync(process.execPath, ['scripts/build.mjs', '--release'], { cwd: appRoot, encoding: 'utf8', env: { ...process.env, ...env } });

  it('fails before writing anything when a seeded role has no vendored WOFF2 face', () => {
    const directory = scratch();
    const seeded = structuredClone(manifest) as { roles: Partial<Record<string, Role>> };
    delete seeded.roles.code;
    writeFileSync(join(directory, 'fonts.json'), JSON.stringify(seeded));
    const out = join(directory, 'out');
    mkdirSync(out);
    writeFileSync(join(out, 'sentinel'), 'untouched');
    const result = build({ APCY_FONT_MANIFEST: join(directory, 'fonts.json'), APCY_BUILD_OUT: out });
    expect(result.status).not.toBe(0);
    expect(result.stderr).toMatch(/Release build refused \(ADR 0002 section 6\)[\s\S]*role code names no family/);
    expect(readdirSync(out)).toEqual(['sentinel']);
  });

  it('refuses a valid set of files registered under a different family than the role token', () => {
    const directory = scratch();
    const seeded = structuredClone(manifest);
    seeded.roles.code.family = 'Renamed Mono';
    const path = join(directory, 'fonts.json');
    writeFileSync(path, JSON.stringify(seeded));
    const result = build({ APCY_FONT_MANIFEST: path, APCY_BUILD_OUT: join(directory, 'out') });
    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain('role code: --font-code must name the vendored family Renamed Mono');
  });

  // What `build.mjs --release` does, without the Trainer: its bank takes minutes to compile and adds no font. The
  // gates compile that bank and hold each skill to what a release needs.
  const buildWithoutTrainer = (out: string, plans: string) => spawnSync(process.execPath, ['--input-type=module', '-e', `
    import { execFileSync } from 'node:child_process';
    import { resolve } from 'node:path';
    import { buildApp } from './scripts/build-app.mjs';
    import { installedExams } from './scripts/read-package.ts';
    const plans = ${JSON.stringify(plans)};
    await buildApp({ release: true, releasePrograms: [], output: ${JSON.stringify(out)},
      loadExams: () => installedExams(true, resolve('..')),
      releasePlansRoot: () => {
        execFileSync(process.env.UV_BIN || 'uv', ['run', '--locked', '--offline', 'python', '-m', 'apcy.stage_plans', '--output', plans],
          { cwd: resolve('..'), stdio: 'inherit' });
        return plans;
      } });`], { cwd: appRoot, encoding: 'utf8' });

  it('ships the fonts with their licences and leaves the gallery out', () => {
    const directory = scratch();
    const out = join(directory, 'out');
    const result = buildWithoutTrainer(out, join(directory, 'plans'));
    expect(result.status, result.stderr).toBe(0);
    const files = readdirSync(out, { recursive: true }).map(String);
    expect(files.filter(file => /gallery/i.test(file))).toEqual([]);
    for (const role of Object.values(manifest.roles)) {
      expect(existsSync(join(out, 'fonts', role.directory, role.licenceFile))).toBe(true);
      for (const face of role.faces) expect(existsSync(join(out, 'fonts', role.directory, face.file)), face.file).toBe(true);
    }
    const app = readFileSync(join(out, 'app.js'), 'utf8');
    expect(app).not.toMatch(/Primitive gallery/);
    expect(readFileSync(join(out, 'app.css'), 'utf8')).toMatch(/@font-face/);
    expect(readFileSync(join(out, 'THIRD-PARTY-LICENSES.txt'), 'utf8')).toMatch(/Roboto Mono, from @fontsource\/roboto-mono 5\.3\.1 \(OFL-1\.1\)/);
  }, 180_000);
});
