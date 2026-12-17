import { readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import { citableIds, loadRequirementRecords, type Requirement } from '../../e2e/support/requirements';
import { SEPARATOR, TOKENS, tokensCss } from './tokens';

const specs = resolve(import.meta.dirname, '..', '..', '..', 'specs', 'ui');
const requirements = new Map(loadRequirementRecords(specs).flatMap(record => record.requirement ? [[record.id, record.requirement] as [string, Requirement]] : []));
const token = (name: string) => {
  const found = TOKENS.find(candidate => candidate.name === name);
  if (!found) throw new Error(`no token ${name}`);
  return found;
};

/**
 * Tokens that are a measurement of a requirement: the token, the requirement, and which number of the record it is
 * (a px-wh record is [width, height]). Each must lie inside the record's tolerance.
 */
const MEASURED: [string, string, number?][] = [
  ['--sep-thickness', 'UI-SEP-01'], ['--focus-width', 'UI-DIR-05'], ['--line-directions', 'UI-DIR-03'], ['--line-stem', 'UI-TYPE-09'],
  ['--type-popup-title', 'UI-NAV-03'], ['--footer-height', 'UI-FRAME-03'], ['--column-width', 'UI-QCOL-01'], ['--column-top', 'UI-QCOL-02'],
  ['--stem-top', 'UI-QCOL-03'], ['--stem-to-choices', 'UI-QCOL-04'], ['--choice-radius', 'UI-CHOICE-03'], ['--choice-gap', 'UI-CHOICE-04'],
  ['--badge-size', 'UI-CHOICE-05'], ['--foot-axis', 'UI-FOOT-01'], ['--name-inset', 'UI-FOOT-02'], ['--menu-row', 'UI-MORE-04'],
  ['--menu-inset', 'UI-MORE-03'], ['--dialog-width', 'UI-DLG-02'], ['--dialog-min-height', 'UI-DLG-03'], ['--dialog-top', 'UI-DLG-04'],
  ['--sheet-height', 'UI-ANN-02'], ['--sheet-title', 'UI-ANN-03'], ['--sheet-inset', 'UI-ANN-11'], ['--swatch-size', 'UI-ANN-25'],
  ['--popup-gap', 'UI-NAV-01'], ['--nav-close', 'UI-NAV-04'], ['--break-box-left', 'UI-UBK-06'],
  ['--pill-nav-width', 'UI-FOOT-04', 0], ['--pill-nav-height', 'UI-FOOT-04', 1], ['--pill-question-width', 'UI-FOOT-03', 0], ['--pill-question-height', 'UI-FOOT-03', 1],
  ['--pill-hide-width', 'UI-HEAD-06', 0], ['--pill-hide-height', 'UI-HEAD-06', 1], ['--pill-review-width', 'UI-NAV-10', 0], ['--pill-review-height', 'UI-NAV-10', 1],
  ['--pill-close-width', 'UI-DIR-04', 0], ['--pill-close-height', 'UI-DIR-04', 1], ['--pill-save-width', 'UI-ANN-09', 0], ['--pill-save-height', 'UI-ANN-09', 1],
  ['--pill-resume-width', 'UI-UBK-08', 0], ['--pill-resume-height', 'UI-UBK-08', 1], ['--tool-ring-width', 'UI-HEAD-10', 0], ['--tool-ring-height', 'UI-HEAD-10', 1],
  ['--mark-icon-width', 'UI-QBAR-04', 0], ['--mark-icon-height', 'UI-QBAR-04', 1], ['--eliminator-width', 'UI-QBAR-06', 0], ['--eliminator-height', 'UI-QBAR-06', 1],
  ['--bar-height', 'UI-QBAR-01', 1], ['--number-box-width', 'UI-QBAR-03', 0], ['--choice-height', 'UI-CHOICE-01', 1], ['--nav-width', 'UI-NAV-02', 0],
  ['--nav-height', 'UI-NAV-02', 1], ['--nav-cell', 'UI-NAV-07', 0], ['--legend-icon-width', 'UI-NAV-13', 0], ['--legend-icon-height', 'UI-NAV-13', 1],
  ['--directions-width', 'UI-DIR-01', 0], ['--directions-height', 'UI-DIR-01', 1], ['--notes-width', 'UI-ANN-08', 0], ['--notes-height', 'UI-ANN-08', 1],
  ['--break-box-width', 'UI-UBK-05', 0], ['--break-box-height', 'UI-UBK-05', 1],
];
const hex = (value: string) => [1, 3, 5].map(index => Number.parseInt(value.slice(index, index + 2), 16));

describe('design tokens', () => {
  it('keeps muted Annotate legible against each button fill while the sheet is open', () => {
    const luminance = (name: string) => {
      const [r, g, b] = hex(token('--colour-' + name).value).map(value => {
        const s = value / 255;
        return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
      });
      return 0.2126 * r + 0.7152 * g + 0.0722 * b;
    };
    for (const [ink, fill] of [['tool-muted', 'page'], ['tool-muted-hover', 'hover'], ['tool-muted-pressed', 'pressed']])
      expect((luminance(fill) + 0.05) / (luminance(ink) + 0.05), ink).toBeGreaterThanOrEqual(4.5);
  });

  it('cite only requirement, decision and ruling ids that exist in specs/ui', () => {
    const ids = citableIds(specs);
    for (const entry of TOKENS) {
      expect(entry.ids.length, entry.name).toBeGreaterThan(0);
      for (const id of entry.ids) expect(ids.has(id), `${entry.name} cites ${id}`).toBe(true);
    }
    expect(new Set(TOKENS.map(entry => entry.name)).size, 'no token is defined twice').toBe(TOKENS.length);
  });

  it('match every measured colour they are named after, within its tolerance', () => {
    let compared = 0;
    for (const entry of TOKENS) {
      const requirement = requirements.get(entry.ids[0]);
      if (!requirement || requirement.unit !== 'hex-rgb' || typeof requirement.value !== 'string') continue;
      if (!/^(#[0-9a-f]{6}|rgb\(0 0 0 \/ [\d.]+\))$/i.test(entry.value)) continue; // a size that cites a colour record (the ring width)
      const expected = hex(requirement.value);
      // A scrim is a black layer of some opacity: what matters is the colour white shows through it.
      const alpha = /^rgb\(0 0 0 \/ ([\d.]+)\)$/.exec(entry.value);
      const actual = alpha ? [0, 1, 2].map(() => Math.round(255 * (1 - Number(alpha[1])))) : hex(entry.value);
      for (const [index, channel] of actual.entries())
        expect(Math.abs(channel - expected[index]), `${entry.name} ${entry.value} against ${requirement.id} ${requirement.value}`).toBeLessThanOrEqual(requirement.tolerance ?? 0);
      compared += 1;
    }
    expect(compared).toBe(22);
  });

  it.each(MEASURED)('%s measures %s', (name, id, index) => {
    const entry = token(name);
    expect(entry.ids, `${name} cites ${id}`).toContain(id);
    const requirement = requirements.get(id)!;
    const expected = Array.isArray(requirement.value) ? requirement.value[index ?? 0] : requirement.value;
    expect(typeof expected).toBe('number');
    expect(Math.abs(Number.parseFloat(entry.value) - (expected as number))).toBeLessThanOrEqual(requirement.tolerance!);
  });

  it('name a vendored family first for every type role, then the vendored symbol face, then only a generic family', () => {
    const manifest = JSON.parse(readFileSync(resolve(import.meta.dirname, '..', 'assets', 'fonts', 'fonts.json'), 'utf8')) as { roles: Record<string, { family: string }> };
    expect(token('--font-symbols').value).toBe(`"${manifest.roles.symbols.family}"`);
    for (const [role, generic] of [['ui', 'sans-serif'], ['reading', 'serif'], ['code', 'monospace']])
      expect(token(`--font-${role}`).value).toBe(`"${manifest.roles[role].family}", "${manifest.roles.symbols.family}", ${generic}`);
  });

  it('give the separator our R2 colours and a rhythm of whole 96 px periods', () => {
    expect(SEPARATOR.rhythm).toHaveLength(SEPARATOR.colours.length * 2);
    const period = SEPARATOR.rhythm.reduce((sum, length) => sum + length, 0);
    expect(period).toBe(96);
    expect(period * SEPARATOR.periods.band).toBe(SEPARATOR.referenceWidth);
    expect(Math.abs(period * SEPARATOR.periods.bar - (requirements.get('UI-QCOL-01')!.value as number)), 'the bar rule is near the 664 px column').toBeLessThanOrEqual(10);
    expect(new Set(SEPARATOR.colours).size).toBe(SEPARATOR.colours.length);
    SEPARATOR.colours.forEach((colour, index) => expect(token(`--sep-colour-${index + 1}`).value).toBe(colour));
    // R2 is recorded in the decisions with the same values.
    const decisions = readFileSync(join(specs, 'decisions.md'), 'utf8');
    const row = (name: string) => decisions.split('\n').find(line => line.startsWith(`| \`${name}\``)) ?? '';
    for (const colour of SEPARATOR.colours) expect(row('--sep-colours')).toContain(colour);
    expect(row('--sep-rhythm')).toContain(SEPARATOR.rhythm.join(' '));
    expect(row('--sep-rhythm')).not.toMatch(/Pending/);
  });

  it('are what the committed tokens.css says', () => {
    expect(readFileSync(resolve(import.meta.dirname, 'tokens.css'), 'utf8')).toBe(tokensCss());
  });
});
