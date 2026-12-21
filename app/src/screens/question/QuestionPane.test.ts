import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import type { OptionId } from '../../engine';
import { full } from '../../testing/session-support';
import { t, text } from '../../text/catalogue';
import { ChoiceGroup, Choices, type ChoiceGroupProps } from './Choices';
import { QuestionPane, type QuestionPaneProps } from './QuestionPane';
import { PaperParts, type PaperPartsProps } from './Responses';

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
    question, exam: full.pack.exam, selected, onChoose: () => {}, focusChoice: () => {}, onFocusChoice: () => {}, onLeave: () => {},
    stop: selected ? ['A', 'B', 'C', 'D'].indexOf(selected) : 0, ...props,
  } as ChoiceGroupProps);
}
const pane = (props: Partial<QuestionPaneProps> = {}) => QuestionPane({
  question, exam: full.pack.exam, selected: null, marked: false, eliminatorMode: false, onChoose: () => {}, onMark: () => {},
  read: () => ({ attempt: 'attempt-1', item: question.id, readOnly: false, selected: props.selected ?? null, eliminated: props.eliminated ?? [] }), ...props,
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

  it('draws the Option Eliminator toggle in its state and asks for the other mode (UI-QBAR-06, DEC-36)', () => {
    const toggle = (tree: unknown) => nodes(tree).find(node => node.props?.['aria-label'] === text.optionEliminator)!;
    expect(toggle(pane()).props['aria-pressed']).toBe(false);
    expect(toggle(pane({ eliminatorMode: true })).props['aria-pressed']).toBe(true);
    expect(toggle(pane({ eliminatorMode: true })).props.class).toContain('IconButton--on');
    expect(() => toggle(pane()).props.onClick(new Event('click')), 'inert without a handler').not.toThrow();
    const asked: boolean[] = [];
    toggle(pane({ onEliminator: on => { asked.push(on); } })).props.onClick(new Event('click'));
    toggle(pane({ eliminatorMode: true, onEliminator: on => { asked.push(on); } })).props.onClick(new Event('click'));
    expect(asked).toEqual([true, false]);
  });

  it('passes the struck choices and the mode down to the choices (#83)', () => {
    const tree = pane({ eliminatorMode: true, eliminated: ['C'], onEliminate: () => {} });
    expect(radios(tree).map(radio => radio.props.class)).toEqual(['Choice', 'Choice', 'Choice Choice--eliminated', 'Choice']);
    expect(controls(tree)).toHaveLength(4);
  });
});

const controls = (tree: unknown) => nodes(tree).filter(node => node.type === 'button' && node.props?.['data-control']);
const rows = (tree: unknown) => byClass(tree, 'ChoiceRow');

describe('the option eliminator on the choices (#83)', () => {
  it('shows no outer control while the mode is off, and one per row while it is on (UI-ELM-01, UI-ELM-02)', () => {
    expect(controls(group({ onEliminate: () => {} }))).toEqual([]);
    expect(controls(group({ eliminatorMode: true })), 'no controls without a handler').toEqual([]);
    const on = group({ eliminatorMode: true, onEliminate: () => {} });
    expect(controls(on).map(control => control.props['aria-label'])).toEqual(['A', 'B', 'C', 'D'].map(letter => t('eliminateChoice', { letter })));
    // The controls follow the radio group in row order, regardless of the selected option (DEC-12).
    const radioGroup = nodes(on).find(node => node.props.role === 'radiogroup')!;
    expect(radios(radioGroup)).toHaveLength(4);
    expect(controls(radioGroup)).toEqual([]);
    const order = nodes(on).map(node => node.props.role ?? node.props['data-control']).filter(Boolean);
    expect(order).toEqual(['radiogroup', 'radio', 'radio', 'radio', 'radio', 'A', 'B', 'C', 'D']);
    for (const [index, row] of rows(on).entries()) {
      expect(row.props['data-row']).toBe(['A', 'B', 'C', 'D'][index]);
      expect(radios(row)).toHaveLength(1);
      expect(controls(on)[index].props['data-control']).toBe(row.props['data-row']);
    }
    // The boxes are the same elements with the same classes and stops whether the mode is on or off.
    expect(radios(on).map(radio => [radio.props.class, radio.props.tabIndex])).toEqual(radios(group({})).map(radio => [radio.props.class, radio.props.tabIndex]));
  });

  it('draws a struck choice greyed with the line across its row and an Undo control, and says so to assistive technology (UI-CHOICE-09, UI-ELM-03)', () => {
    const tree = group({ eliminated: ['B', 'D'], eliminatorMode: true, onEliminate: () => {} });
    const all = radios(tree);
    expect(all.map(radio => radio.props.class)).toEqual(['Choice', 'Choice Choice--eliminated', 'Choice', 'Choice Choice--eliminated']);
    expect(rows(tree).map(row => byClass(row, 'ChoiceRow__strike').length)).toEqual([0, 1, 0, 1]);
    for (const strike of byClass(tree, 'ChoiceRow__strike')) expect(strike.props['aria-hidden']).toBe('true');
    // The radio keeps its name and is described as eliminated by a hidden line of our own words.
    const described = all[1].props['aria-describedby'];
    expect(described).toBe('q1-option-B--state');
    const state = nodes(tree).find(node => node.props?.id === described)!;
    expect(state.props.hidden).toBe(true);
    expect(words(state)).toEqual([text.choiceEliminated]);
    expect(all[0].props['aria-describedby']).toBeUndefined();
    expect(all[1].props['aria-labelledby']).toBe('q1-option-B--letter q1-option-B--text');
    // The struck rows' controls read Undo, bold and underlined; the others stay our eliminate icon button.
    const [a, b] = controls(tree);
    expect(words(b)).toEqual([text.undo]);
    expect(b.props['aria-label']).toBe(t('undoElimination', { letter: 'B' }));
    expect(b.props['aria-label'].startsWith(text.undo), 'the visible label starts the name').toBe(true);
    expect(b.props.class).toContain('TextButton--underlined');
    expect(a.props.class).toContain('IconButton--choice');
    expect(nodes(a).some(node => String(node.props?.class ?? '').includes('Icon--strike'))).toBe(true);
    expect(words(a)).toEqual([]);
  });

  it('keeps the strikes while the mode is off, with no controls (DEC-36)', () => {
    const tree = group({ eliminated: ['A'], eliminatorMode: false, onEliminate: () => {} });
    expect(radios(tree)[0].props.class).toBe('Choice Choice--eliminated');
    expect(byClass(tree, 'ChoiceRow__strike')).toHaveLength(1);
    expect(controls(tree)).toEqual([]);
  });

  it('asks to strike a standing choice and to restore a struck one, and never chooses (DEC-12, DEC-35)', () => {
    const asked: [string, boolean][] = [];
    const chosen: OptionId[] = [];
    const tree = group({ eliminated: ['C'], eliminatorMode: true, onChoose: option => { chosen.push(option); }, onEliminate: (option, eliminated) => { asked.push([option, eliminated]); } });
    for (const control of controls(tree)) control.props.onClick(new Event('click'));
    expect(asked).toEqual([['A', true], ['B', true], ['C', false], ['D', true]]);
    expect(chosen).toEqual([]);
    // Every control is a real button in the Tab order, and the same button in both states, so focus stays on it.
    for (const control of controls(tree)) {
      expect(control.props.type).toBe('button');
      expect(control.props.tabIndex).toBeUndefined();
    }
    expect(controls(group({ eliminatorMode: true, onEliminate: () => {} }))[2].type).toBe(controls(tree)[2].type);
  });

  it('let a press on a struck box choose it, which the engine turns into restore and select (DEC-35)', () => {
    const chosen: OptionId[] = [];
    const radio = radios(group({ eliminated: ['B'], onChoose: option => { chosen.push(option); } }))[1];
    radio.props.onClick({ currentTarget: { ownerDocument: { getSelection: () => null } }, clientX: 0, clientY: 0, detail: 1 } as unknown as MouseEvent);
    radio.props.onKeyDown(key({ key: ' ', code: 'Space' }));
    expect(chosen).toEqual(['B', 'B']);
  });
});

describe('the answer choices (#78)', () => {
  it('lay out one grid row per profile letter, so a fifth choice stays under the fourth (#341, R1)', () => {
    const five = { ...question, options: { ...question.options, E: question.options.A } } as typeof question;
    const letters = ['A', 'B', 'C', 'D', 'E'] as OptionId[];
    const tree = group({ question: five, letters, eliminatorMode: true, onEliminate: () => {} });
    expect(byClass(tree, 'Choices')[0].props.style).toEqual({ '--choice-rows': '5' });
    expect(radios(tree).map(radio => radio.props['data-option'])).toEqual(letters);
    expect(nodes(tree).filter(node => node.props?.['data-control']).map(node => node.props['data-control'])).toEqual(letters);
    expect(byClass(group({}), 'Choices')[0].props.style).toEqual({ '--choice-rows': '4' });
  });

  it('take no answer when they show an earlier part\'s prompt to read', () => {
    const chosen: OptionId[] = [];
    const tree = group({ readOnly: true, onChoose: option => { chosen.push(option); } });
    expect(nodes(tree).find(node => node.props.role === 'radiogroup')!.props['aria-readonly']).toBe('true');
    const radio = radios(tree)[1];
    radio.props.onClick({ currentTarget: { ownerDocument: { getSelection: () => null } }, clientX: 0, clientY: 0, detail: 1 } as unknown as MouseEvent);
    radio.props.onKeyDown(key({ key: ' ', code: 'Space' }));
    expect(chosen).toEqual([]);
    expect(nodes(group({})).find(node => node.props.role === 'radiogroup')!.props['aria-readonly']).toBeUndefined();
  });

  it('are a radio group of four radios named by letter and text (UI-CHOICE-01)', () => {
    const tree = group({});
    const groups = nodes(tree).filter(node => node.props.role === 'radiogroup');
    expect(groups).toHaveLength(1);
    expect(groups[0].props['aria-label']).toBe(text.answerChoices);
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

  it('draw option text as text, never as markup', () => {
    const hostile = { ...question, options: { ...question.options, A: [{ type: 'paragraph', text: '<img src=x onerror=alert(1)>' }] } } as unknown as typeof question;
    const tree = group({ question: hostile });
    expect(words(radios(tree)[0])).toContain('<img src=x onerror=alert(1)>');
    expect(nodes(tree).some(node => Object.keys(node.props ?? {}).some(prop => /^(dangerouslySetInnerHTML|innerHTML)$/.test(prop)))).toBe(false);
  });
});

describe('a handwritten question in written parts (#360)', () => {
  const parts = ['a', 'b', 'c'].map(part => ({ part, content: `Stem of part ${part}` }));
  const draw = (props: Partial<PaperPartsProps> = {}) => PaperParts({
    id: 'paper-q3', number: 3, parts, done: ['b'], calculator: 'off', section: 'Section 1', onDone: () => {}, ...props,
  });
  const inputs = (tree: unknown) => nodes(tree).filter(node => node.type === 'input');

  it('heads each part, says which booklet page it is written on, and gives it its own mark, with nothing typed', () => {
    const tree = draw();
    const all = words(tree);
    expect(all).toEqual(expect.arrayContaining([
      t('paperPartsLead', { number: 3 }), text.paperPartsHint, text.paperPartsNoCalculator,
      ...['a', 'b', 'c'].flatMap(part => [t('paperPart', { part }), `Stem of part ${part}`, t('paperPartWhere', { number: 3, part }),
        t('paperPartDone', { part })]),
      t('paperPartsProgress', { done: 1, total: 3 }),
    ]));
    expect(byClass(tree, 'PaperParts__list')[0].props['aria-label']).toBe(t('paperPartsList', { number: 3 }));
    const items = byClass(tree, 'PaperPart');
    expect(items.map(item => [item.props['data-part'], item.props['data-done']])).toEqual([['a', undefined], ['b', ''], ['c', undefined]]);
    // Each part is a region named by its own heading.
    const sections = byClass(tree, 'PaperPart__section');
    const headings = byClass(tree, 'PaperPart__title');
    expect(sections.map(section => section.props['aria-labelledby'])).toEqual(headings.map(heading => heading.props.id));
    expect(new Set(headings.map(heading => heading.props.id)).size).toBe(3);
    expect(inputs(tree).map(input => [input.props.type, input.props.checked, input.props.disabled])).toEqual([
      ['checkbox', false, false], ['checkbox', true, false], ['checkbox', false, false],
    ]);
    expect(nodes(tree).filter(node => node.type === 'textarea' || (node.type === 'input' && node.props.type !== 'checkbox'))).toEqual([]);
    expect(words(draw({ done: ['a', 'b', 'c'] }))).toContain(t('paperPartsProgressAll', { total: 3 }));
  });

  it('states a permitted calculator by its kind, and reports each mark by part', () => {
    expect(words(draw({ calculator: 'graphing' }))).toContain(t('paperPartsCalculator', { mode: text.calculatorGraphing }));
    expect(words(draw({ calculator: 'switchable' }))).toContain(t('paperPartsCalculator', { mode: text.calculatorSwitchable }));
    const marks: [string, boolean][] = [];
    const tree = draw({ onDone: (part, done) => marks.push([part, done]) });
    inputs(tree).forEach((input, index) => input.props.onChange({ currentTarget: { checked: index !== 1 } }));
    expect(marks).toEqual([['a', true], ['b', false], ['c', true]]);
  });

  it('shows an earlier section\'s question to read: its marks fixed and no calculator line', () => {
    const tree = draw({ readOnly: true, calculator: 'graphing' });
    const all = words(tree);
    expect(all).toEqual(expect.arrayContaining([t('paperPartsReadOnlyLead', { section: 'Section 1' }), text.paperPartsReadOnlyHint,
      t('paperPartWhereReadOnly', { number: 3, part: 'a' })]));
    expect(byClass(tree, 'PaperParts__calculator')).toEqual([]);
    expect(inputs(tree).every(input => input.props.disabled === true)).toBe(true);
  });
});
