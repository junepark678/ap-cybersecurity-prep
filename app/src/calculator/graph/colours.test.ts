import { describe, expect, it } from 'vitest';
import { CURVE_COLOURS, CURVE_COUNT, CURVE_DASHES, curveLook } from './colours';

// What an eye without one kind of cone sees (Machado, Oliveira and Fernandes 2009, severity 1), on linear RGB.
const SEEN: Record<string, readonly (readonly [number, number, number])[]> = {
  all: [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
  protan: [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
  deutan: [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.01182, 0.04294, 0.968881]],
  tritan: [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.3039]]
};

type Three = readonly [number, number, number];
const linear = (channel: number): number => (channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4);
const rgb = (hex: string): Three => [linear(parseInt(hex.slice(1, 3), 16) / 255), linear(parseInt(hex.slice(3, 5), 16) / 255), linear(parseInt(hex.slice(5, 7), 16) / 255)];
const seen = (kind: string, [r, g, b]: Three): Three => {
  const rows = SEEN[kind]!;
  const row = (at: number): number => Math.min(1, Math.max(0, rows[at]![0] * r + rows[at]![1] * g + rows[at]![2] * b));
  return [row(0), row(1), row(2)];
};
/** OKLab (Ottosson 2020): equal steps look about equal. */
const oklab = ([r, g, b]: Three): Three => {
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s];
};
const apart = (a: Three, b: Three): number => 100 * Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const light = ([r, g, b]: Three): number => 0.2126 * r + 0.7152 * g + 0.0722 * b;
const contrast = (a: string, b: string): number => {
  const [high, low] = [light(rgb(a)), light(rgb(b))].sort((x, y) => y - x) as [number, number];
  return (high + 0.05) / (low + 0.05);
};

function least(colours: readonly string[], kind: string): number {
  const labs = colours.map(colour => oklab(seen(kind, rgb(colour))));
  let low = Infinity;
  for (let a = 0; a < labs.length; a += 1) for (let b = a + 1; b < labs.length; b += 1) low = Math.min(low, apart(labs[a]!, labs[b]!));
  return low;
}

describe('the six curve colours', () => {
  it.each(['light', 'dark'] as const)('stay apart on a %s page for eyes without red, green or blue cones', theme => {
    const colours = CURVE_COLOURS[theme];
    expect(colours).toHaveLength(CURVE_COUNT);
    // A step of 2 can just be told apart side by side; thin lines need several times that.
    expect(least(colours, 'all')).toBeGreaterThan(18);
    for (const kind of ['protan', 'deutan', 'tritan']) expect(least(colours, kind), kind).toBeGreaterThan(12);
  });

  it('stand out from the pages they are drawn on', () => {
    for (const colour of CURVE_COLOURS.light) for (const page of ['#ffffff', '#fbf9f4']) expect(contrast(colour, page), `${colour} on ${page}`).toBeGreaterThanOrEqual(3);
    for (const colour of CURVE_COLOURS.dark) for (const page of ['#1b1b1b', '#141410']) expect(contrast(colour, page), `${colour} on ${page}`).toBeGreaterThanOrEqual(3);
  });

  it('measures a known pair as the papers do', () => {
    // Red and green of equal weight fall together without green cones; blue and yellow do not.
    expect(least(['#d03020', '#6a8a00'], 'deutan')).toBeLessThan(6);
    expect(least(['#2050d0', '#d0a000'], 'deutan')).toBeGreaterThan(30);
    expect(contrast('#000000', '#ffffff')).toBeCloseTo(21, 5);
  });
});

describe('the look of a curve', () => {
  it('draws the first six as solid lines: a dash means a border that is left out, nothing else', () => {
    for (let at = 0; at < 6; at += 1) expect(curveLook(at, 'light')).toEqual({ colour: CURVE_COLOURS.light[at], dash: [] });
    expect(curveLook(3, 'dark')).toEqual({ colour: CURVE_COLOURS.dark[3], dash: [] });
  });

  it('gives a line style to every row past the sixth, and repeats no pair of colour and style in thirty-six rows', () => {
    for (let at = 6; at < 36; at += 1) expect(curveLook(at, 'light').dash.length, `row ${at + 1}`).toBeGreaterThan(0);
    const looks = Array.from({ length: 36 }, (_, at) => { const look = curveLook(at, 'light'); return `${look.colour} ${look.dash.join(',')}`; });
    expect(new Set(looks).size).toBe(36);
    expect(curveLook(6, 'light').colour).toBe(CURVE_COLOURS.light[0]);
    expect(curveLook(6, 'light').dash).toEqual(CURVE_DASHES[1]);
  });

  it('gives each of the six its own line style when a second sign is asked for, the first a plain line', () => {
    expect(curveLook(0, 'light', true)).toEqual({ colour: CURVE_COLOURS.light[0], dash: [] });
    expect(new Set(Array.from({ length: 6 }, (_, at) => curveLook(at, 'dark', true).dash.join(','))).size).toBe(6);
    const looks = Array.from({ length: 36 }, (_, at) => { const look = curveLook(at, 'light', true); return `${look.colour} ${look.dash.join(',')}`; });
    expect(new Set(looks).size).toBe(36);
  });

  it('takes a number that is not a whole colour as the one below it', () => {
    expect(curveLook(2.9, 'light')).toEqual(curveLook(2, 'light'));
    expect(curveLook(-4, 'light')).toEqual(curveLook(0, 'light'));
  });
});
