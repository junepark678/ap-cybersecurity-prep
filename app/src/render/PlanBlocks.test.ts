import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import { fixturePlan } from '../testing/plan-fixtures';
import { PlanBlocks, type PlanBlock } from './PlanBlocks';

type Json = Record<string, any>;

/** Every element and string of a rendered tree without a DOM: a component is drawn by calling it, as Preact does. */
function walk(node: unknown, visit: (node: VNode<Json> | string) => void): void {
  if (Array.isArray(node)) { node.forEach(child => walk(child, visit)); return; }
  if (typeof node === 'string' || typeof node === 'number') { visit(String(node)); return; }
  if (!node || typeof node !== 'object') return;
  const vnode = node as VNode<Json>;
  if (typeof vnode.type === 'function') { walk((vnode.type as (props: Json) => unknown)(vnode.props), visit); return; }
  visit(vnode);
  walk(vnode.props?.children, visit);
}
const nodes = (tree: unknown) => { const out: VNode<Json>[] = []; walk(tree, node => { if (typeof node !== 'string') out.push(node); }); return out; };
const words = (tree: unknown) => { const out: string[] = []; walk(tree, node => { if (typeof node === 'string') out.push(node); }); return out.join(''); };

/** The accessible name of a table as the DOM would compute it from `aria-labelledby`. */
function tableName(tree: unknown): string | null {
  const all = nodes(tree);
  const table = all.find(node => node.type === 'table');
  const by = table?.props['aria-labelledby'] as string | undefined;
  return by ? words(all.find(node => node.props?.id === by)) : null;
}

describe('a v2 stem through the shared renderer (#341)', () => {
  const stem = fixturePlan('fx-paper4').modules[0].items[0].stem as PlanBlock[];

  it('names a table by its authored alt text (R8)', () => {
    expect(stem.find(block => block.type === 'table')).toMatchObject({ alt: 'A two-column state table' });
    expect(tableName(PlanBlocks({ blocks: stem, scope: 'stem', exam: 'fx-paper4' }))).toBe('A two-column state table');
  });

  it('leaves a table with no alt text to the renderer\'s own generic name', () => {
    const plain = [{ type: 'table', columns: ['State'], rows: [['ready']] }] as PlanBlock[];
    expect(tableName(PlanBlocks({ blocks: plain, scope: 'stem', exam: 'fx-paper4' }))).toBeNull();
  });
});
