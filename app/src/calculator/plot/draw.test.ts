import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileAll, compileFunction } from './compile';
import { curveStyle, CURVE_STYLES, drawGraph, MARGINS, plotRectOf, type Context2D } from './draw';
import { plotJob } from './jobs';
import { xToPx, yToPx } from './viewport';

/** A drawing context that records the calls the graph makes, in order. */
function recorder() {
  const calls: { name: string; args: unknown[]; align?: unknown }[] = [];
  const target: Record<string, unknown> = { font: '', lineWidth: 1, fillStyle: '', strokeStyle: '', textAlign: 'left', textBaseline: 'top', lineJoin: 'miter', lineCap: 'butt' };
  const proxy = new Proxy(target, {
    get(object, name: string) {
      if (name in object) return object[name];
      if (name === 'measureText') return (text: string) => { calls.push({ name, args: [text] }); return { width: text.length * 7 }; };
      return (...args: unknown[]) => { calls.push(name === 'fillText' ? { name, args, align: object.textAlign } : { name, args }); };
    },
    set(object, name: string, value) { object[name] = value; return true; }
  });
  return { ctx: proxy as unknown as Context2D, calls };
}

const view = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const size = { width: 700, height: 440 };
const rect = plotRectOf(size);

function paint(text: string) {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error('compile');
  const entries = finish(plotJob([fn], { view, columns: Math.floor(rect.width), height: rect.height }));
  const { ctx, calls } = recorder();
  drawGraph(ctx, { size, view, entries, styleIndex: [0], trace: null, fontFamily: 'sans-serif' });
  return { calls, entries };
}

/** The curve's own path: the calls between its beginPath and its stroke, which is the first stroke after the clip. */
function curvePath(calls: { name: string; args: unknown[] }[]) {
  const clip = calls.findIndex(call => call.name === 'clip');
  const stroke = calls.findIndex((call, index) => index > clip && call.name === 'stroke');
  let begin = stroke;
  while (calls[begin]!.name !== 'beginPath') begin -= 1;
  return calls.slice(begin + 1, stroke);
}

describe('drawing a curve', () => {
  it('starts a new subpath at every break, so no line is ever drawn across a pole', () => {
    const { calls, entries } = paint('1/x');
    const path = curvePath(calls);
    expect(path.filter(call => call.name === 'moveTo')).toHaveLength(entries[0]!.curve!.segments.length);
    expect(path.filter(call => call.name === 'moveTo')).toHaveLength(2);
    // The lineTo calls after the second moveTo all stay on the right of the axis (x > 0 in pixels).
    const second = path.map(call => call.name).lastIndexOf('moveTo');
    const centre = MARGINS.left + xToPx(view, rect, 0);
    for (const call of path.slice(second + 1)) expect(call.args[0] as number).toBeGreaterThanOrEqual(centre - 1);
    for (const call of path.slice(0, second)) if (call.name === 'lineTo') expect(call.args[0] as number).toBeLessThanOrEqual(centre + 1);
  });

  it('uses one subpath per piece of tan(x) and of floor(x)', () => {
    for (const text of ['tan(x)', 'floor(x)']) {
      const { calls, entries } = paint(text);
      expect(curvePath(calls).filter(call => call.name === 'moveTo')).toHaveLength(entries[0]!.curve!.segments.length);
    }
  });

  it('puts the curve inside the plot area and clips to it', () => {
    const { calls } = paint('x^2');
    const clip = calls.findIndex(call => call.name === 'clip');
    expect(calls[clip - 1]).toEqual({ name: 'rect', args: [MARGINS.left, MARGINS.top, rect.width, rect.height] });
    const point = curvePath(calls).find(call => call.name === 'lineTo')!;
    expect(point.args[0] as number).toBeGreaterThanOrEqual(MARGINS.left);
  });

  it('draws the axis names and tick labels as text, and names the curve at its end', () => {
    const { calls } = paint('x^2');
    const labels = calls.filter(call => call.name === 'fillText').map(call => call.args[0]);
    expect(labels).toEqual(expect.arrayContaining(['x', 'y', '-10', '0', '10', '-5', '5', 'y1']));
  });

  it('marks the trace point with a ring and its coordinates', () => {
    const fn = compileFunction({ id: 'f', text: 'x^2' }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const entries = finish(plotJob([fn], { view, columns: 600, height: rect.height }));
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size, view, entries, styleIndex: [0], trace: { x: 2, y: 4, style: curveStyle(0), label: 'y1', text: 'y1: (2, 4)' }, fontFamily: 'sans-serif' });
    expect(calls.some(call => call.name === 'arc')).toBe(true);
    expect(calls.filter(call => call.name === 'fillText').map(call => call.args[0])).toContain('y1: (2, 4)');
  });
});

describe('telling curves apart without colour', () => {
  it('gives each of the eight styles its own dash pattern and its own colour', () => {
    expect(new Set(CURVE_STYLES.map(style => style.dash.join(','))).size).toBe(CURVE_STYLES.length);
    expect(new Set(CURVE_STYLES.map(style => style.colour)).size).toBe(CURVE_STYLES.length);
  });

  it('keeps every curve colour at 4.5:1 or more against the white page', () => {
    const luminance = (hex: string) => {
      const channel = (offset: number) => { const value = Number.parseInt(hex.slice(offset, offset + 2), 16) / 255; return value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4; };
      return 0.2126 * channel(1) + 0.7152 * channel(3) + 0.0722 * channel(5);
    };
    for (const { colour } of CURVE_STYLES) expect(1.05 / (luminance(colour) + 0.05), colour).toBeGreaterThanOrEqual(4.5);
  });
});

describe('labels that follow the zoom and the width', () => {
  const labelsOf = (calls: { name: string; args: unknown[] }[]) => calls.filter(call => call.name === 'fillText').map(call => String(call.args[0]));

  it('prints distinct, exact tick labels for x from 1000 to 1000.001', () => {
    const deep = { xMin: 1000, xMax: 1000.001, yMin: -1, yMax: 1 };
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size, view: deep, entries: [], styleIndex: [], trace: null, fontFamily: 'sans-serif' });
    const ticks = labelsOf(calls).filter(label => /^1000/.test(label));
    expect(ticks.length).toBeGreaterThanOrEqual(3);
    expect(new Set(ticks).size).toBe(ticks.length);
    expect(ticks).toEqual(['1000', '1000.0002', '1000.0004', '1000.0006', '1000.0008', '1000.001']);
    // Nothing shown is cut to the whole number: the same label never stands for two ticks.
    expect(ticks.filter(label => label === '1000').length).toBeLessThanOrEqual(1);
  });

  it('keeps the last x label inside the canvas: 1000.001 is set to end at the edge, not centred on it', () => {
    const deep = { xMin: 1000, xMax: 1000.001, yMin: -1, yMax: 1 };
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size, view: deep, entries: [], styleIndex: [], trace: null, fontFamily: 'sans-serif' });
    const last = calls.find(call => call.name === 'fillText' && call.args[0] === '1000.001')!;
    expect(last.align).toBe('right');
    expect(last.args[1] as number).toBeLessThanOrEqual(size.width);
    const first = calls.find(call => call.name === 'fillText' && call.args[0] === '1000')!;
    expect(first.align).toBe('center');
  });

  it('keeps the tick labels of an ordinary view as they were', () => {
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size, view, entries: [], styleIndex: [], trace: null, fontFamily: 'sans-serif' });
    expect(labelsOf(calls)).toEqual(expect.arrayContaining(['-10', '-5', '0', '5', '10']));
  });

  it('thins the x ticks rather than let their labels touch, when the zoom makes the labels long', () => {
    const deep = { xMin: 123456.789, xMax: 123456.7895, yMin: -1, yMax: 1 };
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size: { width: 320, height: 300 }, view: deep, entries: [], styleIndex: [], trace: null, fontFamily: 'sans-serif' });
    const xLabels = calls.filter(call => call.name === 'fillText' && call.args[2] as number > 250).map(call => ({ text: String(call.args[0]), at: call.args[1] as number }));
    const ticks = xLabels.filter(label => /^123456/.test(label.text)).sort((a, b) => a.at - b.at);
    for (let index = 1; index < ticks.length; index += 1) {
      const gap = ticks[index]!.at - ticks[index - 1]!.at;
      expect(gap, `${ticks[index - 1]!.text} and ${ticks[index]!.text}`).toBeGreaterThanOrEqual(ticks[index]!.text.length * 7);
    }
  });

  it('stacks the names at the right-hand ends of curves that end together, so f(x) and h(x) are never printed over one another', () => {
    const small = { width: 320, height: 300 };
    const narrow = plotRectOf(small);
    const entries = ['f(x)=x', 'g(x)=x+0.2', 'h(x)=x+0.4'].map((text, index) => {
      const fn = compileFunction({ id: `r${index}`, text }, index, 'radians');
      if (!fn.ok) throw new Error('compile');
      return finish(plotJob([fn], { view, columns: Math.floor(narrow.width), height: narrow.height }))[0]!;
    });
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size: small, view, entries, styleIndex: [0, 1, 2], trace: null, fontFamily: 'sans-serif' });
    const placed = calls.filter(call => call.name === 'fillText' && ['f(x)', 'g(x)', 'h(x)'].includes(String(call.args[0])))
      .map(call => ({ text: String(call.args[0]), x: call.args[1] as number, y: call.args[2] as number }));
    expect(placed.map(label => label.text).sort()).toEqual(['f(x)', 'g(x)', 'h(x)']);
    for (const a of placed) for (const b of placed) {
      if (a.text >= b.text) continue;
      // Labels are 12px text drawn from their baseline: two that share a column of the page must be a line apart.
      expect(Math.abs(a.y - b.y) >= 12 || Math.abs(a.x - b.x) >= 28, `${a.text} at (${a.x}, ${a.y}) and ${b.text} at (${b.x}, ${b.y})`).toBe(true);
    }
  });

  it('terminates when a label lands a rounding error short of the one above it (a live hang in the asymptotes preset)', () => {
    // The page measured 928 x 520, a plot of 850 x 472. These are the curve ends the browser had, as data y: their
    // labels sit at 247.64, 234.69868447196555 and 249.63125 px, and h lands 13.99999999999994 below f's final place.
    const plotHeight = 472;
    const dataY = (px: number): number => 10 - (px - MARGINS.top) / plotHeight * 20;
    const ends = [['f(x)', dataY(247.64)], ['g(x)', dataY(234.69868447196555)], ['h(x)', dataY(249.63125)]] as const;
    const entries = ends.map(([label, y], index) => ({
      id: `r${index}`, label, text: label, failure: null, reason: 'plotted' as const,
      curve: { id: `r${index}`, label, segments: [[9, y, 10, y]], roots: [], rootsLimited: false, breaks: [], unresolved: [], zeroSpans: [], coarse: false, failure: null }
    }));
    const { ctx, calls } = recorder();
    // A hang fails by never returning: coming back is the main assertion, and the three names are a line apart.
    drawGraph(ctx, { size: { width: 928, height: 520 }, view, entries: entries as never, styleIndex: [0, 1, 2], trace: null, fontFamily: 'sans-serif' });
    const ys = calls.filter(call => call.name === 'fillText' && ['f(x)', 'g(x)', 'h(x)'].includes(String(call.args[0]))).map(call => call.args[2] as number).sort((a, b) => a - b);
    expect(ys).toHaveLength(3);
    expect(ys[1]! - ys[0]!).toBeGreaterThanOrEqual(14);
    expect(ys[2]! - ys[1]!).toBeGreaterThanOrEqual(14);
  });

  it('never prints a y label wider than its margin: y from 100000000 to 100000000.2 measures its labels from a round number (A-J4)', () => {
    const tall = { xMin: -1, xMax: 1, yMin: 1e8, yMax: 1e8 + 0.2 };
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size: { width: 320, height: 300 }, view: tall, entries: [], styleIndex: [], trace: null, fontFamily: 'sans-serif' });
    const texts = calls.filter(call => call.name === 'fillText').map(call => ({ text: String(call.args[0]), at: call.args[1] as number }));
    // Every label that stands in the margin to the left of the plot ends at its edge and fits (7 px a character in the recorder).
    const inMargin = texts.filter(label => label.at === MARGINS.left - 6);
    expect(inMargin.length).toBeGreaterThanOrEqual(3);
    for (const label of inMargin) expect(label.text.length * 7, label.text).toBeLessThanOrEqual(MARGINS.left - 8);
    expect(inMargin.map(label => label.text)).toEqual(expect.arrayContaining(['0', '0.1', '0.2']));
    expect(texts.map(label => label.text)).toContain('y labels are + 100000000');
  });

  it('prints no offset note for an ordinary view, and the labels as they were', () => {
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size, view, entries: [], styleIndex: [], trace: null, fontFamily: 'sans-serif' });
    expect(labelsOf(calls).some(label => label.startsWith('y labels are'))).toBe(false);
  });
});

describe('names at the right-hand ends of curves that end together at the top and the bottom (A-M8)', () => {
  it('lifts a stack at the bottom without dragging the names at the top with it: y of 9.99, 9.95, -9.9, -9.95, -9.99 on 320 x 240', () => {
    const small = { width: 320, height: 240 };
    const entries = [['a', 9.99], ['b', 9.95], ['c', -9.9], ['d', -9.95], ['e', -9.99]].map(([label, y], index) => ({
      id: `r${index}`, label: label as string, text: label as string, failure: null, reason: 'plotted' as const,
      curve: { id: `r${index}`, label: label as string, segments: [[9, y as number, 10, y as number]], roots: [], rootsLimited: false, breaks: [], unresolved: [], zeroSpans: [], coarse: false, failure: null }
    }));
    const { ctx, calls } = recorder();
    drawGraph(ctx, { size: small, view, entries: entries as never, styleIndex: [0, 1, 2, 3, 4], trace: null, fontFamily: 'sans-serif' });
    const placed = calls.filter(call => call.name === 'fillText' && ['a', 'b', 'c', 'd', 'e'].includes(String(call.args[0])))
      .map(call => ({ text: String(call.args[0]), x: call.args[1] as number, y: call.args[2] as number }))
      .sort((p, q) => p.text.localeCompare(q.text));
    expect(placed).toHaveLength(5);
    for (const a of placed) for (const b of placed) if (a.text < b.text) expect(Math.abs(a.y - b.y), `${a.text} and ${b.text}`).toBeGreaterThanOrEqual(14);
    // The two at the top stay at the top (the first line, then one line below it) and the three at the bottom stay at the bottom.
    const top = MARGINS.top + 14;
    expect(placed[0]!.y).toBe(top);
    expect(placed[1]!.y).toBe(top + 14);
    const bottom = MARGINS.top + plotRectOf(small).height - 2;
    expect(placed[4]!.y).toBe(bottom);
    expect(placed[3]!.y).toBe(bottom - 14);
    expect(placed[2]!.y).toBe(bottom - 28);
  });
});

/** A path row drawn on a panel of the real size, 399 by 247 pixels, as the calculator draws it, and the calls the graph made. */
function paintPath(text: string, shown = view) {
  const panel = { width: 399, height: 247 };
  const area = plotRectOf(panel);
  const compiled = compileAll([{ id: 'p', text }], 'radians');
  const entries = finish(plotJob(compiled, { view: shown, columns: Math.floor(area.width), height: area.height }));
  const { ctx, calls } = recorder();
  drawGraph(ctx, { size: panel, view: shown, entries, styleIndex: [0], trace: null, fontFamily: 'sans-serif' });
  return { calls, entry: entries[0]!, area, shown };
}

/** The pieces of the stroke as the canvas gets them: one list of y values (in pixels) for every moveTo. */
function strokedPieces(calls: { name: string; args: unknown[] }[]): number[][] {
  const pieces: number[][] = [];
  for (const call of curvePath(calls)) {
    if (call.name === 'moveTo') pieces.push([call.args[1] as number]);
    else if (call.name === 'lineTo') pieces[pieces.length - 1]!.push(call.args[1] as number);
  }
  return pieces;
}

describe('a path that steps is drawn as separate level strokes, on the real panel (#363)', () => {
  const zoomedOut = { xMin: -20, xMax: 20, yMin: -20, yMax: 20 };
  // A step under PATHS.jumpPx (a quarter unit on a view 40 tall is 1.25 pixels) is a one-pixel stair, drawn joined, and not a jump.
  for (const [name, text, shown] of [
    ['a half-unit step at the default zoom', '(t, 0.5floor(t)) : -2 <= t <= 2', view],
    ['a half-unit step after one zoom out', '(t, 0.5floor(t)) : -2 <= t <= 2', zoomedOut],
    ['a quarter-unit step at the default zoom', '(t, 0.25floor(t)) : -2 <= t <= 2', view]
  ] as const) {
    it(`has no stroke across ${name}`, () => {
      const { calls } = paintPath(text, shown);
      const pieces = strokedPieces(calls);
      // t from -2 to 2 passes four whole numbers' worth of levels: [-2,-1), [-1,0), [0,1), [1,2) and the end t = 2.
      expect(pieces.filter(piece => piece.length > 1)).toHaveLength(4);
      for (const piece of pieces) expect(Math.max(...piece) - Math.min(...piece), 'a level piece').toBeLessThan(0.01);
    });
  }

  it('puts the open ring of an excluded end where the last piece approaches it, not at the value of the excluded parameter', () => {
    const { calls, entry, area, shown } = paintPath('(t, floor(t)) : 0 <= t < 3');
    const end = entry.path!.ends.find(item => item.at === 'end')!;
    expect(end.closed).toBe(false);
    expect(end.x).toBeCloseTo(3, 4);
    expect(end.y).toBeCloseTo(2, 4);
    const rings = calls.filter(call => call.name === 'arc' && call.args[2] === 4.5);
    const at = (x: number, y: number) => rings.some(call => Math.abs((call.args[0] as number) - (MARGINS.left + xToPx(shown, area, x))) < 0.5 && Math.abs((call.args[1] as number) - (MARGINS.top + yToPx(shown, area, y))) < 0.5);
    expect(at(3, 2), 'a ring at (3, 2)').toBe(true);
    expect(at(3, 3), 'no ring at (3, 3)').toBe(false);
  });
});
