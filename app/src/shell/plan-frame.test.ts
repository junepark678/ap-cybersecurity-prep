import { describe, expect, it } from 'vitest';
import { finishPart, planFixture } from '../testing/plan-fixture';
import { t, text } from '../text/catalogue';
import {
  activePart, nextEnds, partsDone, planAnswered, planBreak, planDirectionLines, planEarlyEnd, planFrameView, planIntroTime,
  planLeaveWords, planNavigatorGrid, planReviewGrid, routed, sectionHeading, sittingSubject,
} from './plan-frame';

type Fixture = ReturnType<typeof planFixture>;

/** Through the first three parts of fx-paper4 to the intro of m4, which includes m1 and m2 read only. */
async function toLastPart(fixture: Fixture) {
  const session = fixture.start();
  await session.ready;
  await session.dispatch({ type: 'begin' });
  await session.dispatch({ type: 'respond', id: 'fx-paper4-m1-q01', value: true });
  await finishPart(session);
  await session.dispatch({ type: 'begin' });
  await finishPart(session);
  await session.dispatch({ type: 'skipBreak' });
  await session.dispatch({ type: 'begin' });
  await finishPart(session);
  return session;
}

function view(session: Awaited<ReturnType<typeof toLastPart>>) {
  const state = session.getState();
  const subject = sittingSubject(session);
  const part = activePart(subject, state)!;
  const policy = session.policy()!;
  return { state, subject, part, policy, frame: planFrameView(session, state, subject, part, policy) };
}

describe('the framed plan sitting models (#435)', () => {
  it('words leaving by the attempt\'s own clock policy: a clock that runs, one that stops while away, or none', () => {
    const untimed = { clock: text.exitClockUntimed, acknowledge: text.exitAcknowledgeUntimed };
    expect(planLeaveWords(38, 'runs')).toEqual({ clock: text.exitClock, acknowledge: text.exitAcknowledge });
    expect(planLeaveWords(38, 'freezes')).toEqual({ clock: text.exitClockFrozen, acknowledge: text.exitAcknowledgeFrozen });
    expect(planLeaveWords(null, 'runs')).toEqual(untimed);
    expect(planLeaveWords(null, 'freezes')).toEqual(untimed);
    // The frozen words make no claim that time is lost while away.
    expect(text.exitClockFrozen).not.toMatch(/count against|keeps running/);
  });

  it('reads an item not loaded yet as number 0, and a loaded one as authored', async () => {
    const session = planFixture('fx-paper4').start();
    await session.ready;
    const subject = sittingSubject(session);
    expect(subject.parts.get('m1')!.items.map(item => item.number)).toEqual([1]);
    expect(subject.parts.get('m4')!.items.map(item => item.number)).toEqual([0]);
  });

  it('counts a response as work by its kind', () => {
    expect(planAnswered(undefined)).toBe(false);
    expect(planAnswered({ response: null })).toBe(false);
    expect(planAnswered({ response: '' })).toBe(false);
    expect(planAnswered({ response: '  ' })).toBe(false);
    expect(planAnswered({ response: 'A' })).toBe(true);
    expect(planAnswered({ response: ' 1/2 ' })).toBe(true);
    expect(planAnswered({ response: true })).toBe(true);
    expect(planAnswered({ response: false })).toBe(false);
    const typed = (line: string) => ({ v: 1 as const, paragraphs: [{ indent: 0, runs: line ? [{ text: line, marks: [] }] : [] }] });
    expect(planAnswered({ response: typed('') })).toBe(false);
    expect(planAnswered({ response: typed('Because') })).toBe(true);
  });

  it('counts a handwritten question in written parts as answered only when every part is marked complete (#360)', () => {
    const parts = ['a', 'b', 'c'];
    expect(planAnswered({ response: null }, parts)).toBe(false);
    expect(planAnswered({ response: [] }, parts)).toBe(false);
    expect(planAnswered({ response: ['a', 'c'] }, parts)).toBe(false);
    expect(planAnswered({ response: ['a', 'b', 'c'] }, parts)).toBe(true);
    expect(partsDone(['a', 'c'])).toEqual(['a', 'c']);
    for (const response of [null, true, false, 'a', { v: 1, paragraphs: [] }]) expect(partsDone(response as never)).toEqual([]);
  });

  it('shows a question in parts as answered in the grids once all its parts are marked (#360)', async () => {
    const session = planFixture('fx-bc-frq').start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    const answered = () => {
      const state = session.getState();
      const subject = sittingSubject(session);
      const part = activePart(subject, state)!;
      return planNavigatorGrid(subject, part, session.policy()!, state).cells.map(cell => [cell.id, cell.answered]);
    };
    const [first, second] = ['fx-bc-frq-frq-a-q01', 'fx-bc-frq-frq-a-q02'];
    await session.dispatch({ type: 'respond', id: first, value: ['a', 'b', 'c'] });
    expect(answered()).toEqual([[first, false], [second, false]]);
    await session.dispatch({ type: 'respond', id: first, value: ['a', 'b', 'c', 'd'] });
    expect(answered()).toEqual([[first, true], [second, false]]);
    expect(sittingSubject(session).parts.get('frq-b')!.items.map(item => item.parts))
      .toEqual([['a', 'b', 'c'], ['a', 'b', 'c'], ['a', 'b', 'c', 'd'], ['a', 'b', 'c']]);
  });

  it('frames a part: its section title, "Question N of M" over its own prompts, Back, Next and the review page', async () => {
    const session = planFixture('fx-paper4').start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    let { frame } = view(session);
    expect(frame).toMatchObject({
      title: 'Section 1', studentName: '', review: false, back: false, next: true,
      position: { number: 1, total: 1, label: 'Question 1 of 1' },
    });
    expect(frame.timer).toMatchObject({ remainingSeconds: 62 * 60, hidden: false });
    await session.dispatch({ type: 'review' });
    ({ frame } = view(session));
    expect(frame).toMatchObject({ review: true, position: null, back: true, next: true });
  });

  it('names an included prompt with its own section, and shows an authored number that is not the position', async () => {
    const fixture = planFixture('fx-paper4');
    (fixture.exam.manifest.plan.modules.find(module => module.id === 'm4')!.items[0] as { number?: number }).number = 17;
    const session = await toLastPart(fixture);
    await session.dispatch({ type: 'begin' });
    let current = view(session);
    expect(current.frame.title).toBe('Section 4');
    expect(current.frame.position).toEqual({ number: 1, total: 3, label: 'Question 17 (1 of 1)' });
    await session.dispatch({ type: 'next' });
    current = view(session);
    expect(current.policy.current).toMatchObject({ id: 'fx-paper4-m1-q01', writable: false });
    expect(current.frame.position).toEqual({ number: 2, total: 3, label: 'Earlier prompt 1 from Section 1' });
    expect(current.frame.back).toBe(true);
  });

  it('lists includes read only in the navigator, and in the review card only for an "all" scope', async () => {
    for (const review of ['module', 'all'] as const) {
      const fixture = planFixture('fx-paper4');
      fixture.exam.manifest.plan.modules.find(module => module.id === 'm4')!.review = review;
      const session = await toLastPart(fixture);
      await session.dispatch({ type: 'begin' });
      const { subject, part, policy, state } = view(session);
      const navigator = planNavigatorGrid(subject, part, policy, state);
      expect(navigator.title).toBe('Section 4 Questions');
      expect(navigator.cells.map(cell => [cell.id, cell.current])).toEqual([['fx-paper4-m4-q01', true]]);
      expect(navigator.groups!.map(group => [group.title, group.cells.map(cell => [cell.id, cell.answered, cell.readOnly])])).toEqual([
        ['From Section 1, to read only', [['fx-paper4-m1-q01', true, true]]],
        ['From Section 2, to read only', [['fx-paper4-m2-q01', false, true]]],
      ]);
      const card = planReviewGrid(subject, part, policy, state)!;
      expect(card.cells.map(cell => cell.id)).toEqual(['fx-paper4-m4-q01']);
      expect((card.groups ?? []).map(group => group.title)).toEqual(review === 'all'
        ? ['From Section 1, to read only', 'From Section 2, to read only'] : []);
    }
  });

  it('has no review card where the part reviews nothing, and there Next on the last prompt ends the part', async () => {
    const fixture = planFixture('fx-paper4');
    fixture.exam.manifest.plan.modules.find(module => module.id === 'm1')!.review = 'none';
    const session = fixture.start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    const { subject, part, policy, state, frame } = view(session);
    expect(planReviewGrid(subject, part, policy, state)).toBeNull();
    expect(nextEnds(policy, false)).toBe(true);
    expect(frame.next).toBe(true);

    const locked = planFixture('fx-paper4', { allowEarlyEnd: false });
    locked.exam.manifest.plan.modules.find(module => module.id === 'm1')!.review = 'none';
    const strict = locked.start();
    await strict.ready;
    await strict.dispatch({ type: 'begin' });
    expect(nextEnds(strict.policy()!, false)).toBe(false);
    expect(view(strict).frame.next).toBe(false);
  });

  it('words the early end by timing and by what follows it, and offers none where the options forbid it', async () => {
    const timed = planFixture('fx-paper4').start();
    await timed.ready;
    await timed.dispatch({ type: 'begin' });
    await timed.dispatch({ type: 'review' });
    const first = view(timed);
    expect(planEarlyEnd(timed, first.state, first.part, first.policy)).toEqual({
      title: 'End Section 1 now?', body: t('planEarlyEndBodyTimed', { section: 'Section 1' }), lock: text.earlyEndLock,
      acknowledgment: t('earlyEndCheckbox', { section: 'Section 1' }),
    });

    const untimed = await toLastPart(planFixture('fx-paper4', { timing: 'untimed' }));
    await untimed.dispatch({ type: 'begin' });
    await untimed.dispatch({ type: 'review' });
    const last = view(untimed);
    expect(planEarlyEnd(untimed, last.state, last.part, last.policy)!.body).toBe(t('planEarlyEndBodyUntimedLast', { section: 'Section 4' }));

    const strict = planFixture('fx-paper4', { allowEarlyEnd: false }).start();
    await strict.ready;
    await strict.dispatch({ type: 'begin' });
    await strict.dispatch({ type: 'review' });
    const none = view(strict);
    expect(planEarlyEnd(strict, none.state, none.part, none.policy)).toBeNull();
  });

  it('names the break\'s sections in its heading, note and guidance, and holds the clock at 0:00', async () => {
    const session = planFixture('fx-paper4').start();
    await session.ready;
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    const state = session.getState();
    expect(state.phase.kind).toBe('break');
    const subject = sittingSubject(session);
    expect(planBreak(subject, state, 600)).toEqual({
      remainingSeconds: 600, clock: '10:00', ended: false, studentName: '',
      over: 'Section 2 is over.', note: 'At 0:00, or when you select Skip Break, Section 3 opens.',
      tips: [text.breakTip1, text.breakTip2, 'Section 2 is closed. You can no longer change your answers in it.',
        'Section 3 starts with all of its time, whether you wait or skip.', 'Settle back at your screen before starting Section 3.'],
    });
    expect(planBreak(subject, state, -4)).toMatchObject({ remainingSeconds: 0, clock: '0:00', ended: true });
    expect(planBreak(subject, state, null)).toMatchObject({ remainingSeconds: 0, ended: true });
  });

  it('heads a page between parts with the section it prepares', async () => {
    const session = planFixture('fx-paper4').start();
    const subject = sittingSubject(session);
    expect(sectionHeading(subject, session.getState())).toBe('Section 1');
    await session.ready;
    await session.dispatch({ type: 'begin' });
    expect(sectionHeading(subject, session.getState())).toBe('Section 1');
    await finishPart(session);
    expect(sectionHeading(sittingSubject(session), session.getState())).toBe('Section 2');
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    // At the break no section is being prepared.
    expect(sectionHeading(sittingSubject(session), session.getState())).toBeNull();
  });

  it('marks a module chosen by a local rule, and words the intro\'s time and directions', async () => {
    const session = planFixture('fx-branch').start();
    await session.ready;
    expect(routed(session.getState())).toBe(false);
    await session.dispatch({ type: 'begin' });
    await finishPart(session);
    expect(session.getState().phase).toMatchObject({ kind: 'intro' });
    expect(routed(session.getState())).toBe(true);
    expect(planIntroTime(null)).toBe(text.introUntimed);
    expect(planIntroTime(62)).toBe('Time for this section: 62:00');
    const subject = sittingSubject(session);
    const part = activePart(subject, session.getState())!;
    expect(planDirectionLines(subject, part, true).length).toBeGreaterThan(planDirectionLines(subject, part, false).length);
  });
});
