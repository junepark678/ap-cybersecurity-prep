import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { curveStyle, CURVE_STYLES, drawGraph, MARGINS, plotRectOf, type Context2D } from './draw';
import { plotJob } from './jobs';
import { xToPx } from './viewport';

/** A drawing context that records the calls the graph makes, in order. */
function recorder() {
  const calls: { name: string; args: unknown[] }[] = [];
  const target: Record<string, unknown> = { font: '', lineWidth: 1, fillStyle: '', strokeStyle: '', textAlign: 'left', textBaseline: 'top', lineJoin: 'miter', lineCap: 'butt' };
  const proxy = new Proxy(target, {
    get(object, name: string) {
      if (name in object) return object[name];
      if (name === 'measureText') return (text: string) => { calls.push({ name, args: [text] }); return { width: text.length * 7 }; };
      return (...args: unknown[]) => { calls.push({ name, args }); };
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
    drawGraph(ctx, { size, view, entries, styleIndex: [0], trace: { x: 2, y: 4, style: curveStyle(0), label: 'y1' }, fontFamily: 'sans-serif' });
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
