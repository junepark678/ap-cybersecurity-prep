import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import type { SaveStatus } from '../../storage';
import { text } from '../../text/catalogue';
import { Completion, GUIDANCE, type CompletionProps } from './Completion';

type Json = Record<string, any>;
type Visit = (node: VNode<Json> | string) => void;

/** Every element and string of a rendered tree without a DOM: a component is drawn by calling it, as Preact does. */
function walk(node: unknown, visit: Visit): void {
  if (Array.isArray(node)) { node.forEach(child => walk(child, visit)); return; }
  if (typeof node === 'string' || typeof node === 'number') { visit(String(node)); return; }
  if (!node || typeof node !== 'object') return;
  const vnode = node as VNode<Json>;
  if (typeof vnode.type === 'function') { walk((vnode.type as (props: Json) => unknown)(vnode.props), visit); return; }
  visit(vnode);
  walk(vnode.props?.children, visit);
}
const nodes = (tree: unknown) => { const out: VNode<Json>[] = []; walk(tree, node => { if (typeof node !== 'string') out.push(node); }); return out; };
const words = (tree: unknown) => { const out: string[] = []; walk(tree, node => { if (typeof node === 'string') out.push(node); }); return out; };
const byClass = (tree: unknown, name: string) => nodes(tree).filter(node => String(node.props?.class ?? '').split(' ').includes(name));
const buttons = (tree: unknown) => nodes(tree).filter(node => node.type === 'button');
const label = (button: VNode<Json>) => words(button.props.children).join('');

const draw = (save: SaveStatus | null, props: Partial<CompletionProps> = {}) =>
  Completion({ save, onReturnHome: () => {}, onRetry: () => {}, ...props });

/** Every catalogue string that says or implies the attempt was stored or sent. */
const SAVE_CLAIMS = [text.saveSaved];
const SAVE_WORDS = /\b(saved|submitted|sent|uploaded|stored)\b/i;

describe('the completion screen (#94)', () => {
  it('draws the strip, heading, save line, card and pill in that order (UI-END-01)', () => {
    const tree = draw('saved');
    const order = nodes(tree).map(node => String(node.props?.class ?? '')).filter(name => /^Completion__(strip|heading|status|card|action)\b/.test(name)).map(name => name.split(' ')[0]);
    expect(order).toEqual(['Completion__strip', 'Completion__heading', 'Completion__status', 'Completion__card', 'Completion__action']);
    expect(byClass(tree, 'Artwork--completion-motif')).toHaveLength(1);
    expect(byClass(tree, 'Artwork--completion-illustration')).toHaveLength(1);
    // The illustration is inside the card, the pill outside it.
    const [card] = byClass(tree, 'Completion__card');
    expect(byClass(card, 'Artwork--completion-illustration')).toHaveLength(1);
    expect(buttons(card)).toEqual([]);
  });

  it('holds exactly three guidance groups of our own words (UI-END-03)', () => {
    const groups = byClass(draw('saved'), 'Completion__group');
    expect(groups).toHaveLength(3);
    expect(groups.map(group => words(group))).toEqual(GUIDANCE.map(([title, body]) => [title, body]));
  });

  it('offers Help and Home in the strip and Return to Homepage below the card, and no Results control (DEC-31)', () => {
    const calls: string[] = [];
    const tree = draw('saved', { onReturnHome: () => calls.push('home'), onHelp: () => calls.push('help') });
    expect(buttons(tree).map(label)).toEqual([text.help, text.home, text.returnHome]);
    expect(buttons(tree).map(label), 'Results opens from home only').not.toContain(text.results);
    for (const button of buttons(tree)) button.props.onClick({ preventDefault() {} });
    expect(calls).toEqual(['help', 'home', 'home']);
    const [pill] = byClass(tree, 'Pill--attention');
    expect(label(pill)).toBe(text.returnHome);
  });

  it('says the answers are saved only once storage accepted the write (DEC-30)', () => {
    const lines: [SaveStatus | null, string][] = [
      [null, text.saveSaving], ['pending', text.saveSaving], ['saved', text.saveSaved],
      ['failed', text.saveFailed], ['unavailable', text.saveUnavailable], ['superseded', text.saveSuperseded],
    ];
    for (const [save, line] of lines) {
      const shown = words(draw(save));
      expect(shown, String(save)).toContain(line);
      const claims = SAVE_CLAIMS.filter(claim => shown.includes(claim));
      expect(claims, String(save)).toEqual(save === 'saved' ? [text.saveSaved] : []);
    }
  });

  it('warns with a retry when the write failed or storage is unavailable, and never otherwise', () => {
    for (const save of ['failed', 'unavailable'] as const) {
      let retried = 0;
      const tree = draw(save, { onRetry: () => { retried += 1; } });
      const [alert] = nodes(tree).filter(node => node.props?.role === 'alert');
      expect(alert, save).toBeDefined();
      const [retry] = buttons(alert);
      expect(label(retry)).toBe(text.saveRetry);
      retry.props.onClick({ preventDefault() {} });
      expect(retried).toBe(1);
    }
    for (const save of [null, 'pending', 'saved', 'superseded'] as const) {
      expect(nodes(draw(save)).filter(node => node.props?.role === 'alert'), String(save)).toEqual([]);
      expect(buttons(draw(save)).map(label), String(save)).not.toContain(text.saveRetry);
    }
  });

  it('makes no claim of saving, submitting or exporting outside the save line', () => {
    for (const save of ['failed', 'unavailable', null] as const) {
      const line: string[] = [text.saveFailed, text.saveUnavailable, text.saveSaving];
      const outside = words(draw(save)).filter(word => !line.includes(word));
      for (const word of outside) expect(word, `${save}: ${word}`).not.toMatch(SAVE_WORDS);
    }
    // ADR 0002 section 13: no string names an export result or a file.
    for (const word of words(draw('saved'))) expect(word).not.toMatch(/export|download|\.json|file/i);
  });

  it('marks the heading focusable for the shell to focus and gives the strip and card names', () => {
    const tree = draw('saved');
    const [heading] = nodes(tree).filter(node => node.type === 'h1');
    expect(heading.props.tabIndex).toBe(-1);
    expect(words(heading)).toEqual([text.completionHeading]);
    expect(nodes(tree).find(node => node.type === 'nav')?.props['aria-label']).toBe(text.completionLinks);
    expect(byClass(tree, 'Completion__card')[0].props['aria-label']).toBe(text.completionGuidance);
  });
});
