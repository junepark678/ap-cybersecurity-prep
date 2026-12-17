import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import type { QuestionPackage } from '../../engine';
import { planBlocks, planText as joinText } from '../../render';
import type { ContentBlock } from '../../content/types';
const planText = (blocks: readonly ContentBlock[]) => joinText(planBlocks(blocks));
import { full, harness, mini } from '../../testing/session-support';
import { FakeClock, practice } from '../../testing/session-fixtures';
import { text } from '../../text/catalogue';
import { defaultDirections, directionsScope, introModel, isDirectionsChord, sectionDirections, shortcutPlatform } from './directions';
import { DirectionsLead, SectionIntro } from './SectionIntro';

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
const words = (tree: unknown) => { const out: string[] = []; walk(tree, node => { if (typeof node === 'string') out.push(node); }); return out; };
const buttons = (tree: unknown) => { const out: VNode<Json>[] = []; walk(tree, node => { if (typeof node !== 'string' && node.type === 'button') out.push(node); }); return out; };
const without = (pack: QuestionPackage): QuestionPackage => ({
  ...pack, section1: { ...pack.section1, directions: [] as never }, section2: { ...pack.section2, directions: [] as never },
});

describe('directions come from the package (#81)', () => {
  it.each([['fx-full', full.pack], ['fx-mini', mini.pack]])('%s: both sections draw the package blocks verbatim', (_, pack) => {
    expect(sectionDirections(pack, 'I')).toBe(pack.section1.directions);
    expect(sectionDirections(pack, 'II')).toBe(pack.section2.directions);
    // The fixture's own words, exactly as the fixture spells them.
    expect(planText(sectionDirections(pack, 'I'))).toContain('Placeholder directions for Section I.');
    expect(planText(sectionDirections(pack, 'II'))).toContain('Placeholder directions for Section II. Read each source before you respond.');
  });

  it('falls back to our own default when a package carries none, a lead and five blocks per section (UI-DIR-03)', () => {
    const pack = without(full.pack);
    const one = sectionDirections(pack, 'I');
    const two = sectionDirections(pack, 'II');
    expect(one).toEqual(defaultDirections('I', pack));
    expect(two).toEqual(defaultDirections('II', pack));
    expect(one).toHaveLength(6);
    expect(two).toHaveLength(6);
    const first = planText(one);
    // The number of questions and the time, how answers are recorded, free movement, the five-minute change.
    expect(first).toContain(`${pack.section1.questions.length} multiple-choice questions and ${pack.section1.minutes} minutes`);
    for (const line of [text.defaultAnswerI, text.defaultMoveI, text.defaultTimer]) expect(first).toContain(line);
    const second = planText(two);
    expect(second).toContain(`${pack.section2.parts.length} parts and ${pack.section2.minutes} minutes`);
    for (const line of [text.defaultAnswerII, text.defaultMoveII, text.defaultTimer]) expect(second).toContain(line);
  });

  it('keeps the default wording in the text catalogue only', () => {
    const keys = Object.keys(text).filter(key => key.startsWith('default'));
    expect(keys.length).toBeGreaterThanOrEqual(10);
    const strings = defaultDirections('I', full.pack).concat(defaultDirections('II', full.pack)).map(block => (block as { text: string }).text);
    for (const value of strings) expect(keys.some(key => value === text[key as keyof typeof text] || value.startsWith(text[key as keyof typeof text].split('{')[0]))).toBe(true);
  });
});

describe('the Section I intro (S2, DEC-20)', () => {
  it('appears after Begin with the full time and the package directions, and nowhere else', () => {
    const h = harness();
    expect(introModel(h.engine.getState(), full.pack)).toBeNull();
    h.setup();
    expect(introModel(h.engine.getState(), full.pack)).toEqual({
      section: 'I', title: text.sectionI, exam: full.pack.exam, directions: full.pack.section1.directions,
      timed: true, time: `Time for this section: ${full.pack.section1.minutes}:00`,
    });
    h.send({ type: 'beginSection' });
    expect(introModel(h.engine.getState(), full.pack)).toBeNull();
  });

  it('reads untimed and extended allowances from the engine', () => {
    const untimed = harness();
    untimed.setup({ ...practice, timing: 'untimed' });
    const model = introModel(untimed.engine.getState(), full.pack)!;
    expect(model.time).toBe(text.introUntimed);
    expect(words(SectionIntro({ model, onStart: () => {} }))).not.toContain(text.introClockNote);
    const extended = harness();
    extended.setup({ ...practice, timing: 'extended', extendedMinutes: { I: 135, II: 90 } });
    expect(introModel(extended.engine.getState(), full.pack)!.time).toBe('Time for this section: 135:00');
  });

  it('does not run the section clock while the intro shows; Start starts it with the full allowance (fake clock)', () => {
    const clock = new FakeClock();
    const h = harness(full.pack, clock);
    h.setup();
    const full60 = full.pack.section1.minutes * 60;
    for (let step = 0; step < 30; step += 1) h.advance(60_000);
    const section = h.attempt().sections.I;
    expect(h.phase()).toEqual({ kind: 'sectionIntro', section: 'I' });
    expect(section.status).toBe('notStarted');
    expect(section.timer).toEqual({ mode: 'frozen', remainingMs: full60 * 1000 });
    expect(section.remainingSeconds).toBe(full60);

    const sent: string[] = [];
    const tree = SectionIntro({ model: introModel(h.engine.getState(), full.pack)!, onStart: () => { sent.push('start'); h.send({ type: 'beginSection' }); } });
    const start = buttons(tree).filter(button => words(button.props.children).join('') === text.introStart);
    expect(start).toHaveLength(1);
    start[0].props.onClick(new Event('click'));
    expect(sent).toEqual(['start']);
    expect(h.phase()).toEqual({ kind: 'question', section: 'I', index: 0 });
    expect(h.attempt().sections.I.timer).toEqual({ mode: 'deadline', deadline: clock.now() + full60 * 1000 });
    expect(h.attempt().sections.I.remainingSeconds).toBe(full60);
    h.advance(1_000);
    expect(h.attempt().sections.I.remainingSeconds).toBe(full60 - 1);
  });

  it('draws the title, the time, the fixture directions verbatim and one Start control', () => {
    const h = harness(mini.pack);
    h.setup();
    const shown = words(SectionIntro({ model: introModel(h.engine.getState(), mini.pack)!, onStart: () => {} }));
    expect(shown).toContain(text.sectionI);
    expect(shown).toContain(`Time for this section: ${mini.pack.section1.minutes}:00`);
    for (const piece of ['Placeholder directions for Section I.', 'Choose the single best answer.', 'Use the sources shown with a question.']) expect(shown).toContain(piece);
    expect(shown).toContain(text.introClockNote);
  });
});

describe('Section II has no intro (R17, DEC-20, DEC-26)', () => {
  it.each(['skipBreak', 'resumeAfterBreak'] as const)('%s opens part A directly with the full clock, and the lead shows its directions', (command) => {
    const clock = new FakeClock();
    const h = harness(full.pack, clock);
    h.setup();
    h.send({ type: 'beginSection' });
    h.end();
    if (command === 'resumeAfterBreak') h.advance(10 * 60_000);
    h.send({ type: command });
    expect(h.phase()).toEqual({ kind: 'question', section: 'II', index: 0 });
    expect(introModel(h.engine.getState(), full.pack)).toBeNull();
    expect(h.attempt().sections.II.timer).toEqual({ mode: 'deadline', deadline: clock.now() + full.pack.section2.minutes * 60_000 });
    const lead = words(DirectionsLead({ exam: full.pack.exam, blocks: sectionDirections(full.pack, 'II') }));
    expect(lead).toContain('Placeholder directions for Section II. Read each source before you respond.');
    expect(lead).toContain(text.leadHint);
  });
});

describe('the directions chord (UI-KEY-04, UI-HEAD-04)', () => {
  const key = (init: Partial<KeyboardEvent> & { altGraph?: boolean }) => ({
    code: 'KeyD', ctrlKey: false, altKey: false, shiftKey: false, metaKey: false, isComposing: false,
    getModifierState: (name: string) => name === 'AltGraph' && Boolean(init.altGraph), ...init,
  });
  it('is Ctrl+Alt+Shift+D on Windows and Linux and Cmd+Ctrl+Shift+D on macOS, with exact modifiers', () => {
    expect(shortcutPlatform('Win32')).toBe('other');
    expect(shortcutPlatform('Linux x86_64')).toBe('other');
    expect(shortcutPlatform('MacIntel')).toBe('mac');
    expect(isDirectionsChord(key({ ctrlKey: true, altKey: true, shiftKey: true }), 'other')).toBe(true);
    expect(isDirectionsChord(key({ ctrlKey: true, metaKey: true, shiftKey: true }), 'mac')).toBe(true);
    expect(isDirectionsChord(key({ ctrlKey: true, altKey: true, shiftKey: true }), 'mac')).toBe(false);
    expect(isDirectionsChord(key({ ctrlKey: true, altKey: true }), 'other')).toBe(false);
    expect(isDirectionsChord(key({ ctrlKey: true, altKey: true, shiftKey: true, metaKey: true }), 'other')).toBe(false);
    expect(isDirectionsChord(key({ code: 'KeyF', ctrlKey: true, altKey: true, shiftKey: true }), 'other')).toBe(false);
    expect(isDirectionsChord(key({ ctrlKey: true, altKey: true, shiftKey: true, isComposing: true }), 'other')).toBe(false);
    expect(isDirectionsChord(key({ ctrlKey: true, altKey: true, shiftKey: true, altGraph: true }), 'other')).toBe(false);
  });
});

describe('block scopes', () => {
  it('are distinct for each place directions are drawn', () => {
    const ids = (['panel', 'intro', 'lead'] as const).flatMap(place => (['I', 'II'] as const).map(section => directionsScope(place, section)));
    expect(new Set(ids).size).toBe(ids.length);
  });
});
