import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import type { Command } from '../../engine';
import { full, harness } from '../../testing/session-support';
import { t, text } from '../../text/catalogue';
import { frameModel } from './model';
import { Timer } from './Timer';
import { endedFrame, TimeUp, timeUpMessage } from './TimeUp';
import { isTimerShortcut, shortcutCommand, timerModel, toggleCommand, WARNING_SECONDS, type TimerModel } from './timer-model';

type Json = Record<string, any>;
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
const words = (tree: unknown) => { const out: string[] = []; walk(tree, node => { if (typeof node === 'string') out.push(node); }); return out; };
const byClass = (tree: unknown, name: string) => nodes(tree).filter(node => String(node.props?.class ?? '').split(' ').includes(name));

/** A Section I sitting with `left` whole seconds on its clock, ticked once at that instant. */
function at(left: number, section: 'I' | 'II' = 'I') {
  const h = harness();
  h.start(section);
  const s = h.attempt().sections[section];
  h.advance(s.remainingSeconds! * 1000 - left * 1000);
  return h;
}
const timerOf = (h: ReturnType<typeof harness>, section: 'I' | 'II' = 'I') => timerModel(h.attempt().sections[section])!;

describe('the timer model (#82)', () => {
  it('reads the engine section: visible, not warning, no notice at the start (DEC-23)', () => {
    expect(timerOf(at(90 * 60))).toEqual({ remainingSeconds: 5400, hidden: false, warning: false, noticeOpen: false });
  });

  it('changes state exactly at 5:00: 5:01 normal, 5:00 and 4:59 warning with the notice (UI-TIMER-04, DEC-24)', () => {
    const before = at(WARNING_SECONDS + 1);
    expect(timerOf(before)).toEqual({ remainingSeconds: 301, hidden: false, warning: false, noticeOpen: false });
    // One millisecond over 5:00 still reads 5:01 (ADR 0001 section 6 rounds up).
    before.advance(999);
    expect(timerOf(before)).toMatchObject({ remainingSeconds: 301, warning: false });
    before.advance(1);
    expect(timerOf(before)).toEqual({ remainingSeconds: 300, hidden: false, warning: true, noticeOpen: true });
    before.advance(1000);
    expect(timerOf(before)).toEqual({ remainingSeconds: 299, hidden: false, warning: true, noticeOpen: true });
  });

  it('forces a hidden timer visible at 5:00 and refuses to hide it again (DEC-24)', () => {
    const h = at(WARNING_SECONDS + 1);
    h.send({ type: 'setTimerHidden', hidden: true });
    expect(timerOf(h)).toMatchObject({ hidden: true, warning: false });
    h.advance(1000);
    expect(timerOf(h)).toMatchObject({ hidden: false, warning: true });
    expect(toggleCommand(timerOf(h))).toBeNull();
  });

  it('never changes the deadline by hiding or showing (UI-TIMER-08, UI-TIMER-13)', () => {
    const h = at(20 * 60);
    const deadline = () => (h.attempt().sections.I.timer as { deadline: number }).deadline;
    const first = deadline();
    h.send(toggleCommand(timerOf(h))!);
    h.advance(90_000);
    expect(timerOf(h)).toMatchObject({ hidden: true, remainingSeconds: 20 * 60 - 90 });
    h.send(toggleCommand(timerOf(h))!);
    expect(timerOf(h)).toMatchObject({ hidden: false, remainingSeconds: 20 * 60 - 90 });
    expect(deadline()).toBe(first);
  });

  it('the shortcut closes the notice first and then does nothing (UI-TIMER-22, UI-KEY-05)', () => {
    const h = at(WARNING_SECONDS);
    expect(shortcutCommand(timerOf(h))).toEqual({ type: 'dismissFiveMinuteNotice' });
    h.send(shortcutCommand(timerOf(h))!);
    expect(timerOf(h)).toMatchObject({ noticeOpen: false, warning: true, hidden: false });
    expect(shortcutCommand(timerOf(h))).toBeNull();
    const early = at(600);
    expect(shortcutCommand(timerOf(early))).toEqual({ type: 'setTimerHidden', hidden: true });
  });

  it('opens the notice once per section: Section II has its own (DEC-24)', () => {
    const h = at(WARNING_SECONDS, 'II');
    expect(timerOf(h, 'II')).toMatchObject({ warning: true, noticeOpen: true });
    expect(h.attempt().sections.I.fiveMinuteReached).toBe(false);
  });

  it('has no timer when the section is untimed', () => {
    const h = harness();
    h.start('I', { timing: 'untimed', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs' });
    expect(timerModel(h.attempt().sections.I)).toBeNull();
  });
});

describe('the timer shortcut (UI-HEAD-06, UI-KEY-05, DEC-64)', () => {
  const key = (init: Partial<KeyboardEvent> & { altGraph?: boolean }) => ({
    code: 'KeyT', key: 't', ctrlKey: false, altKey: false, shiftKey: false, metaKey: false, repeat: false, isComposing: false,
    getModifierState: (name: string) => name === 'AltGraph' && !!init.altGraph, ...init,
  });
  it.each([
    ['Ctrl+Alt+T', key({ ctrlKey: true, altKey: true }), true],
    ['Cmd+Opt+T', key({ metaKey: true, altKey: true }), true],
    ['Ctrl+Alt+T reported as AltGraph (Windows)', key({ ctrlKey: true, altKey: true, altGraph: true }), true],
    ['Ctrl+Alt+T on another layout, by physical key', key({ ctrlKey: true, altKey: true, key: 'и' }), true],
    ['AltGraph typing another character', key({ ctrlKey: true, altKey: true, altGraph: true, key: 'ŧ' }), false],
    ['Ctrl+T', key({ ctrlKey: true }), false],
    ['Alt+T', key({ altKey: true }), false],
    ['Ctrl+Alt+Shift+T', key({ ctrlKey: true, altKey: true, shiftKey: true }), false],
    ['Ctrl+Cmd+Alt+T', key({ ctrlKey: true, metaKey: true, altKey: true }), false],
    ['Ctrl+Alt+Y', key({ ctrlKey: true, altKey: true, code: 'KeyY', key: 'y' }), false],
    ['a held repeat', key({ ctrlKey: true, altKey: true, repeat: true }), false],
    ['composition', key({ ctrlKey: true, altKey: true, isComposing: true }), false],
  ])('%s → %s', (_, event, expected) => {
    expect(isTimerShortcut(event as unknown as KeyboardEvent)).toBe(expected);
  });
});

describe('the timer view (#82)', () => {
  const draw = (timer: TimerModel, sent: Command[] = []) => Timer({ timer, onCommand: command => { sent.push(command); } });
  const pill = (tree: unknown) => byClass(tree, 'Pill')[0];
  const base: TimerModel = { remainingSeconds: 1234, hidden: false, warning: false, noticeOpen: false };

  it('shows DEC-22 digits over an enabled Hide pill, and an empty live region', () => {
    const tree = draw(base);
    expect(words(byClass(tree, 'Timer__digits'))).toEqual(['20:34']);
    expect(words(pill(tree))).toEqual([text.hideTimer]);
    expect(pill(tree).props['aria-disabled']).toBeUndefined();
    const live = byClass(tree, 'Timer__live')[0];
    expect(live.props.role).toBe('status');
    expect(words(live)).toEqual([]);
    expect(byClass(tree, 'Timer')[0].props.class).toBe('Timer Timer--normal');
  });

  it('replaces the digits with the named timer icon and reads Show while hidden (DEC-23, UI-TIMER-12)', () => {
    const sent: Command[] = [];
    const tree = draw({ ...base, hidden: true }, sent);
    expect(byClass(tree, 'Timer__digits')).toEqual([]);
    const icon = byClass(tree, 'Timer__hidden')[0];
    expect([icon.props.role, icon.props['aria-label']]).toEqual(['img', text.timerHidden]);
    expect(nodes(icon).some(node => String(node.props?.class).includes('Icon--clock'))).toBe(true);
    expect(words(pill(tree))).toEqual([text.showTimer]);
    pill(tree).props.onClick({ preventDefault() {} });
    expect(sent).toEqual([{ type: 'setTimerHidden', hidden: false }]);
  });

  it('draws the warning state: red class, Hide disabled in place, the notice in the live region (DEC-24)', () => {
    const sent: Command[] = [];
    const tree = draw({ remainingSeconds: 300, hidden: false, warning: true, noticeOpen: true }, sent);
    expect(byClass(tree, 'Timer')[0].props.class).toBe('Timer Timer--warning');
    expect(words(byClass(tree, 'Timer__digits'))).toEqual(['5:00']);
    expect(words(pill(tree))).toEqual([text.hideTimer]);
    expect(pill(tree).props['aria-disabled']).toBe('true');
    pill(tree).props.onClick({ preventDefault() {} });
    expect(sent).toEqual([]);
    const live = byClass(tree, 'Timer__live')[0];
    expect(words(live)).toEqual([text.fiveMinuteNotice]);
    const close = nodes(live).find(node => node.type === 'button')!;
    expect(close.props['aria-label']).toBe(text.close);
    close.props.onClick({ currentTarget: null, preventDefault() {} });
    expect(sent).toEqual([{ type: 'dismissFiveMinuteNotice' }]);
  });

  it('keeps the warning after the notice is dismissed', () => {
    const tree = draw({ remainingSeconds: 299, hidden: false, warning: true, noticeOpen: false });
    expect(words(byClass(tree, 'Timer__live')[0])).toEqual([]);
    expect(pill(tree).props['aria-disabled']).toBe('true');
  });
});

describe('the time-up hand-off (#82, UI-TIMER-20)', () => {
  it('holds the frame at red 0:00 with no notice, inert, under one message', () => {
    const h = at(10);
    const model = frameModel(h.engine.getState(), full.pack)!;
    expect(endedFrame(model).timer).toEqual({ remainingSeconds: 0, hidden: false, warning: true, noticeOpen: false });
    const tree = TimeUp({ model });
    expect(words(byClass(tree, 'Timer__digits'))).toEqual(['0:00']);
    expect(words(byClass(tree, 'TimeUp__card'))).toEqual([t('timeUp', { section: 'Section I' })]);
    expect(timeUpMessage(model)).toBe('Time is up. Section I has ended.');
    const frame = byClass(tree, 'TimeUp__frame')[0];
    const element = { attributes: new Map<string, string>(), setAttribute(name: string, value: string) { this.attributes.set(name, value); } };
    (frame.ref as unknown as (value: unknown) => void)(element);
    expect(element.attributes.get('inert')).toBe('');
  });

  it('the engine itself moves on at 0:00: Section I to the break, Section II to completion', () => {
    const one = at(1);
    one.advance(1000);
    expect(one.phase()).toEqual({ kind: 'break', ended: false });
    const two = at(1, 'II');
    two.advance(1000);
    expect(two.phase()).toEqual({ kind: 'finished' });
  });
});
