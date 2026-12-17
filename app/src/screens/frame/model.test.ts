import { describe, expect, it } from 'vitest';
import { full, harness, mini } from '../../testing/session-support';
import { formatClock, frameModel } from './model';

describe('the frame model (#76)', () => {
  it('has no frame before the first question or on the break', () => {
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

  it('frames Section II with its title, clock and name; its footer controls belong to B3.4 (#81, DEC-59)', () => {
    const two = harness();
    two.start('II');
    expect(frameModel(two.engine.getState(), full.pack)).toEqual({
      section: 'II', title: 'Section II', remainingSeconds: full.pack.section2.minutes * 60, studentName: 'Robin',
      position: null, back: false, next: false,
    });
  });

  it('shows question 1 without Back, with the title, name and the engine time', () => {
    const h = harness();
    h.start();
    const model = frameModel(h.engine.getState(), full.pack)!;
    expect(model).toEqual({
      section: 'I', title: 'Section I', remainingSeconds: full.pack.section1.minutes * 60, studentName: 'Robin',
      position: { number: 1, total: 60, label: 'Question 1 of 60' }, back: false, next: true,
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

  it('frames the review page with Back, no centre pill and no Next (DEC-46)', () => {
    const h = harness();
    h.start();
    h.send({ type: 'goToQuestion', index: 59 });
    h.send({ type: 'next' });
    expect(h.phase()).toEqual({ kind: 'review', section: 'I' });
    expect(frameModel(h.engine.getState(), full.pack)).toMatchObject({ position: null, back: true, next: false });
  });

  it('counts the package it is given and reads the remaining time on every tick', () => {
    const h = harness(mini.pack);
    h.start();
    expect(frameModel(h.engine.getState(), mini.pack)!.position!.label).toBe('Question 1 of 8');
    h.advance(61_500);
    expect(frameModel(h.engine.getState(), mini.pack)!.remainingSeconds).toBe(mini.pack.section1.minutes * 60 - 61);
  });

  it('reads untimed sections as no digits', () => {
    const h = harness();
    h.start('I', { timing: 'untimed', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs' });
    expect(frameModel(h.engine.getState(), full.pack)!.remainingSeconds).toBeNull();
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
