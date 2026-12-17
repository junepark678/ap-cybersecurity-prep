import { describe, expect, it } from 'vitest';
import { full, harness, mini } from '../testing/session-support';
import { practice, response } from '../testing/session-fixtures';
import { createEngine, type Command, type SectionId } from './index';

const sections: SectionId[] = ['I', 'II'];
const hide = { type: 'setTimerHidden', hidden: true } as const;
const dismiss = { type: 'dismissFiveMinuteNotice' } as const;
const leave = { type: 'exitToHome', confirmed: true } as const;
const pause = { type: 'startUnscheduledBreak', confirmed: true } as const;
const skip = { type: 'skipBreak' } as const;
const resume = { type: 'resumeAfterBreak' } as const;
const format = { ...full.pack, section1: { ...full.pack.section1, minutes: 80 }, section2: { ...full.pack.section2, minutes: 50 } };

describe.each(sections)('Section %s', id => {
  const duration = (id === 'I' ? 80 : 50) * 60;
  const destination = id === 'I' ? 'break' : 'finished';

  it('C01 C02 E07 E08 G11 observes 301, 300, 299, 1 and 0 exactly, with one warning', () => {
    const h = harness(format);
    h.start(id);
    const section = () => h.attempt().sections[id];
    expect(section().remainingSeconds).toBe(duration);
    const timer = section().timer;
    h.track('fiveMinuteReached', 'timeUp', 'timerChanged');
    h.advance((duration - 301) * 1000);
    expect(section().remainingSeconds).toBe(301);
    h.send(hide);
    h.send({ ...hide, hidden: false });
    h.send(hide);
    h.advance(999);
    expect(section()).toMatchObject({ timer, remainingSeconds: 301, timerHidden: true, fiveMinuteReached: false });
    expect(h.engine.dispatch(dismiss)).toEqual({ ok: false, reason: 'wrongPhase' });
    h.advance(1);
    expect(section()).toMatchObject({ timer, remainingSeconds: 300, timerHidden: false, fiveMinuteReached: true });
    expect(h.engine.dispatch(hide)).toEqual({ ok: false, reason: 'notAllowedByOptions' });
    h.send(dismiss);
    h.send(dismiss);
    h.advance(1000);
    expect(section()).toMatchObject({ remainingSeconds: 299, fiveMinuteNoticeDismissed: true });
    const other = createEngine(h.deps);
    const warnings: unknown[] = [];
    other.on('fiveMinuteReached', e => warnings.push(e));
    expect(other.restore(h.engine.snapshot())).toEqual({ ok: true });
    expect(other.getState().attempt!.sections[id]).toEqual(section());
    expect(warnings).toEqual([]);
    h.advance(298_999);
    expect(section()).toMatchObject({ timer, remainingSeconds: 1, status: 'running' });
    h.advance(1);
    h.advance(5);
    expect(section()).toMatchObject({ timer, remainingSeconds: 0, status: 'ended', endedBy: 'timeUp' });
    expect(h.phase().kind).toBe(destination);
    expect(h.events.filter(e => e.type !== 'timerChanged')).toEqual([
      { type: 'fiveMinuteReached', section: id }, { type: 'timeUp', section: id }
    ]);
    expect(h.events.some(e => e.type === 'timerChanged')).toBe(true);
  });

  it('C01 warns immediately for a package shorter than five minutes and on a jump below five', () => {
    const h = harness({ ...format, section1: { ...format.section1, minutes: 3 },
      section2: { ...format.section2, minutes: 2 } });
    h.start(id);
    expect(h.attempt().sections[id].fiveMinuteReached).toBe(true);
    const b = harness(format);
    b.start(id);
    b.send(hide); b.send(pause);
    b.advance((duration - 111) * 1000);
    b.send({ type: 'endUnscheduledBreak' });
    expect(b.attempt().sections[id]).toMatchObject({
      remainingSeconds: 111, fiveMinuteReached: true, fiveMinuteNoticeDismissed: false, timerHidden: false
    });
  });

  it.each(['question', 'review', 'unscheduledBreak'])('C02 expires from %s before handling late input', screen => {
    const h = harness(format);
    h.start(id);
    const edit: Command = id === 'I' ? { type: 'selectOption', question: 1, option: 'C' } :
      { type: 'setResponse', part: 'A', doc: response('on time') };
    h.send(edit);
    if (screen === 'review') h.send({ type: 'openReview' });
    if (screen === 'unscheduledBreak') h.send(pause);
    h.track('timeUp', 'fiveMinuteReached', 'phaseChanged', 'commandRejected');
    h.clock.advance(duration * 1000);
    const late: Command = screen === 'review' ? { type: 'endSection', confirmed: true } :
      screen === 'unscheduledBreak' ? { type: 'endUnscheduledBreak' } :
      id === 'I' ? { type: 'clearOption', question: 1 } : { type: 'setResponse', part: 'A', doc: response('late') };
    expect(h.engine.dispatch(late)).toEqual({ ok: false, reason: 'timeExpired' });
    expect(h.phase().kind).toBe(destination);
    expect(h.events.map(e => e.type)).toEqual(['timeUp', 'phaseChanged', 'commandRejected']);
    if (id === 'I') expect(h.attempt().questions[1].selected).toBe('C');
    else expect(h.attempt().responses.A).toEqual(response('on time'));
  });

  it('C03 never gains a second on clock rollback, including a restore', () => {
    const h = harness(format);
    h.start(id);
    h.advance(121_234);
    const before = h.attempt().sections[id];
    const high = h.clock.now();
    h.advance(-86_400_000);
    expect(h.attempt().lastObservedNow).toBe(high);
    expect(h.attempt().sections[id]).toEqual(before);
    const copy = createEngine(h.deps);
    expect(copy.restore(h.engine.snapshot())).toEqual({ ok: true });
    expect(copy.getState().attempt!.sections[id]).toEqual(before);
    h.advance(86_401_000);
    expect(h.attempt().sections[id].remainingSeconds).toBe(before.remainingSeconds! - 1);
  });

  it('C04 uses explicit extended durations and preserves exact milliseconds for the optional frozen exit', () => {
    const h = harness();
    h.start(id, { ...practice, timing: 'extended', extendedMinutes: { I: 120, II: 75 }, clockOnExit: 'freezes' });
    const total = (id === 'I' ? 120 : 75) * 60000;
    h.advance(12_345);
    h.send(leave);
    expect(h.attempt().sections[id].timer).toEqual({ mode: 'frozen', remainingMs: total - 12_345 });
    h.advance(24 * 3600_000);
    expect(h.engine.restore(h.engine.snapshot())).toEqual({ ok: true });
    expect(h.attempt().sections[id].timer).toEqual({ mode: 'deadline', deadline: h.clock.now() + total - 12_345 });
  });

  it('C05 applies timeout on resume from home with a running clock', () => {
    const h = harness(format);
    h.start(id);
    h.send(leave);
    h.clock.advance((duration + 240) * 1000);
    expect(h.engine.restore(h.engine.snapshot())).toEqual({ ok: true });
    expect(h.phase().kind).toBe(destination);
    if (id === 'I') expect(h.attempt().break.remainingSeconds).toBe(360);
  });
});

it('C06 anchors an early break to confirmation and never auto-starts II, even across reload', () => {
  const h = harness(mini.pack);
  h.start('I', { ...practice, breakMinutes: 3 });
  h.advance(120_123);
  h.end();
  const deadline = h.clock.now() + 180_000;
  expect(h.attempt().break).toMatchObject({ deadline, ended: false, remainingSeconds: 180 });
  h.advance(179_999);
  expect(h.attempt().break.remainingSeconds).toBe(1);
  h.advance(-6000);
  expect(h.attempt().break.remainingSeconds).toBe(1);
  const reloaded = createEngine(h.deps);
  h.clock.advance(6001);
  expect(reloaded.restore(h.engine.snapshot())).toEqual({ ok: true });
  expect(reloaded.getState().phase).toEqual({ kind: 'break', ended: true });
  h.track('breakEnded');
  h.advance(0);
  h.advance(12_000_000);
  expect(h.events).toEqual([{ type: 'breakEnded' }]);
  expect(h.attempt().sections.II.status).toBe('notStarted');
  h.send(resume);
  expect(h.attempt().sections.II.timer).toEqual({ mode: 'deadline', deadline: h.clock.now() + 600_000 });
});

it.each([240, 600, 720])('C06 anchors the break on sleep and restore %s seconds past expiry', late => {
  const h = harness(format);
  h.start();
  const before = h.engine.snapshot();
  const expected = h.clock.now() + 90 * 60000;
  h.advance(80 * 60000 + late * 1000);
  const reloaded = createEngine(h.deps);
  expect(reloaded.restore(before)).toEqual({ ok: true });
  expect(reloaded.getState()).toEqual(h.engine.getState());
  expect(h.phase()).toEqual({ kind: 'break', ended: late >= 600 });
  expect(h.attempt().break).toMatchObject({ deadline: expected, remainingSeconds: Math.max(0, 600 - late) });
});

it.each([
  { first: skip, second: skip, wait: 0 },
  { first: skip, second: resume, wait: 599_999 },
  { first: resume, second: skip, wait: 600_000 },
  { first: skip, second: resume, wait: 600_000 }
])('C07 starts II once for $first.type then $second.type at $wait ms', ({ first, second, wait }) => {
  const h = harness(format);
  h.start();
  h.end();
  h.track('phaseChanged');
  h.clock.advance(wait);
  h.send(first);
  const deadline = h.clock.now() + 50 * 60000;
  h.clock.advance(2333);
  h.send(second);
  expect(h.attempt().sections.II.timer).toEqual({ mode: 'deadline', deadline });
  expect(h.events.filter(e => e.type === 'phaseChanged' && e.to.kind === 'question')).toHaveLength(1);
});

it('C07 permits an immediate resume on a zero-length break', () => {
  const h = harness();
  h.start('I', { ...practice, breakMinutes: 0 });
  h.end();
  expect(h.phase()).toEqual({ kind: 'break', ended: true });
  h.send(resume);
  expect(h.phase()).toEqual({ kind: 'question', section: 'II', index: 0 });
});

const lateCommands: Command[] = [
  { type: 'goToQuestion', index: 1 }, { type: 'next' }, { type: 'back' }, { type: 'openReview' },
  { type: 'endSection', confirmed: true }, { type: 'selectOption', question: 1, option: 'A' },
  { type: 'clearOption', question: 1 }, { type: 'setEliminated', question: 1, option: 'C', eliminated: true },
  { type: 'setMarked', question: 1, marked: true }, { type: 'setAnnotations', scope: 'I:q', payload: [] },
  { type: 'setResponse', part: 'B', doc: response('late') }, hide, dismiss, pause, { type: 'endUnscheduledBreak' }
];

describe.each(sections)('Expiry of %s', section => {
  const duration = (section === 'I' ? 80 : 50) * 60_000;

  it.each(lateCommands)('G12 locks before processing $type at the deadline', command => {
    const h = harness(format);
    h.start(section);
    h.clock.advance(duration);
    h.track('timeUp', 'commandRejected');
    expect(h.engine.dispatch(command)).toEqual({ ok: false, reason: 'timeExpired' });
    expect(h.events).toEqual([
      { type: 'timeUp', section },
      { type: 'commandRejected', command: command.type, reason: 'timeExpired' }
    ]);
    const restored = createEngine(h.deps);
    expect(restored.restore(h.engine.snapshot())).toEqual({ ok: true });
    expect(restored.getState().phase.kind).toBe(section === 'I' ? 'break' : 'finished');
  });

  it('T21 honors a confirmed Exit at expiry and saves the newly locked phase', () => {
    const h = harness(format);
    h.start(section);
    h.send({ type: 'openReview' });
    h.clock.advance(duration);
    h.track('phaseChanged', 'timeUp');
    h.send(leave);
    expect(h.phase()).toEqual({ kind: 'home' });
    expect(h.events.map(e => e.type)).toEqual(['timeUp', 'phaseChanged', 'phaseChanged']);
    expect(h.engine.restore(h.engine.snapshot())).toEqual({ ok: true });
    expect(h.phase().kind).toBe(section === 'I' ? 'break' : 'finished');
    expect(h.attempt().sections[section].endedBy).toBe('timeUp');
  });

  it('T21 applies ordinary phase guards to preferences after expiry', () => {
    const h = harness(format);
    h.start(section);
    h.clock.advance(duration);
    expect(h.engine.dispatch({ type: 'setPref', key: 'lineReader', value: true }))
      .toEqual({ ok: false, reason: 'wrongPhase' });
    expect(h.attempt().prefs.lineReader).toBe(false);
  });
});

it.each([skip, resume])('T21 permits $type when the dispatch itself observes both deadlines', command => {
  const h = harness(format);
  h.start();
  h.clock.advance(90 * 60_000);
  h.track('timeUp', 'breakEnded', 'positionChanged');
  h.send(command);
  expect(h.events.map(e => e.type)).toEqual(['timeUp', 'breakEnded', 'positionChanged']);
  expect(h.attempt().sections.II.timer).toEqual({ mode: 'deadline', deadline: h.clock.now() + 50 * 60_000 });
});

it('C03 round trips fractional starts and break anchors without creating an extra second', () => {
  const h = harness();
  h.clock.time = 0.1;
  h.start('I', { ...practice, breakMinutes: 60 });
  h.advance(1_000.3);
  h.end();
  expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
  h.clock.time = 7_001_501.069999999;
  h.send(skip);
  expect(h.attempt().sections.II.remainingSeconds).toBe(3600);
  expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
  h.advance(3_599_999.9999);
  expect(h.attempt().sections.II.remainingSeconds).toBe(1);
  h.advance(0.001);
  expect(h.phase().kind).toBe('finished');
});

it('G12 reconciles expiry even when a malformed command or inapplicable takeover arrives first', () => {
  for (const command of [null, { type: 'continueHere', snapshot: null }]) {
    const h = harness();
    h.start();
    h.clock.advance(5_400_000);
    expect(h.engine.dispatch(command as unknown as Command).ok).toBe(false);
    expect(h.phase().kind).toBe('break');
  }
});
