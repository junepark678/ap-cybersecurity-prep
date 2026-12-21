import type { VNode } from 'preact';
import { h } from 'preact';
import { describe, expect, it } from 'vitest';
import type { Command } from '../../engine';
import { full, harness } from '../../testing/session-support';
import { calculatorText } from '../../text/calculator';
import { text } from '../../text/catalogue';
import { ExamFrame, type ExamFrameProps } from './ExamFrame';
import { frameModel, type FrameModel } from './model';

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

function at(index: number | 'review'): FrameModel {
  const session = harness();
  session.start();
  if (index === 'review') { session.send({ type: 'goToQuestion', index: 59 }); session.send({ type: 'next' }); }
  else if (index) session.send({ type: 'goToQuestion', index });
  return frameModel(session.engine.getState(), full.pack)!;
}
const draw = (model: FrameModel, props: Partial<ExamFrameProps> = {}) => ExamFrame({ model, onCommand: () => {}, ...props });

describe('the exam frame (#76)', () => {
  it('draws three bands: header, scrolling content and footer (UI-FRAME-01)', () => {
    const tree = draw(at(0));
    const body = byClass(tree, 'ExamFrame__body')[0];
    const bands = (body.props.children as VNode<Json>[]).filter(Boolean).map(child => child.type);
    expect(bands).toEqual(['header', 'main', 'footer']);
    expect(byClass(tree, 'ExamFrame__content')[0].props.tabIndex).toBe(0);
  });

  it('labels the header and footer controls in visual order (UI-HEAD-01, UI-FOOT-01, DEC-07, DEC-09)', () => {
    expect(buttons(draw(at(1))).map(label)).toEqual([text.directions, text.hideTimer, text.annotate, text.more, 'Question 2 of 60', text.back, text.next]);
    expect(words(byClass(draw(at(1)), 'ExamFrame__title')).join('')).toBe('Section I');
  });

  it('omits Back on question 1 and shows it from question 2 (UI-FOOT-06, DEC-13)', () => {
    expect(buttons(draw(at(0))).map(label)).not.toContain(text.back);
    expect(buttons(draw(at(1))).map(label)).toContain(text.back);
  });

  it('sends Next and Back to the engine as commands', () => {
    const sent: Command[] = [];
    const tree = draw(at(1), { onCommand: command => { sent.push(command); } });
    for (const button of buttons(tree)) if ([text.back, text.next].includes(label(button) as never)) button.props.onClick(new Event('click'));
    expect(sent).toEqual([{ type: 'back' }, { type: 'next' }]);
  });

  it('keeps only the tools the decisions keep and no device readout (DEC-15, DEC-01)', () => {
    const all = words(draw(at(0)));
    for (const absent of ['Reference', 'Calculator', '%']) expect(all.join(' ')).not.toContain(absent);
    expect(nodes(draw(at(0))).filter(node => String(node.props?.class ?? '').includes('Icon--battery'))).toEqual([]);
  });

  it('shows the engine digits and the name, and no pill on the review page (DEC-22, DEC-46)', () => {
    const tree = draw(at(0));
    expect(words(byClass(tree, 'Timer__digits'))).toEqual(['90:00']);
    expect(words(byClass(tree, 'ExamFrame__name'))).toEqual(['Robin']);
    expect(buttons(draw(at('review'))).map(label)).toEqual([text.directions, text.hideTimer, text.annotate, text.more, text.back, text.next]);
    expect(buttons(draw({ ...at('review'), next: false })).map(label)).toEqual([text.directions, text.hideTimer, text.annotate, text.more, text.back]);
  });

  it('opens the early-end confirmation from review Next and sends no command for it; Back goes to the last question (DEC-25, DEC-46)', () => {
    const sent: Command[] = [];
    let opened = 0;
    const tree = draw(at('review'), { onCommand: command => { sent.push(command); }, controls: { onEndSection: () => { opened += 1; } } });
    const next = buttons(tree).find(button => label(button) === text.next)!;
    expect(next.props['aria-haspopup']).toBe('dialog');
    for (const button of buttons(tree)) if ([text.back, text.next].includes(label(button) as never)) button.props.onClick(new Event('click'));
    expect(sent).toEqual([{ type: 'back' }]);
    expect(opened).toBe(1);
    // Without a handler review Next is drawn but inert: it never ends the section on its own.
    const inert = draw(at('review'), { onCommand: command => { sent.push(command); } });
    buttons(inert).find(button => label(button) === text.next)!.props.onClick(new Event('click'));
    expect(sent).toEqual([{ type: 'back' }]);
    // On a question Next is an ordinary move and opens nothing.
    expect(buttons(draw(at(1))).find(button => label(button) === text.next)!.props['aria-haspopup']).toBeUndefined();
  });

  it('sends Section II Next as an ordinary move even without a centre pill (#91)', () => {
    const session = harness();
    session.start('II');
    const sent: Command[] = [];
    let opened = 0;
    const tree = draw(frameModel(session.engine.getState(), full.pack)!, { onCommand: command => { sent.push(command); }, controls: { onEndSection: () => { opened += 1; } } });
    const next = buttons(tree).find(button => label(button) === text.next)!;
    expect(next.props['aria-haspopup']).toBeUndefined();
    next.props.onClick(new Event('click'));
    expect([sent, opened]).toEqual([[{ type: 'next' }], 0]);
  });

  it('flips the chevrons and the open states the controls report', () => {
    const closed = nodes(draw(at(0))).filter(node => node.type === 'svg').map(node => node.props.class);
    expect(closed.filter(name => /chevron/.test(name))).toEqual(['Icon Icon--chevron-down TextButton__icon TextButton__icon--after', 'Icon Icon--chevron-up']);
    const tree = draw(at(0), { controls: { directionsOpen: true, navigatorOpen: true, moreOpen: true } });
    const open = nodes(tree).filter(node => node.type === 'svg').map(node => node.props.class).filter(name => /chevron/.test(name));
    expect(open).toEqual(['Icon Icon--chevron-up TextButton__icon TextButton__icon--after', 'Icon Icon--chevron-down']);
    expect(buttons(tree).filter(button => button.props['aria-expanded'] === true).map(label)).toEqual([text.directions, text.more, 'Question 1 of 60']);
  });

  it('places the slots: content in the band, panels by their openers, overlays over the frame', () => {
    const tree = draw(at(0), {
      children: h('p', { id: 'content' }), directionsPanel: h('div', { id: 'directions' }),
      navigatorPopover: h('div', { id: 'navigator' }), moreMenu: h('div', { id: 'more' }), overlay: h('div', { id: 'overlay' }),
    });
    const inside = (container: VNode<Json>, id: string) => nodes(container.props.children).some(node => node.props?.id === id);
    expect(inside(byClass(tree, 'ExamFrame__content')[0], 'content')).toBe(true);
    expect(inside(byClass(tree, 'ExamFrame__header')[0], 'directions')).toBe(true);
    expect(inside(byClass(tree, 'ExamFrame__header')[0], 'more')).toBe(true);
    expect(inside(byClass(tree, 'ExamFrame__footer')[0], 'navigator')).toBe(true);
    expect(inside(byClass(tree, 'ExamFrame__body')[0], 'overlay')).toBe(true);
  });

  it('lays the content overlay beside the band, outside the header and footer, only when given (#88, DEC-53)', () => {
    expect(byClass(draw(at(0)), 'ExamFrame__contentOverlay')).toEqual([]);
    const tree = draw(at(0), { contentOverlay: h('div', { id: 'mask' }) });
    const body = byClass(tree, 'ExamFrame__body')[0];
    const bands = (body.props.children as VNode<Json>[]).filter(Boolean).map(child => child.props.class);
    expect(bands).toEqual(['ExamFrame__header', 'ExamFrame__content', 'ExamFrame__contentOverlay', 'ExamFrame__footer']);
    const overlay = byClass(tree, 'ExamFrame__contentOverlay')[0];
    expect(nodes(overlay.props.children).map(node => node.props?.id)).toEqual(['mask']);
  });

  it('draws the Calculator from the part\'s tools, left of Annotate, and its panel as a focus region, only when given (#347, #350)', () => {
    expect(buttons(draw(at(0))).map(label)).not.toContain(calculatorText.calculator);
    expect(byClass(draw(at(0)), 'ExamFrame__toolLayer')).toEqual([]);
    const part: FrameModel = { ...at(1), tools: [{ id: 'calculator', mode: 'graphing' }] };
    const asked: string[] = [];
    const controls = { onTool: (id: string) => { asked.push(id); }, calculatorOpen: true, calculatorRef: () => {} };
    const tree = draw(part, { controls, calculatorPanel: h('div', { id: 'calc' }), calculatorDocked: true });
    expect(buttons(tree).map(label).slice(0, 5)).toEqual([text.directions, text.hideTimer, calculatorText.calculator, text.annotate, text.more]);
    const button = buttons(tree).find(node => label(node) === calculatorText.calculator)!;
    expect(button.props['aria-haspopup']).toBe('dialog');
    expect(byClass(tree, 'ExamFrame__tool--calculator')).toHaveLength(1);
    button.props.onClick(new Event('click'));
    expect(asked).toEqual(['calculator']);
    const body = byClass(tree, 'ExamFrame__body')[0];
    expect(String(body.props.class).split(' ')).toContain('ExamFrame__body--tool');
    const bands = (body.props.children as VNode<Json>[]).filter(Boolean).map(child => child.props.class);
    expect(bands).toEqual(['ExamFrame__header', 'ExamFrame__content', 'ExamFrame__toolLayer', 'ExamFrame__footer']);
    const layer = byClass(tree, 'ExamFrame__toolLayer')[0];
    expect(layer.props['data-region']).toBe('calculator');
    expect(nodes(layer.props.children).map(node => node.props?.id)).toEqual(['calc']);
    // A floating panel lies over the band, which keeps its full width.
    const floating = byClass(draw(part, { controls, calculatorPanel: h('div', { id: 'calc' }) }), 'ExamFrame__body')[0];
    expect(String(floating.props.class).split(' ')).not.toContain('ExamFrame__body--tool');
  });

  it('draws one Calculator, by one rule, whatever panel a host passes (#350, R16)', () => {
    const calculators = (tree: unknown) => buttons(tree).filter(node => label(node) === text.toolCalculator);
    const part: FrameModel = { ...at(1), tools: [{ id: 'calculator', mode: 'graphing' }, { id: 'reference' }] };
    const panel = { calculatorPanel: h('div', { id: 'calc' }), calculatorDocked: true };
    // The policy allows one: one button, closed or open, and the panel only while one is given.
    for (const props of [{}, panel]) {
      const tree = draw(part, props);
      expect(calculators(tree)).toHaveLength(1);
      expect(byClass(tree, 'ExamFrame__tool--calculator')).toHaveLength(1);
      expect(byClass(tree, 'ExamFrame__tool--reference')).toHaveLength(1);
    }
    // R16: a panel given where the policy allows none draws neither a button nor the panel, nor narrows the band.
    const off: FrameModel = { ...at(1), tools: [] };
    const tree = draw(off, panel);
    expect(calculators(tree)).toEqual([]);
    expect(byClass(tree, 'ExamFrame__toolLayer')).toEqual([]);
    expect(String(byClass(tree, 'ExamFrame__body')[0].props.class).split(' ')).not.toContain('ExamFrame__body--tool');
    // A panel given with only a reference sheet allowed leaves the reference alone.
    const reference = draw({ ...at(1), tools: [{ id: 'reference' }] }, panel);
    expect(calculators(reference)).toEqual([]);
    expect(buttons(reference).map(label)).toContain(text.toolReference);
  });

  it('draws the Reference from the part\'s tools and its sheet at the band\'s left as a focus region, only where allowed (#377, R16)', () => {
    const part: FrameModel = { ...at(1), tools: [{ id: 'calculator', mode: 'switchable' }, { id: 'reference' }] };
    const asked: string[] = [];
    const controls = { onTool: (id: string) => { asked.push(id); }, referenceOpen: true, referenceRef: () => {} };
    const tree = draw(part, { controls, referencePanel: h('div', { id: 'sheet' }), calculatorPanel: h('div', { id: 'calc' }), calculatorDocked: true });
    expect(buttons(tree).map(label).slice(0, 6)).toEqual([text.directions, text.hideTimer, text.toolCalculator, text.toolReference, text.annotate, text.more]);
    const button = buttons(tree).find(node => label(node) === text.toolReference)!;
    expect(button.props['aria-haspopup']).toBe('dialog');
    button.props.onClick(new Event('click'));
    expect(asked).toEqual(['reference']);
    // Both panels open: the band narrows from each side, and each panel is its own F6 stop, the sheet first.
    const body = byClass(tree, 'ExamFrame__body')[0];
    expect(String(body.props.class).split(' ')).toEqual(['ExamFrame__body', 'ExamFrame__body--tool', 'ExamFrame__body--reference']);
    const bands = (body.props.children as VNode<Json>[]).filter(Boolean).map(child => child.props.class);
    expect(bands).toEqual(['ExamFrame__header', 'ExamFrame__content', 'ExamFrame__referenceLayer', 'ExamFrame__toolLayer', 'ExamFrame__footer']);
    const layer = byClass(tree, 'ExamFrame__referenceLayer')[0];
    expect(layer.props['data-region']).toBe('reference');
    expect(nodes(layer.props.children).map(node => node.props?.id)).toEqual(['sheet']);
    // The Directions panel and a modal take the sheet out of reach, as they do the calculator.
    for (const props of [{ controls: { ...controls, directionsOpen: true } }, { modalOpen: true }]) {
      const covered = byClass(draw(part, { referencePanel: h('div', { id: 'sheet' }), ...props }), 'ExamFrame__referenceLayer')[0];
      expect(covered.props['aria-hidden']).toBe(true);
      expect(typeof covered.props.onClickCapture).toBe('function');
    }
    // R16: where the part allows no sheet (Reading and Writing, a break's frame, every legacy section) a panel a host
    // passes draws neither a button, nor the layer, nor a narrower band.
    for (const tools of [[], [{ id: 'calculator', mode: 'graphing' }]] as FrameModel['tools'][]) {
      const off = draw({ ...at(1), tools }, { controls, referencePanel: h('div', { id: 'sheet' }) });
      expect(buttons(off).map(label)).not.toContain(text.toolReference);
      expect(byClass(off, 'ExamFrame__referenceLayer')).toEqual([]);
      expect(nodes(off).some(node => node.props?.['data-region'] === 'reference')).toBe(false);
      expect(String(byClass(off, 'ExamFrame__body')[0].props.class)).toBe('ExamFrame__body');
    }
  });

  it('draws a hostile name as text, never as markup', () => {
    const hostile = '<img src=x onerror=alert(1)>';
    const tree = draw({ ...at(0), studentName: hostile });
    expect(words(byClass(tree, 'ExamFrame__name'))).toEqual([hostile]);
    expect(nodes(tree).some(node => Object.keys(node.props ?? {}).some(prop => /^(dangerouslySetInnerHTML|innerHTML)$/.test(prop)))).toBe(false);
  });
});
