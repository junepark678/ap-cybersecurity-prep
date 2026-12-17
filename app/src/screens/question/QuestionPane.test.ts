import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import type { OptionId } from '../../engine';
import { full } from '../../testing/session-support';
import { t, text } from '../../text/catalogue';
import { ChoiceGroup, Choices, type ChoiceGroupProps } from './Choices';
import { QuestionPane, type QuestionPaneProps } from './QuestionPane';

type Json = Record<string, any>;
type Visit = (node: VNode<Json> | string) => void;

/**
 * Every element and string of a rendered tree without a DOM: a component is drawn by calling it, as Preact does.
 * `Choices` keeps hook state, so it is drawn as the stateless group it renders, with its Tab stop at rest.
 */
function walk(node: unknown, visit: Visit): void {
  if (Array.isArray(node)) { node.forEach(child => walk(child, visit)); return; }
  if (typeof node === 'string' || typeof node === 'number') { visit(String(node)); return; }
  if (!node || typeof node !== 'object') return;
  const vnode = node as VNode<Json>;
  if (vnode.type === Choices) { walk(group(vnode.props as unknown as ChoiceGroupProps), visit); return; }
  if (typeof vnode.type === 'function') { walk((vnode.type as (props: Json) => unknown)(vnode.props), visit); return; }
  visit(vnode);
  walk(vnode.props?.children, visit);
}
const nodes = (tree: unknown) => { const out: VNode<Json>[] = []; walk(tree, node => { if (typeof node !== 'string') out.push(node); }); return out; };
const words = (tree: unknown) => { const out: string[] = []; walk(tree, node => { if (typeof node === 'string') out.push(node); }); return out; };
const byClass = (tree: unknown, name: string) => nodes(tree).filter(node => String(node.props?.class ?? '').split(' ').includes(name));
const radios = (tree: unknown) => nodes(tree).filter(node => node.props?.role === 'radio');

const question = full.pack.section1.questions[0];
function group(props: Partial<ChoiceGroupProps>) {
  const selected = props.selected ?? null;
  return ChoiceGroup({
    press: { current: null },
    question, exam: full.pack.exam, selected, onChoose: () => {}, focusChoice: () => {}, onFocusChoice: () => {}, onLeave: () => {},
    stop: selected ? ['A', 'B', 'C', 'D'].indexOf(selected) : 0, ...props,
  } as ChoiceGroupProps);
}
const pane = (props: Partial<QuestionPaneProps> = {}) => QuestionPane({
  question, exam: full.pack.exam, selected: null, marked: false, eliminatorMode: false, onChoose: () => {}, onMark: () => {}, ...props,
});
const key = (init: Partial<KeyboardEvent>) => ({ altKey: false, ctrlKey: false, metaKey: false, shiftKey: false, repeat: false, code: '', preventDefault() {}, ...init }) as KeyboardEvent;

describe('the question pane (#78)', () => {
  it('draws the bar, its rule, the stem and the choices in column order (UI-QCOL-03)', () => {
    const tree = pane();
    const section = nodes(tree)[0];
    expect(section.props['aria-label']).toBe(t('questionLabel', { number: 1 }));
    const order = (section.props.children as VNode<Json>[]).filter(Boolean).map(child => (typeof child.type === 'function' ? child.type.name : child.props.class));
    expect(order).toEqual(['QuestionBar', 'Separator', 'Blocks', 'Choices']);
    expect(words(byClass(tree, 'QuestionBar__number'))).toEqual(['1']);
    expect(nodes(tree).find(node => node.props?.class?.includes?.('Separator--bar'))).toBeTruthy();
  });

  it('puts a stacked stimulus between the rule and the stem', () => {
    const blocks = [{ type: 'paragraph', text: 'Stacked evidence.' }] as const;
    const section = nodes(pane({ stimulus: { scope: 'q1-stimulus', blocks } }))[0];
    const scopes = nodes(section).filter(node => node.props?.['data-apcy-scope']).map(node => node.props['data-apcy-scope']);
    expect(scopes.slice(0, 2)).toEqual(['q1-stimulus', 'q1-stem']);
  });

  it('toggles Mark for Review through its handler and shows the marked state (UI-QBAR-04)', () => {
    const calls: boolean[] = [];
    const find = (tree: unknown) => nodes(tree).find(node => node.type === 'button' && words(node.props.children).join('') === text.markForReview)!;
    const unmarked = find(pane({ onMark: value => { calls.push(value); } }));
    expect(unmarked.props['aria-pressed']).toBe(false);
    unmarked.props.onClick(new Event('click'));
    const marked = find(pane({ marked: true, onMark: value => { calls.push(value); } }));
    expect(marked.props['aria-pressed']).toBe(true);
    expect(marked.props.class).toContain('TextButton--pressed');
    marked.props.onClick(new Event('click'));
    expect(calls).toEqual([true, false]);
  });

  it('draws the Option Eliminator toggle in its state, inert until B2.2 (UI-QBAR-06)', () => {
    const toggle = (tree: unknown) => nodes(tree).find(node => node.props?.['aria-label'] === text.optionEliminator)!;
    expect(toggle(pane()).props['aria-pressed']).toBe(false);
    expect(toggle(pane({ eliminatorMode: true })).props['aria-pressed']).toBe(true);
    expect(() => toggle(pane()).props.onClick(new Event('click'))).not.toThrow();
  });
});

describe('the answer choices (#78)', () => {
  it('are a radio group of four radios named by letter and text (UI-CHOICE-01)', () => {
    const tree = group({});
    expect(nodes(tree)[0].props.role).toBe('radiogroup');
    expect(nodes(tree)[0].props['aria-label']).toBe(text.answerChoices);
    const all = radios(tree);
    expect(all.map(radio => radio.props['data-option'])).toEqual(['A', 'B', 'C', 'D']);
    for (const radio of all) {
      const [letter, body] = radio.props['aria-labelledby'].split(' ');
      expect(nodes(radio).find(node => node.props?.id === letter)?.props.children).toBe(radio.props['data-option']);
      expect(nodes(radio).some(node => node.props?.id === body)).toBe(true);
    }
    expect(words(all[1]).join('')).toBe(`B${(question.options.B[0] as unknown as { text: string }).text}`);
  });

  it('check only the selected choice and put the Tab stop on it, or on A when blank', () => {
    const blank = radios(group({}));
    expect(blank.map(radio => radio.props['aria-checked'])).toEqual([false, false, false, false]);
    expect(blank.map(radio => radio.props.tabIndex)).toEqual([0, -1, -1, -1]);
    const chosen = radios(group({ selected: 'C' }));
    expect(chosen.map(radio => radio.props['aria-checked'])).toEqual([false, false, true, false]);
    expect(chosen.map(radio => radio.props.tabIndex)).toEqual([-1, -1, 0, -1]);
    expect(chosen.map(radio => radio.props.class)).toEqual(['Choice', 'Choice', 'Choice Choice--selected', 'Choice']);
  });

  it('choose on click, Space and Enter; arrow keys only move focus (DEC-33)', () => {
    const chosen: OptionId[] = [];
    const focused: number[] = [];
    const all = radios(group({ onChoose: option => { chosen.push(option); }, focusChoice: index => { focused.push(index); } }));
    const click = { currentTarget: { ownerDocument: { getSelection: () => null } } } as unknown as MouseEvent;
    all[1].props.onClick(click);
    all[2].props.onKeyDown(key({ key: ' ', code: 'Space' }));
    all[3].props.onKeyDown(key({ key: 'Enter', code: 'Enter' }));
    all[3].props.onKeyDown(key({ key: 'Enter', code: 'Enter', repeat: true }));
    all[0].props.onKeyDown(key({ key: ' ', code: 'Space', ctrlKey: true }));
    expect(chosen).toEqual(['B', 'C', 'D']);
    all[0].props.onKeyDown(key({ key: 'ArrowDown', code: 'ArrowDown' }));
    all[0].props.onKeyDown(key({ key: 'ArrowUp', code: 'ArrowUp' }));
    all[2].props.onKeyDown(key({ key: 'End', code: 'End' }));
    all[2].props.onKeyDown(key({ key: 'Unidentified', code: 'Home' }));
    expect(focused).toEqual([1, 3, 3, 0]);
    expect(chosen).toHaveLength(3);
  });

  it('do not choose when the click ends a text selection inside the box', () => {
    const chosen: OptionId[] = [];
    const radio = radios(group({ onChoose: option => { chosen.push(option); } }))[0];
    const inside = {};
    const element = { contains: (node: unknown) => node === inside, ownerDocument: { getSelection: () => ({ isCollapsed: false, anchorNode: inside }) } };
    radio.props.onPointerDown({ clientX: 10, clientY: 30 });
    radio.props.onClick({ currentTarget: element, clientX: 60, clientY: 30 } as unknown as MouseEvent);
    expect(chosen).toEqual([]);
    radio.props.onPointerDown({ clientX: 40, clientY: 30 });
    radio.props.onClick({ currentTarget: element, clientX: 40, clientY: 30 } as unknown as MouseEvent);
    expect(chosen).toEqual(['A']);
  });

  it('draw option text as text, never as markup', () => {
    const hostile = { ...question, options: { ...question.options, A: [{ type: 'paragraph', text: '<img src=x onerror=alert(1)>' }] } } as unknown as typeof question;
    const tree = group({ question: hostile });
    expect(words(radios(tree)[0])).toContain('<img src=x onerror=alert(1)>');
    expect(nodes(tree).some(node => Object.keys(node.props ?? {}).some(prop => /^(dangerouslySetInnerHTML|innerHTML)$/.test(prop)))).toBe(false);
  });
});
