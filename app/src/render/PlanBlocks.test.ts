import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import { fixturePlan } from '../testing/plan-fixture';
import { PlanBlocks, type PlanBlock } from './PlanBlocks';

type Json = Record<string, any>;
const LEAVES = new Set(['MathRun', 'FormulaScroll', 'InlineFormula', 'FlowLabel', 'FlowDiagram']);

/** Every element and string of a rendered tree without a DOM: a component is drawn by calling it, as Preact does. */
function walk(node: unknown, visit: (node: VNode<Json> | string) => void): void {
  if (Array.isArray(node)) { node.forEach(child => walk(child, visit)); return; }
  if (typeof node === 'string' || typeof node === 'number') { visit(String(node)); return; }
  if (!node || typeof node !== 'object') return;
  const vnode = node as VNode<Json>;
  // Components with hooks or layout probes need a page; they are kept as nodes and read by their props here.
  if (typeof vnode.type === 'function' && LEAVES.has(vnode.type.name)) { visit(vnode); return; }
  if (typeof vnode.type === 'function') { walk((vnode.type as (props: Json) => unknown)(vnode.props), visit); return; }
  visit(vnode);
  walk(vnode.props?.children, visit);
}
const nodes = (tree: unknown) => { const out: VNode<Json>[] = []; walk(tree, node => { if (typeof node !== 'string') out.push(node); }); return out; };

describe('a v2 stem through the v2 renderer (#341, #435)', () => {
  const stem = fixturePlan('fx-paper4').modules[0].items[0].stem as PlanBlock[];

  it('names a table\'s scrolling region by its authored alt text (R8)', () => {
    expect(stem.find(block => block.type === 'table')).toMatchObject({ alt: 'A two-column state table' });
    const regions = nodes(PlanBlocks({ blocks: stem, scope: 'stem' })).filter(node => node.props?.role === 'region');
    expect(regions.map(node => node.props['aria-label'])).toContain('A two-column state table');
  });

  it('draws no formula source as text: each formula is an atomic MathML run (ADR 0005)', () => {
    const all = nodes(PlanBlocks({ blocks: stem, scope: 'stem' }));
    expect(all.some(node => node.type === 'code')).toBe(false);
    const formulas = all.filter(node => typeof node.type === 'function' && node.type.name === 'MathRun');
    expect(formulas.length).toBe(stem.filter(block => block.type === 'math-inline' || block.type === 'math-display').length);
  });
});
