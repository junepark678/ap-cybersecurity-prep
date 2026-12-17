import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import { t, text } from '../text/catalogue';
import { clampRatio, keyRatio, percentOf, pointerRatio, ratioOf, SPLIT_RATIO } from './split';
import { SplitLayout, type SplitLayoutProps } from './SplitPanes';

type Json = Record<string, any>;
/** Every element of a rendered tree without a DOM: a component is drawn by calling it, as Preact does. */
function nodes(node: unknown, out: VNode<Json>[] = []): VNode<Json>[] {
  if (Array.isArray(node)) { node.forEach(child => nodes(child, out)); return out; }
  if (!node || typeof node !== 'object') return out;
  const vnode = node as VNode<Json>;
  if (typeof vnode.type === 'function') return nodes((vnode.type as (props: Json) => unknown)(vnode.props), out);
  out.push(vnode);
  nodes(vnode.props?.children, out);
  return out;
}
const byClass = (tree: VNode<Json>[], name: string) => tree.filter(node => String(node.props?.class ?? '').split(' ').includes(name));
const layout = (props: Partial<SplitLayoutProps> = {}) => nodes(SplitLayout({
  left: 'evidence', right: 'question', leftKey: 'stimulus-s01', rightKey: 'question-9', leftLabel: 'Left', rightLabel: 'Right', ratio: 0.5, ...props,
}));

describe('the divider arithmetic (DEC-39)', () => {
  it('starts at equal halves and keeps every ratio between 30% and 70%', () => {
    expect(SPLIT_RATIO).toEqual({ min: 0.3, max: 0.7, initial: 0.5, step: 0.05 });
    expect(ratioOf(null)).toBe(0.5);
    expect(ratioOf(undefined)).toBe(0.5);
    expect(ratioOf(0.62)).toBe(0.62);
    expect(clampRatio(0.1)).toBe(0.3);
    expect(clampRatio(0.95)).toBe(0.7);
    expect(clampRatio(Number.NaN)).toBe(0.5);
    expect(percentOf(0.5)).toBe(50);
    expect(percentOf(0.6349)).toBe(63);
  });

  it('moves five points for Left and Right, reaches the limits with Home and End and resets with Enter', () => {
    expect(keyRatio('ArrowRight', 0.5)).toBe(0.55);
    expect(keyRatio('ArrowLeft', 0.5)).toBe(0.45);
    expect(keyRatio('ArrowLeft', 0.32)).toBe(0.3);
    expect(keyRatio('ArrowRight', 0.68)).toBe(0.7);
    expect(keyRatio('Home', 0.5)).toBe(0.3);
    expect(keyRatio('End', 0.5)).toBe(0.7);
    expect(keyRatio('Enter', 0.7)).toBe(0.5);
    expect(keyRatio('NumpadEnter', 0.3)).toBe(0.5);
    for (const key of ['ArrowUp', 'ArrowDown', 'Tab', ' ', 'a']) expect(keyRatio(key, 0.5)).toBeNull();
    // Repeated steps land on whole points, with no floating-point residue.
    let ratio = 0.3;
    for (let step = 0; step < 8; step += 1) ratio = keyRatio('ArrowRight', ratio)!;
    expect(ratio).toBe(0.7);
  });

  it('puts the divider centre under the pointer, within the range', () => {
    // 1016 px wide with a 16 px divider: 1000 px to share.
    expect(pointerRatio(508, 0, 1016, 16)).toBe(0.5);
    expect(pointerRatio(508, 100, 1016, 16)).toBe(0.4);
    expect(pointerRatio(0, 0, 1016, 16)).toBe(0.3);
    expect(pointerRatio(2000, 0, 1016, 16)).toBe(0.7);
    expect(pointerRatio(10, 0, 16, 16)).toBe(0.5);
  });
});

describe('the split layout (DEC-38 to DEC-40)', () => {
  it('draws left pane, divider and right pane in that order, sharing the room beside the divider by the ratio', () => {
    const tree = layout({ ratio: 0.35 });
    const root = tree[0];
    expect(root.props.class).toBe('SplitPanes');
    expect(root.props.style.gridTemplateColumns).toBe('minmax(0, 0.35fr) var(--divider-hit) minmax(0, 0.65fr)');
    const parts = (root.props.children as VNode<Json>[]).map(child => child.props.class);
    expect(parts).toEqual(['SplitPanes__pane SplitPanes__pane--left', 'SplitPanes__divider', 'SplitPanes__pane SplitPanes__pane--right']);
    expect(byClass(layout({ ratio: 0.9 }), 'SplitPanes')[0].props.style.gridTemplateColumns).toBe('minmax(0, 0.7fr) var(--divider-hit) minmax(0, 0.3fr)');
  });

  it('keys each scroll region by what it shows, so a kept key keeps the pane and a new key opens a new one at the top', () => {
    const [left, right] = byClass(layout(), 'SplitPanes__scroll');
    expect([left.key, right.key]).toEqual(['stimulus-s01', 'question-9']);
    expect([left.props.role, left.props['aria-label'], left.props.tabIndex]).toEqual(['region', 'Left', 0]);
    expect([right.props.role, right.props['aria-label'], right.props.tabIndex]).toEqual(['region', 'Right', 0]);
    expect(left.props.children).toBe('evidence');
    expect(right.props.children).toBe('question');
  });

  it('draws a fixed header above the left scroll region when given one', () => {
    const left = byClass(layout({ leftHeader: 'tabs' }), 'SplitPanes__pane--left')[0];
    expect((left.props.children as unknown[])[0]).toBe('tabs');
  });

  it('is a focusable separator that reports its range and value and controls the left pane', () => {
    const divider = byClass(layout({ ratio: 0.65, id: 'q' }), 'SplitPanes__divider')[0];
    expect(divider.props).toMatchObject({
      role: 'separator', tabIndex: 0, 'aria-orientation': 'vertical', 'aria-controls': 'q-left', 'aria-label': text.resizePanes,
      'aria-valuemin': 30, 'aria-valuemax': 70, 'aria-valuenow': 65, 'aria-valuetext': t('paneShares', { left: 65, right: 35 }),
    });
    expect(byClass(layout({ id: 'q' }), 'SplitPanes__pane--left')[0].props.id).toBe('q-left');
    expect(byClass([divider, ...nodes(divider.props.children)], 'SplitPanes__rule')).toHaveLength(1);
    expect(byClass(nodes(divider.props.children), 'SplitPanes__grip')).toHaveLength(1);
  });

  it('lays each pane\'s line reader mask over its scroll region alone, and only in the pane given a band (#88, DEC-53)', () => {
    const off = layout({ leftHeader: 'tabs' });
    expect(byClass(off, 'LineReader')).toEqual([]);
    const stages = byClass(off, 'SplitPanes__stage');
    expect(stages).toHaveLength(2);
    expect(stages.map(stage => nodes(stage.props.children).map(node => node.props.class))).toEqual([
      ['SplitPanes__scroll SplitPanes__scroll--left'], ['SplitPanes__scroll SplitPanes__scroll--right']]);
    const left = byClass(off, 'SplitPanes__pane--left')[0];
    expect((left.props.children as unknown[])[0], 'the fixed header stays outside the stage, so the mask never covers it').toBe('tabs');

    for (const [side, props] of [['left', { leftReader: 120 }], ['right', { rightReader: 120 }]] as const) {
      const tree = layout({ leftHeader: 'tabs', ...props });
      const masks = byClass(tree, 'LineReader');
      expect(masks, `one mask, in the ${side} pane`).toHaveLength(1);
      const masked = (node: VNode<Json>) => byClass(nodes(node.props.children), 'LineReader').length > 0;
      const stages = byClass(tree, 'SplitPanes__stage').filter(masked);
      expect(stages).toHaveLength(1);
      expect(byClass(nodes(stages[0].props.children), `SplitPanes__scroll--${side}`)).toHaveLength(1);
      expect(masks[0].props.style['--reader-top']).toBe('120px');
      expect(masked(byClass(tree, 'SplitPanes__divider')[0]), 'never over the divider').toBe(false);
    }
  });

  it('makes a pane active on a mouse or pen move with its client y, or on focus, but not on touch (#88, DEC-53)', () => {
    const calls: unknown[] = [];
    const [left, right] = byClass(layout({ onActivate: (side, start) => { calls.push([side, start]); } }), 'SplitPanes__stage');
    right.props.onPointerMove({ pointerType: 'mouse', clientY: 300 });
    right.props.onPointerMove({ pointerType: 'touch', clientY: 200 });
    left.props.onPointerMove({ pointerType: 'pen', clientY: 80 });
    left.props.onFocusIn({});
    expect(calls).toEqual([['right', { y: 300 }], ['left', { y: 80 }], ['left', null]]);
    expect(byClass(layout(), 'SplitPanes__stage')[0].props.onPointerMove, 'nothing listens without a handler').toBeUndefined();
  });

  it('marks a drag in progress', () => {
    expect(layout({ dragging: true })[0].props.class).toBe('SplitPanes SplitPanes--dragging');
  });
});
