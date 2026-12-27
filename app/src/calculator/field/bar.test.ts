import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import { draw } from './draw';
import { FieldModel } from './model';

/** Every fraction that is drawn for `text`, as its attributes. */
function fractions(text: string): Record<string, unknown>[] {
  const found: Record<string, unknown>[] = [];
  const walk = (node: unknown): void => {
    if (Array.isArray(node)) { node.forEach(walk); return; }
    if (typeof node !== 'object' || node === null) return;
    const { type, props } = node as VNode<{ children?: unknown }>;
    if (type === 'mfrac') found.push(props as Record<string, unknown>);
    walk(props.children);
  };
  walk(draw(new FieldModel(text).state.row));
  return found;
}

describe('the bar of a fraction (#719)', () => {
  it('is one px in every fraction, also one inside another and the d/dx of a derivative', () => {
    for (const [text, count] of [['2/3+1/6', 2], ['1/(2+3/4)', 2], ['derivative(x^2,1)', 1], ['x^(1/2)', 1]] as const) {
      const all = fractions(text);
      expect(all, text).toHaveLength(count);
      for (const one of all) expect(one.linethickness, text).toBe('1px');
    }
  });
});
