// Clock behaviour with a fake clock: section and break sequencing, boundaries, the five-minute
// state, hiding, backward clocks, sleep across deadlines, and exactly-once break commands.
import { describe, expect, it } from 'vitest';
import { MINUTE, SECOND, harness, type Harness } from '../testing/engine-harness';
import { FIVE_MINUTE_SECONDS } from './engine';
import type { SectionId } from './types';

/** Start the section and return its deadline. */
function running(section: SectionId): { h: Harness; deadline: number } {
  const h = section === 'I' ? harness().toSectionOne() : harness().toSectionTwo();
  const timer = h.engine.getState().attempt!.sections[section].timer;
  if (timer?.mode !== 'deadline') throw new Error('no deadline');
  return { h, deadline: timer.deadline };
}

describe('the sitting with a fake clock', () => {
  it('Section I time-up leads to the break; the break end enables resume without starting; skip starts at once; Section II time-up finishes', () => {
    const h = harness().toSectionOne();
    h.clock.advance(90 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.phase()).toBe('break');
    expect(h.send({ type: 'resumeAfterBreak' }).ok).toBe(false);
    h.clock.advance(10 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.phase()).toBe('break ended');
    expect(h.engine.getState().attempt!.sections.II.status).toBe('notStarted');
    h.ok({ type: 'resumeAfterBreak' });
    expect(h.phase()).toBe('question II 0');
    h.clock.advance(60 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.phase()).toBe('finished');

    const skip = harness().toBreakByTimeUp();
    skip.clock.advance(1);
    skip.ok({ type: 'skipBreak' });
    expect(skip.phase()).toBe('question II 0');
    expect(skip.engine.getState().attempt!.sections.II.startedAt).toBe(skip.clock.now());
  });
});

describe('boundaries', () => {
  for (const section of ['I', 'II'] as const) {
    it(`Section ${section}: 301, 300 and 299 seconds left`, () => {
      const { h, deadline } = running(section);
      h.clock.set(deadline - 301 * SECOND);
      h.ok({ type: 'tick' });
      let s = h.engine.getState().attempt!.sections[section];
      expect([s.remainingSeconds, s.fiveMinuteReached]).toEqual([301, false]);
      // Just inside 301: ceil keeps 301.
      h.clock.set(deadline - 300 * SECOND - 1);
      h.ok({ type: 'tick' });
      expect(h.engine.getState().attempt!.sections[section].fiveMinuteReached).toBe(false);
      h.clock.set(deadline - 300 * SECOND);
      h.ok({ type: 'tick' });
      s = h.engine.getState().attempt!.sections[section];
      expect([s.remainingSeconds, s.fiveMinuteReached]).toEqual([300, true]);
      h.clock.set(deadline - 299 * SECOND);
      h.ok({ type: 'tick' });
      s = h.engine.getState().attempt!.sections[section];
      expect([s.remainingSeconds, s.fiveMinuteReached]).toEqual([299, true]);
      expect(h.seen('fiveMinuteReached')).toEqual([{ type: 'fiveMinuteReached', section }]);
    });

    it(`Section ${section}: 1 and 0 seconds left`, () => {
      const { h, deadline } = running(section);
      h.clock.set(deadline - 1 * SECOND);
      h.ok({ type: 'tick' });
      expect(h.remaining(section)).toBe(1);
      expect(h.engine.getState().attempt!.sections[section].status).toBe('running');
      h.clock.set(deadline - 1);
      h.ok({ type: 'tick' });
      expect(h.remaining(section)).toBe(1);
      expect(h.engine.getState().attempt!.sections[section].status).toBe('running');
      h.clock.set(deadline);
      h.ok({ type: 'tick' });
      expect(h.engine.getState().attempt!.sections[section]).toMatchObject({ status: 'ended', endedBy: 'timeUp', remainingSeconds: 0 });
      expect(h.phase()).toBe(section === 'I' ? 'break' : 'finished');
    });
  }

  it('the threshold constant is 300 seconds', () => {
    expect(FIVE_MINUTE_SECONDS).toBe(300);
  });
});

describe('hiding the timer and the five-minute state', () => {
  it('hiding and showing never changes the deadline', () => {
    const { h, deadline } = running('I');
    for (let i = 0; i < 6; i++) {
      h.clock.advance(7 * SECOND);
      h.ok({ type: 'setTimerHidden', hidden: i % 2 === 0 });
      expect(h.engine.getState().attempt!.sections.I.timer).toEqual({ mode: 'deadline', deadline });
    }
    expect(h.seen('timerChanged').length).toBeGreaterThan(0);
  });

  it('the five-minute state is reached exactly once per section and forces the timer visible', () => {
    for (const section of ['I', 'II'] as const) {
      const { h, deadline } = running(section);
      h.ok({ type: 'setTimerHidden', hidden: true });
      for (let t = deadline - 310 * SECOND; t < deadline - 250 * SECOND; t += 250) {
        h.clock.set(t);
        h.ok({ type: 'tick' });
      }
      const s = h.engine.getState().attempt!.sections[section];
      expect(s.fiveMinuteReached).toBe(true);
      expect(s.timerHidden).toBe(false);
      expect(h.seen('fiveMinuteReached').filter((e) => e.section === section)).toHaveLength(1);
      h.ok({ type: 'openReview' });
      h.ok({ type: 'back' });
      h.ok({ type: 'tick' });
      expect(h.seen('fiveMinuteReached').filter((e) => e.section === section)).toHaveLength(1);
    }
  });

  it('a reload after the threshold does not reach it again, and dismissal survives it', () => {
    const { h, deadline } = running('I');
    h.clock.set(deadline - 200 * SECOND);
    h.ok({ type: 'tick' });
    h.ok({ type: 'dismissFiveMinuteNotice' });
    expect(h.ok({ type: 'dismissFiveMinuteNotice' })).toEqual({ ok: true, changed: false });
    const twin = h.twin();
    twin.engine.restore(h.engine.snapshot());
    expect(twin.seen('fiveMinuteReached')).toHaveLength(0);
    expect(twin.engine.getState().attempt!.sections.I.fiveMinuteNoticeDismissed).toBe(true);
  });

  it('a jump from above the threshold to a positive value below it reaches the state once; a jump to zero ends the section instead', () => {
    const { h, deadline } = running('I');
    h.clock.set(deadline - 2 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.seen('fiveMinuteReached')).toHaveLength(1);
    const jump = running('I');
    jump.h.clock.set(jump.deadline + 1);
    jump.h.ok({ type: 'tick' });
    expect(jump.h.seen('fiveMinuteReached')).toHaveLength(0);
    expect(jump.h.phase()).toBe('break');
  });

  it('the state is reached during an unscheduled break too, with the clock still running', () => {
    const { h, deadline } = running('II');
    h.ok({ type: 'startUnscheduledBreak' });
    h.clock.set(deadline - 4 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.engine.getState().attempt!.sections.II.fiveMinuteReached).toBe(true);
    expect(h.remaining('II')).toBe(240);
  });
});

describe('wall clock moving backwards', () => {
  it('never increases remaining time, in a section or on the break', () => {
    const { h } = running('I');
    h.clock.advance(10 * MINUTE);
    h.ok({ type: 'tick' });
    const before = h.remaining('I')!;
    for (const step of [-1, -SECOND, -MINUTE, -24 * 60 * MINUTE]) {
      h.clock.advance(step);
      h.ok({ type: 'tick' });
      expect(h.remaining('I')).toBeLessThanOrEqual(before);
    }
    expect(h.remaining('I')).toBe(before);
    const b = harness().toBreakByTimeUp();
    b.clock.advance(4 * MINUTE);
    b.ok({ type: 'tick' });
    b.clock.advance(-3 * MINUTE);
    b.ok({ type: 'tick' });
    expect(b.engine.getState().attempt!.break.remainingSeconds).toBe(360);
  });

  it('keeps the high-water mark across snapshot and restore', () => {
    const { h } = running('I');
    h.clock.advance(30 * MINUTE);
    h.ok({ type: 'tick' });
    const saved = h.engine.snapshot()!;
    h.clock.advance(-20 * MINUTE);
    const twin = h.twin();
    twin.engine.restore(saved);
    expect(twin.remaining('I')).toBe(60 * 60);
  });
});

describe('sleep across deadlines', () => {
  it('a sleep across the Section I deadline lands on the break with the break clock anchored to that deadline', () => {
    const { h, deadline } = running('I');
    h.clock.set(deadline + 7 * MINUTE + 30 * SECOND);
    h.ok({ type: 'tick' });
    const a = h.engine.getState().attempt!;
    expect(h.phase()).toBe('break');
    expect(a.break.anchor).toBe(deadline);
    expect(a.break.remainingSeconds).toBe(150);
  });

  it('a sleep across both deadlines waits at 0:00 for Resume Testing Now', () => {
    const { h, deadline } = running('I');
    h.clock.set(deadline + 45 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.phase()).toBe('break ended');
    expect(h.engine.getState().attempt!.break.remainingSeconds).toBe(0);
    expect(h.seen('timeUp')).toHaveLength(1);
    expect(h.seen('breakEnded')).toHaveLength(1);
  });

  it('an early end anchors the break to the confirmation, not to the Section I deadline', () => {
    const h = harness().toSectionOne();
    h.clock.advance(40 * MINUTE);
    h.ok({ type: 'openReview' });
    h.ok({ type: 'endSection', confirmed: true });
    h.clock.advance(9 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.engine.getState().attempt!.break.remainingSeconds).toBe(60);
  });

  it('a zero-minute break is over as soon as it begins', () => {
    const h = harness().toBreakByTimeUp({ breakMinutes: 0 });
    expect(h.phase()).toBe('break ended');
    h.ok({ type: 'resumeAfterBreak' });
    expect(h.phase()).toBe('question II 0');
  });

  it('the configured break length replaces the package one', () => {
    const h = harness().toBreakByTimeUp({ breakMinutes: 3 });
    expect(h.engine.getState().attempt!.break.remainingSeconds).toBe(180);
  });
});

describe('exactly-once break commands', () => {
  it('a double skip starts Section II once with one deadline', () => {
    const h = harness().toBreakByTimeUp();
    h.ok({ type: 'skipBreak' });
    const deadline = h.engine.getState().attempt!.sections.II.timer;
    h.clock.advance(2 * SECOND);
    expect(h.ok({ type: 'skipBreak' })).toEqual({ ok: true, changed: false });
    expect(h.engine.getState().attempt!.sections.II.timer).toEqual(deadline);
    expect(h.seen('sectionStarted').filter((e) => e.section === 'II')).toHaveLength(1);
  });

  it('a skip racing a resume at the end of the break starts Section II once with one deadline', () => {
    for (const order of [['skipBreak', 'resumeAfterBreak'], ['resumeAfterBreak', 'skipBreak']] as const) {
      const h = harness().toBreakByTimeUp();
      h.clock.advance(10 * MINUTE);
      const results = order.map((type) => h.send({ type }));
      expect(results.map((r) => r.ok)).toEqual([true, true]);
      expect(results.filter((r) => r.ok && r.changed)).toHaveLength(1);
      expect(h.seen('sectionStarted').filter((e) => e.section === 'II')).toHaveLength(1);
      expect(h.engine.getState().attempt!.sections.II.timer).toEqual({ mode: 'deadline', deadline: h.clock.now() + 60 * MINUTE });
      expect(h.engine.getState().attempt!.break.resolution).toBe(order[0] === 'skipBreak' ? 'skipped' : 'resumed');
    }
  });

  it('a skip sent just before the break ends and a resume just after still start Section II once', () => {
    const h = harness().toBreakByTimeUp();
    h.clock.advance(10 * MINUTE - 1);
    h.ok({ type: 'skipBreak' });
    h.clock.advance(1);
    expect(h.ok({ type: 'resumeAfterBreak' })).toEqual({ ok: true, changed: false });
    expect(h.seen('sectionStarted').filter((e) => e.section === 'II')).toHaveLength(1);
  });

  it('a break command replayed from a stored snapshot does not restart Section II', () => {
    const h = harness().toBreakByTimeUp();
    h.ok({ type: 'skipBreak' });
    h.clock.advance(5 * MINUTE);
    const saved = h.engine.snapshot()!;
    const twin = h.twin();
    twin.engine.restore(saved);
    expect(twin.ok({ type: 'skipBreak' })).toEqual({ ok: true, changed: false });
    expect(twin.remaining('II')).toBe(55 * 60);
  });
});

describe('timing options', () => {
  it('extended timing multiplies both sections; the break is unchanged', () => {
    const h = harness().toSectionOne({ timing: 'extended', extendedFactor: 1.5 });
    expect(h.remaining('I')).toBe(135 * 60);
    expect(h.engine.getState().attempt!.sections.II.durationMs).toBe(90 * MINUTE);
  });

  it('untimed sections never expire and report no remaining time', () => {
    const h = harness().toSectionOne({ timing: 'untimed' });
    h.clock.advance(1000 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.phase()).toBe('question I 0');
    expect(h.remaining('I')).toBeNull();
    expect(h.engine.getState().attempt!.sections.I.timer).toEqual({ mode: 'untimed' });
  });
});

describe('events and tick', () => {
  it('tick reports changed only when time moved the state', () => {
    const h = harness().toSectionOne();
    expect(h.ok({ type: 'tick' })).toEqual({ ok: true, changed: false });
    h.clock.advance(SECOND);
    expect(h.ok({ type: 'tick' })).toEqual({ ok: true, changed: true });
  });

  it('a whole-second change emits timerChanged and a non-durable changed', () => {
    const h = harness().toSectionOne();
    const before = h.events.length;
    h.clock.advance(SECOND);
    h.ok({ type: 'tick' });
    expect(h.events.slice(before)).toEqual([{ type: 'timerChanged', section: 'I' }, { type: 'changed', durable: false }]);
  });

  it('a phase change emits flushRequired with the current snapshot before changed', () => {
    const h = harness().toSectionOne();
    const before = h.events.length;
    h.ok({ type: 'openReview' });
    const types = h.events.slice(before).map((e) => e.type);
    expect(types).toEqual(['phaseChanged', 'flushRequired', 'changed']);
    expect(h.last('flushRequired')!.snapshot).toEqual(h.engine.snapshot());
  });

  it('subscribe listeners run once per change and stop after unsubscribing', () => {
    const h = harness().toSectionOne();
    let calls = 0;
    const off = h.engine.subscribe(() => { calls++; });
    h.ok({ type: 'next' });
    h.ok({ type: 'goToQuestion', index: 1 }); // no change
    off();
    h.ok({ type: 'next' });
    expect(calls).toBe(1);
  });
});
