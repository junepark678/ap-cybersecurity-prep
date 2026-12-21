import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileAll } from './compile';
import { curveStyle, drawGraph, HATCH, hatchAngle, MARGINS, plotRectOf, STRICT_DASH, strokeOf, type Context2D, type Contrast } from './draw';
import { plotJob } from './jobs';
import { regionFacts, relationFacts } from './relation-text';
import { xToPx } from './viewport';

/**
 * Drawing relations (#376): strict boundaries dashed and inclusive ones solid, whatever the row's own style; regions hatched in
 * each row's own direction under every curve, tinted only in normal contrast; forced colours drawn in the system's two colours
 * alone; and the legend's words for all of it.
 */

/** A context that records calls, and every colour, dash and width set, in order. */
function recorder() {
  const calls: { name: string; args: unknown[] }[] = [];
  const target: Record<string, unknown> = { font: '', lineWidth: 1, fillStyle: '', strokeStyle: '', textAlign: 'left', textBaseline: 'top', lineJoin: 'miter', lineCap: 'butt' };
  const proxy = new Proxy(target, {
    get(object, name: string) {
      if (name in object) return object[name];
      if (name === 'measureText') return (text: string) => ({ width: text.length * 7 });
      return (...args: unknown[]) => { calls.push({ name, args }); };
    },
    set(object, name: string, value) {
      object[name] = value;
      calls.push({ name: `set ${name}`, args: [value] });
      return true;
    }
  });
  return { ctx: proxy as unknown as Context2D, calls };
}

const view = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const size = { width: 700, height: 440 };
const rect = plotRectOf(size);

function paint(rows: string[], contrast?: Contrast) {
  const compiled = compileAll(rows.map((text, index) => ({ id: `r${index}`, text })), 'radians');
  const entries = finish(plotJob(compiled, { view, columns: Math.floor(rect.width), height: rect.height }));
  const { ctx, calls } = recorder();
  drawGraph(ctx, { size, view, entries, styleIndex: rows.map((_, index) => index), trace: null, fontFamily: 'sans-serif', contrast });
  return { calls, entries };
}

/** The dash set just before each stroke inside the plot area, in order. */
function strokeDashes(calls: { name: string; args: unknown[] }[]): unknown[][] {
  const clip = calls.findIndex(call => call.name === 'clip');
  const dashes: unknown[][] = [];
  let dash: unknown[] = [];
  for (const call of calls.slice(clip)) {
    if (call.name === 'setLineDash') dash = call.args[0] as unknown[];
    if (call.name === 'stroke') dashes.push(dash);
  }
  return dashes;
}

describe('boundaries', () => {
  it('dashes a strict boundary and draws an inclusive one solid, whatever the row style', () => {
    expect(strokeOf(curveStyle(1), { region: { side: 'below', strict: true } } as never).dash).toEqual(STRICT_DASH);
    expect(strokeOf(curveStyle(1), { region: { side: 'below', strict: false } } as never).dash).toEqual([]);
    // An equation keeps its row's own dash, as a function does.
    expect(strokeOf(curveStyle(1), { region: null } as never).dash).toEqual(curveStyle(1).dash);
    const strict = strokeDashes(paint(['y<2x+1']).calls);
    expect(strict[strict.length - 1]).toEqual(STRICT_DASH);
    const inclusive = strokeDashes(paint(['y<=2x+1']).calls);
    expect(inclusive[inclusive.length - 1]).toEqual([]);
  });

  it('draws x = 3 as a vertical line at x = 3, from the bottom of the view to the top', () => {
    const { calls, entries } = paint(['x=3']);
    const boundary = entries[0]!.relation!.boundary;
    expect(boundary).toHaveLength(1);
    const xs = new Set<number>(), ys: number[] = [];
    for (let at = 0; at < boundary[0]!.length; at += 2) { xs.add(boundary[0]![at]!); ys.push(boundary[0]![at + 1]!); }
    expect([...xs]).toEqual([3]);
    expect(Math.min(...ys)).toBe(-10);
    expect(Math.max(...ys)).toBe(10);
    const column = MARGINS.left + xToPx(view, rect, 3);
    const path = calls.filter(call => call.name === 'moveTo' || call.name === 'lineTo').slice(-boundary[0]!.length / 2);
    for (const call of path) expect(call.args[0]).toBeCloseTo(column, 9);
    expect(calls.filter(call => call.name === 'fillText').map(call => call.args[0])).toContain('r1');
  });
});

describe('regions', () => {
  it('fills a region before any boundary: a clip of its polygons, a tint, then hatch lines at the row\'s angle', () => {
    const { calls } = paint(['y<2x+1']);
    const plotClip = calls.findIndex(call => call.name === 'clip');
    const regionClip = calls.findIndex((call, index) => index > plotClip && call.name === 'clip');
    expect(regionClip).toBeGreaterThan(plotClip);
    expect(calls.slice(plotClip + 1, regionClip).some(call => call.name === 'closePath')).toBe(true);
    const tint = calls.findIndex((call, index) => index > regionClip && call.name === 'fillRect');
    expect(calls[tint - 1]).toEqual({ name: 'set fillStyle', args: [`rgba(0, 86, 158, ${HATCH.tintAlpha})`] });
    // The hatch lines run at 45 degrees for the first style: equal steps across and up on the page.
    const firstLine = calls.findIndex((call, index) => index > tint && call.name === 'moveTo');
    const [x0, y0] = calls[firstLine]!.args as number[], [x1, y1] = calls[firstLine + 1]!.args as number[];
    expect(Math.abs((y1! - y0!) / (x1! - x0!))).toBeCloseTo(Math.tan(hatchAngle(0) * Math.PI / 180), 9);
    expect(y1! - y0!).toBeLessThan(0);
  });

  it('hatches two rows in different directions, so where they overlap the hatching crosses', () => {
    expect(new Set(HATCH.angles).size).toBe(HATCH.angles.length);
    expect(hatchAngle(0)).not.toBe(hatchAngle(1));
    const { calls } = paint(['y<2x+1', 'y>=-x-2']);
    const slopes = new Set<string>();
    const plotClip = calls.findIndex(call => call.name === 'clip');
    calls.forEach((call, index) => {
      const next = calls[index + 1];
      if (index < plotClip) return;
      if (call.name !== 'moveTo' || next?.name !== 'lineTo') return;
      const [x0, y0] = call.args as number[], [x1, y1] = next.args as number[];
      if (Math.hypot(x1! - x0!, y1! - y0!) > 500) slopes.add(((y1! - y0!) / (x1! - x0!)).toFixed(6));
    });
    expect(slopes).toEqual(new Set([(-1).toFixed(6), (1).toFixed(6)]));
  });

  it('shades nothing for an equation, and nothing where the relation has no value', () => {
    expect(paint(['x^2+y^2=25']).entries[0]!.relation!.fills).toEqual([]);
    const clipped = paint(['y<sqrt(x)']).entries[0]!.relation!;
    for (const polygon of clipped.fills) for (let at = 0; at < polygon.length; at += 2) expect(polygon[at]).toBeGreaterThanOrEqual(0);
  });
});

describe('contrast', () => {
  it('drops the tint and draws darker hatching when more contrast is asked for', () => {
    const { calls } = paint(['y<2x+1'], { kind: 'more' });
    expect(calls.some(call => call.name === 'set fillStyle' && String(call.args[0]).startsWith('rgba('))).toBe(false);
    expect(calls.some(call => call.name === 'set strokeStyle' && call.args[0] === curveStyle(0).colour)).toBe(true);
  });

  it('draws in the system\'s two colours alone in forced colours, telling rows apart by dash and hatch', () => {
    const forced: Contrast = { kind: 'forced', ink: 'rgb(255, 255, 0)', page: 'rgb(0, 0, 0)' };
    const { calls } = paint(['y<2x+1', 'x^2+y^2<=25', 'x=3'], forced);
    const colours = new Set(calls.filter(call => call.name === 'set strokeStyle' || call.name === 'set fillStyle').map(call => call.args[0]));
    expect(colours).toEqual(new Set([forced.ink, forced.page]));
    const dashes = strokeDashes(calls).map(dash => dash.join(','));
    expect(dashes).toContain(STRICT_DASH.join(','));
    expect(dashes).toContain(curveStyle(2).dash.join(','));
  });
});

describe('words for the legend', () => {
  const shapeOf = (row: string, index = 0) => paint(index ? [...Array.from({ length: index }, () => ''), row] : [row]).entries[index]!.relation!;

  it('says which side is shaded, how it is hatched and what the dash means', () => {
    expect(regionFacts(shapeOf('y<2x+1'), 0)).toBe('Shaded below its boundary. Hatched with lines rising to the right. Its boundary is dashed: points on it are not included.');
    expect(regionFacts(shapeOf('y>=-x-2'), 1)).toBe('Shaded above its boundary. Hatched with lines falling to the right. Its boundary is solid: points on it are included.');
    expect(regionFacts(shapeOf('x<3'), 2)).toBe('Shaded left of its boundary. Hatched with lines running across. Its boundary is dashed: points on it are not included.');
    expect(regionFacts(shapeOf('x^2+y^2<=25'), 3)).toBe('Shaded where it holds. Hatched with lines running up and down. Its boundary is solid: points on it are included.');
  });

  it('says an equation is a curve, what the grid can miss, and when nothing of it is in view', () => {
    const circle = shapeOf('x^2+y^2=25');
    expect(relationFacts(circle, 0, view, rect.height)).toBe(`Drawn as a curve. Found on a grid ${circle.gridPx} pixels apart: a part smaller than that can be missed, and so can a curve where the two sides touch without crossing.`);
    expect(relationFacts(shapeOf('x=30'), 0, view, rect.height)).toBe('Drawn as a curve. None of it was found in this view.');
    expect(relationFacts(shapeOf('x^2+y^2<1/1000000'), 0, view, rect.height)).toMatch(/None of it was found in this view\./);
    expect(relationFacts(shapeOf('x<30'), 0, view, rect.height)).not.toMatch(/None of it/);
    expect(relationFacts(shapeOf('x=1/y'), 0, view, rect.height)).toMatch(/^Drawn as a curve\. The curve breaks near y = 0\./);
  });
});
