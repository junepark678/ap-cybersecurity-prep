import { describe, expect, it } from 'vitest';
import { full, harness, mini } from '../../testing/session-support';
import { formatClock, frameModel } from './model';

describe('the frame model (#76)', () => {
  it('has no frame before a section starts or between sections', () => {
    const h = harness();
    expect(frameModel(h.engine.getState(), full.pack)).toBeNull();
    h.setup();
    expect(h.phase().kind).toBe('sectionIntro');
    expect(frameModel(h.engine.getState(), full.pack)).toBeNull();
    h.send({ type: 'beginSection' });
    h.end();
    expect(h.phase().kind).toBe('break');
    expect(frameModel(h.engine.getState(), full.pack)).toBeNull();
  });

  it('frames Section II with its own title and timer and a "Part A of E" pill (#82, #92, DEC-59)', () => {
    const two = harness();
    two.start('II');
    const model = frameModel(two.engine.getState(), full.pack)!;
    expect(model).toEqual({
      section: 'II', title: 'Section II', studentName: 'Robin', review: false, back: false, next: true, partsMenu: true, tools: [],
      position: { number: 1, total: 5, label: 'Part A of E' },
      timer: { remainingSeconds: full.pack.section2.minutes * 60, hidden: false, warning: false, noticeOpen: false },
    });
    two.send({ type: 'next' });
    expect(frameModel(two.engine.getState(), full.pack)).toMatchObject({ back: true, next: true, position: { label: 'Part B of E' } });
    two.send({ type: 'goToQuestion', index: 4 });
    expect(frameModel(two.engine.getState(), full.pack)).toMatchObject({ back: true, next: true, position: { number: 5, label: 'Part E of E' } });
    // DEC-60, DEC-25: S9 has no centre pill, keeps Back and offers Next (the early end) in Practice mode.
    two.send({ type: 'openReview' });
    expect(frameModel(two.engine.getState(), full.pack)).toMatchObject({ section: 'II', position: null, review: true, back: true, next: true });
  });

  it('omits S9 Next under strict timing and keeps it untimed (DEC-25, DEC-60)', () => {
    const strict = harness();
    strict.start('II', { timing: 'standard', allowEarlyEnd: false, breakMinutes: 10, clockOnExit: 'runs' });
    strict.send({ type: 'openReview' });
    expect(frameModel(strict.engine.getState(), full.pack)).toMatchObject({ review: true, back: true, next: false });
    const untimed = harness();
    untimed.start('II', { timing: 'untimed', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs' });
    untimed.send({ type: 'openReview' });
    expect(frameModel(untimed.engine.getState(), full.pack)).toMatchObject({ review: true, next: true, timer: null });
  });

  it('shows question 1 without Back, with the title, name and the engine time', () => {
    const h = harness();
    h.start();
    const model = frameModel(h.engine.getState(), full.pack)!;
    expect(model).toEqual({
      section: 'I', title: 'Section I', studentName: 'Robin', partsMenu: false, tools: [],
      timer: { remainingSeconds: full.pack.section1.minutes * 60, hidden: false, warning: false, noticeOpen: false },
      position: { number: 1, total: 60, label: 'Question 1 of 60' }, review: false, back: false, next: true,
    });
  });

  it('follows Next and Back through the engine, keeping Next on the last question', () => {
    const h = harness();
    h.start();
    h.send({ type: 'next' });
    expect(frameModel(h.engine.getState(), full.pack)).toMatchObject({ position: { label: 'Question 2 of 60' }, back: true, next: true });
    h.send({ type: 'back' });
    expect(frameModel(h.engine.getState(), full.pack)).toMatchObject({ position: { number: 1 }, back: false });
    h.send({ type: 'goToQuestion', index: 59 });
    expect(frameModel(h.engine.getState(), full.pack)).toMatchObject({ position: { label: 'Question 60 of 60' }, back: true, next: true });
  });

  it('frames the review page with Back and no centre pill; Next follows the practice options (DEC-46, DEC-25)', () => {
    const review = (options?: Parameters<ReturnType<typeof harness>['start']>[1]) => {
      const h = harness();
      h.start('I', options);
      h.send({ type: 'goToQuestion', index: 59 });
      h.send({ type: 'next' });
      expect(h.phase()).toEqual({ kind: 'review', section: 'I' });
      return frameModel(h.engine.getState(), full.pack);
    };
    // Practice mode on (the default): review Next offers the confirmed early end.
    expect(review()).toMatchObject({ position: null, back: true, next: true });
    // A strict timed sitting has no review Next until expiry; untimed always allows a confirmed end.
    expect(review({ timing: 'standard', allowEarlyEnd: false, breakMinutes: 10, clockOnExit: 'runs' })).toMatchObject({ position: null, back: true, next: false });
    expect(review({ timing: 'extended', extendedMinutes: { I: 120, II: 75 }, allowEarlyEnd: false, breakMinutes: 10, clockOnExit: 'runs' })).toMatchObject({ next: false });
    expect(review({ timing: 'untimed', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs' })).toMatchObject({ next: true });
  });

  it('counts the package it is given and reads the remaining time on every tick', () => {
    const h = harness(mini.pack);
    h.start();
    expect(frameModel(h.engine.getState(), mini.pack)!.position!.label).toBe('Question 1 of 8');
    h.advance(61_500);
    expect(frameModel(h.engine.getState(), mini.pack)!.timer!.remainingSeconds).toBe(mini.pack.section1.minutes * 60 - 61);
  });

  it('reads untimed sections as no timer', () => {
    const h = harness();
    h.start('I', { timing: 'untimed', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs' });
    expect(frameModel(h.engine.getState(), full.pack)!.timer).toBeNull();
  });
});

describe('DEC-22 clock digits', () => {
  it.each([
    [80 * 60, '80:00'], [50 * 60, '50:00'], [3600, '60:00'], [3599, '59:59'], [301, '5:01'], [300, '5:00'],
    [59, '0:59'], [7, '0:07'], [0, '0:00'], [-3, '0:00'], [90 * 60, '90:00'], [12.2, '0:13'],
  ])('%s seconds read %s', (seconds, digits) => {
    expect(formatClock(seconds)).toBe(digits);
  });
});
