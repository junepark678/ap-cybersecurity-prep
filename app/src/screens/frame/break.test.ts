import type { VNode } from 'preact';
import { describe, expect, it } from 'vitest';
import type { PracticeOptions } from '../../engine';
import { practice } from '../../testing/session-fixtures';
import { full, harness } from '../../testing/session-support';
import { t, text } from '../../text/catalogue';
import { breakCommand, breakModel, earlyEndModel, type BreakModel } from './break-model';
import { BreakView } from './BreakScreen';
import { frameModel } from './model';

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
const buttons = (tree: unknown) => nodes(tree).filter(node => node.type === 'button');

const MINUTE = 60_000;
const BREAK = practice.breakMinutes * MINUTE;
const II_SECONDS = full.pack.section2.minutes * 60;
const strict: PracticeOptions = { ...practice, allowEarlyEnd: false };
const untimed: PracticeOptions = { ...practice, timing: 'untimed' };

/** A sitting whose Section I has just reached 0:00 by its clock: the break starts at that deadline. */
function onBreak(options: PracticeOptions = practice) {
  const h = harness();
  h.start('I', options);
  h.advance(h.attempt().sections.I.remainingSeconds! * 1000);
  return h;
}
const view = (h: ReturnType<typeof harness>) => breakModel(h.engine.getState())!;
const draw = (model: BreakModel, onContinue = () => {}) => BreakView({ model, onContinue });
/** The rendered break control's own click handler, exactly as a press would run it. */
const press = (h: ReturnType<typeof harness>, model = view(h)) => {
  const control = buttons(draw(model, () => { h.engine.dispatch(breakCommand(model)); }));
  expect(control).toHaveLength(1);
  control[0].props.onClick(new Event('click'));
};
/** Section II has begun once, with its full allowance counted from `start`. */
function expectSectionIIFrom(h: ReturnType<typeof harness>, start: number) {
  expect(h.phase()).toEqual({ kind: 'question', section: 'II', index: 0 });
  const two = h.attempt().sections.II;
  expect(two.status).toBe('running');
  expect(two.timer).toEqual({ mode: 'deadline', deadline: start + II_SECONDS * 1000 });
  expect(two.remainingSeconds).toBe(II_SECONDS);
}

describe('the break model (#91, S6)', () => {
  it('starts at the full break when Section I reaches 0:00, with the name, and has no frame (UI-FLOW-05, UI-BRK-01)', () => {
    const h = onBreak();
    expect(h.phase()).toEqual({ kind: 'break', ended: false });
    expect(view(h)).toEqual({ remainingSeconds: 600, clock: '10:00', ended: false, studentName: 'Robin' });
    expect(frameModel(h.engine.getState(), full.pack)).toBeNull();
  });

  it('counts down from the deadline, then holds 0:00 at zero and after it (DEC-26, UI-BRK-09, DEC-29)', () => {
    const h = onBreak();
    h.advance(4 * MINUTE);
    expect(view(h).clock).toBe('6:00');
    h.advance(6 * MINUTE - 1);
    expect(view(h)).toMatchObject({ clock: '0:01', ended: false });
    h.advance(1);
    expect(view(h)).toMatchObject({ remainingSeconds: 0, clock: '0:00', ended: true });
    h.advance(2 * MINUTE);
    expect(view(h)).toMatchObject({ clock: '0:00', ended: true });
    expect(h.attempt().sections.II.status).toBe('notStarted');
  });

  it('starts the break at the instant of a confirmed early end (DEC-25, DEC-26)', () => {
    const h = harness();
    h.start('I');
    h.advance(7 * MINUTE);
    h.end();
    expect(h.attempt().break.deadline).toBe(h.clock.now() + BREAK);
    expect(view(h).clock).toBe('10:00');
    expect(h.attempt().sections.I.endedBy).toBe('student');
  });

  it('is null outside the break', () => {
    const h = harness();
    h.start('I');
    expect(breakModel(h.engine.getState())).toBeNull();
    h.end();
    h.send({ type: 'skipBreak' });
    expect(breakModel(h.engine.getState())).toBeNull();
  });
});

describe('the break screen (#91, S6)', () => {
  it('draws the box, the two-line heading, the note, the lead-in, five lines of guidance and the name (UI-BRK-03, UI-BRK-04)', () => {
    const tree = draw(view(onBreak()));
    expect(words(byClass(tree, 'BreakScreen__box'))).toEqual([text.breakCaption, '10:00']);
    expect(byClass(tree, 'BreakScreen__box')[0].props.role).toBe('timer');
    expect(words(byClass(tree, 'BreakScreen__heading'))).toEqual([text.breakHeadingFirst, text.breakHeadingSecond]);
    expect(words(byClass(tree, 'BreakScreen__note'))).toEqual([text.breakResumeNote]);
    expect(words(byClass(tree, 'BreakScreen__lead'))).toEqual([text.breakLeadIn]);
    expect(nodes(byClass(tree, 'BreakScreen__tips')).filter(node => node.type === 'li')).toHaveLength(5);
    expect(words(byClass(tree, 'BreakScreen__name'))).toEqual(['Robin']);
    // No exam frame: no header, footer, timer or question controls.
    for (const name of ['ExamFrame', 'Timer', 'ExamFrame__footer']) expect(byClass(tree, name)).toEqual([]);
  });

  it('offers only Skip Break, a white-outlined pill, from the first instant (R17, UI-BRK-07, DEC-26)', () => {
    const control = buttons(draw(view(onBreak())));
    expect(control.map(button => words(button).join(''))).toEqual([text.skipBreak]);
    expect(control[0].props.class).toContain('Pill--on-dark');
    expect(control[0].props.class).toContain('Pill--break');
  });

  it('replaces it in place with Resume Testing Now, a yellow pill, at 0:00 and announces it (UI-BRK-05, DEC-26)', () => {
    const h = onBreak();
    h.advance(BREAK);
    const tree = draw(view(h));
    const control = buttons(tree);
    expect(control.map(button => words(button).join(''))).toEqual([text.resumeTestingNow]);
    expect(control[0].props.class).toContain('Pill--attention');
    expect(control[0].props.class).toContain('Pill--resume');
    expect(words(byClass(tree, 'BreakScreen__digits'))).toEqual(['0:00']);
    expect(words(byClass(tree, 'BreakScreen__status'))).toEqual([text.breakEnded]);
    expect(words(byClass(draw(view(onBreak())), 'BreakScreen__status'))).toEqual([]);
  });

  it('sends skipBreak while the countdown runs and resumeAfterBreak at zero', () => {
    expect(breakCommand({ ended: false })).toEqual({ type: 'skipBreak' });
    expect(breakCommand({ ended: true })).toEqual({ type: 'resumeAfterBreak' });
  });
});

describe('leaving the break (#91; R17, UI-BRK-08, UI-FLOW-17)', () => {
  it('Skip Break at the first instant opens part A at once with the full Section II time', () => {
    const h = onBreak();
    press(h);
    expectSectionIIFrom(h, h.clock.now());
    expect(h.attempt().break.skipped).toBe(true);
  });

  it('waiting at zero never starts Section II; Resume Testing Now does, with the full time', () => {
    const h = onBreak();
    h.advance(BREAK + 5 * MINUTE);
    expect(h.phase()).toEqual({ kind: 'break', ended: true });
    press(h);
    expectSectionIIFrom(h, h.clock.now());
    expect(h.attempt().break.skipped).toBe(false);
  });

  it('a skip pressed as the countdown crosses zero still starts Section II, once', () => {
    const h = onBreak();
    h.advance(BREAK - 1);
    const shown = view(h);
    expect(shown.ended).toBe(false);
    h.clock.advance(1);
    press(h, shown);
    expectSectionIIFrom(h, h.clock.now());
  });

  it('pressing Skip twice starts Section II once and keeps its full time', () => {
    const h = onBreak();
    h.advance(MINUTE);
    const shown = view(h);
    const start = h.clock.now();
    press(h, shown);
    h.clock.advance(400);
    press(h, shown);
    expectSectionIIFrom(h, start);
  });

  it('Skip and Resume pressed together at zero start Section II once with the full time', () => {
    const h = onBreak();
    h.advance(BREAK - 1);
    const skip = view(h);
    h.advance(1);
    const resume = view(h);
    expect([skip.ended, resume.ended]).toEqual([false, true]);
    const start = h.clock.now();
    press(h, resume);
    press(h, skip);
    press(h, resume);
    expectSectionIIFrom(h, start);
    h.advance(3 * MINUTE);
    press(h, resume);
    expect(h.attempt().sections.II.timer).toEqual({ mode: 'deadline', deadline: start + II_SECONDS * 1000 });
  });

  it('is one way: nothing reopens Section I or the break once Section II has begun (UI-FLOW-17)', () => {
    const h = onBreak();
    press(h);
    for (const command of [{ type: 'back' }, { type: 'skipBreak' }, { type: 'resumeAfterBreak' }, { type: 'openReview' }, { type: 'back' }] as const)
      h.engine.dispatch(command);
    expect(h.phase()).toMatchObject({ section: 'II' });
    expect(h.engine.dispatch({ type: 'goToQuestion', index: 59 })).toEqual({ ok: false, reason: 'outOfRange' });
    expect(h.attempt().sections.I.status).toBe('ended');
    expect(frameModel(h.engine.getState(), full.pack)?.section).toBe('II');
    expect(earlyEndModel(h.engine.getState())).toBeNull();
  });
});

describe('the early-end confirmation model (#91, S5)', () => {
  const review = (options: PracticeOptions) => { const h = harness(); h.start('I', options); h.send({ type: 'openReview' }); return h; };

  it('is offered on the Section I review page in Practice mode, with the time warning (DEC-25, UI-DLG-09)', () => {
    expect(earlyEndModel(review(practice).engine.getState())).toEqual({
      title: t('earlyEndTitle', { section: text.sectionI }),
      body: t('earlyEndBodyTimed', { section: text.sectionI }),
      lock: text.earlyEndLock,
      acknowledgment: t('earlyEndCheckbox', { section: text.sectionI }),
    });
  });

  it('is offered on the Section II review page (S9) and ends the exam (#92, DEC-25, DEC-60)', () => {
    const two = (options: PracticeOptions) => { const h = harness(); h.start('II', options); h.send({ type: 'openReview' }); return h; };
    const h = two(practice);
    expect(earlyEndModel(h.engine.getState())).toEqual({
      title: t('earlyEndTitle', { section: text.sectionII }),
      body: t('earlyEndBodyTimedII', { section: text.sectionII }),
      lock: text.earlyEndLockII,
      acknowledgment: t('earlyEndCheckbox', { section: text.sectionII }),
    });
    expect(earlyEndModel(two(untimed).engine.getState())?.body).toBe(t('earlyEndBodyUntimedII', { section: text.sectionII }));
    expect(earlyEndModel(two(strict).engine.getState())).toBeNull();
    // Not on S8: with S9 present, early end is only on review (DEC-59, UI-DEV-02).
    const working = harness();
    working.start('II', practice);
    expect(earlyEndModel(working.engine.getState())).toBeNull();
    expect(h.engine.dispatch({ type: 'endSection', confirmed: true })).toEqual({ ok: true });
    expect(h.phase()).toEqual({ kind: 'finished' });
    expect(earlyEndModel(h.engine.getState())).toBeNull();
  });

  it('leaves out the warning about lost time when untimed', () => {
    expect(earlyEndModel(review(untimed).engine.getState())?.body).toBe(t('earlyEndBodyUntimed', { section: text.sectionI }));
  });

  it('is not offered on a strict timed sitting, nor away from the review page (DEC-19, DEC-25, UI-DEV-02)', () => {
    const h = review(strict);
    expect(earlyEndModel(h.engine.getState())).toBeNull();
    expect(frameModel(h.engine.getState(), full.pack)?.next).toBe(false);
    expect(h.engine.dispatch({ type: 'endSection', confirmed: true })).toEqual({ ok: false, reason: 'notAllowedByOptions' });
    const open = harness();
    open.start('I');
    expect(earlyEndModel(open.engine.getState())).toBeNull();
  });

  it('closes when the clock ends the section while it is open (UI-FLOW-05)', () => {
    const h = review(practice);
    expect(earlyEndModel(h.engine.getState())).not.toBeNull();
    h.advance(h.attempt().sections.I.remainingSeconds! * 1000);
    expect(earlyEndModel(h.engine.getState())).toBeNull();
    expect(view(h).clock).toBe('10:00');
    // A confirmation that reaches the engine at expiry is refused; the break is already running.
    expect(h.engine.dispatch({ type: 'endSection', confirmed: true }).ok).toBe(false);
    expect(h.phase()).toEqual({ kind: 'break', ended: false });
  });
});
