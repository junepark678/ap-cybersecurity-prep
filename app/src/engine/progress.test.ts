import { expect, it } from 'vitest';
import { full, harness } from '../testing/session-support';
import { practice, response } from '../testing/session-fixtures';
import { createEngine, type Snapshot } from './index';

const leave = { type: 'exitToHome', confirmed: true } as const;
const lock = { type: 'setReadOnly', readOnly: true } as const;
const skip = { type: 'skipBreak' } as const;

function refusedTakeover(h: ReturnType<typeof harness>, snapshot: Snapshot) {
  h.send(lock);
  const before = h.engine.getState();
  h.track('commandRejected', 'fiveMinuteReached', 'changed');
  expect(h.engine.dispatch({ type: 'continueHere', snapshot })).toEqual({ ok: false, reason: 'sectionLocked' });
  expect(h.engine.getState()).toBe(before);
  expect(before.readOnly).toBe(true);
  expect(h.events).toEqual([{ type: 'commandRejected', command: 'continueHere', reason: 'sectionLocked' }]);
}

it('G17 remembers a lock after opening and cancelling setup and completing another attempt', () => {
  const h = harness();
  h.start();
  const stale = h.engine.snapshot();
  h.end();
  h.send(skip);
  h.send(leave);
  const current = h.engine.snapshot();
  h.send({ type: 'openSetup', examId: full.pack.exam });
  h.send({ type: 'cancelSetup' });
  expect(h.engine.restore(stale)).toEqual({ ok: false, reason: 'sectionLocked' });
  const other = structuredClone(current);
  other.attempt!.id = 'other';
  expect(h.engine.restore(other)).toEqual({ ok: true });
  h.end();
  h.send(leave);
  expect(h.engine.restore(stale)).toEqual({ ok: false, reason: 'sectionLocked' });
  expect(h.engine.restore(current)).toEqual({ ok: true });
  expect(h.phase()).toEqual({ kind: 'question', section: 'II', index: 0 });
});

it('G02 refuses a reused attempt id instead of resetting its progress', () => {
  const h = harness();
  h.start('II');
  h.send(leave);
  h.send({ type: 'openSetup', examId: full.pack.exam });
  expect(h.engine.dispatch({ type: 'startAttempt', studentName: 'Robin', options: practice }))
    .toEqual({ ok: false, reason: 'invalidPayload' });
  expect(h.phase().kind).toBe('setup');
});

const changes: [string, (snapshot: Snapshot) => void][] = [
  ['answer', s => { s.attempt!.questions[1].selected = 'A'; }],
  ['elimination', s => { s.attempt!.questions[1].eliminated.push('B'); }],
  ['mark', s => { s.attempt!.questions[2].marked = true; }],
  ['annotation', s => { s.attempt!.annotations['I:q'] = { note: 'changed' }; }],
  ['practice setting', s => { s.attempt!.options.clockOnExit = 'freezes'; }]
];
it.each(changes)('G17 refuses a divergent locked %s even with both snapshots in II', (_, mutate) => {
  const h = harness();
  h.start('II');
  const snapshot = h.engine.snapshot();
  mutate(snapshot);
  expect(createEngine(h.deps).restore(snapshot)).toEqual({ ok: true });
  refusedTakeover(h, snapshot);
});

it('G17 refuses a changed locked response at results', () => {
  const h = harness();
  h.start('II');
  h.end();
  h.send({ type: 'openResults', answers: full.answers });
  const snapshot = h.engine.snapshot();
  snapshot.attempt!.responses.B = response('after lock');
  refusedTakeover(h, snapshot);
});

it('G17 refuses to extend the II clock through a second start from a shared break', () => {
  const h = harness();
  h.start();
  h.end();
  const common = h.engine.snapshot();
  h.send(skip);
  const original = h.attempt().sections.II.timer;
  h.advance(240_000);
  const twin = createEngine(h.deps);
  expect(twin.restore(common)).toEqual({ ok: true });
  expect(twin.dispatch(skip)).toEqual({ ok: true });
  refusedTakeover(h, twin.snapshot());
  expect(h.attempt().sections.II.timer).toEqual(original);
});

it.each(['I', 'II'] as const)('G17 preserves the dismissed warning in %s across stale takeover', section => {
  const h = harness();
  h.start(section);
  const before = h.engine.snapshot();
  h.advance((h.attempt().sections[section].remainingSeconds! - 300) * 1000);
  const undismissed = h.engine.snapshot();
  h.send({ type: 'dismissFiveMinuteNotice' });
  refusedTakeover(h, before);
  expect(h.engine.dispatch({ type: 'continueHere', snapshot: undismissed })).toEqual({ ok: false, reason: 'sectionLocked' });
  expect(h.attempt().sections[section].fiveMinuteNoticeDismissed).toBe(true);
  expect(h.events.some(e => e.type === 'fiveMinuteReached')).toBe(false);
});

it('G17 an older frozen exit cannot restore time, including within the same second', () => {
  const h = harness();
  h.start('I', { ...practice, clockOnExit: 'freezes' });
  h.send(leave);
  const first = h.engine.snapshot();
  expect(h.engine.restore(first)).toEqual({ ok: true });
  h.advance(300_025);
  h.send(leave);
  expect(h.engine.restore(first)).toEqual({ ok: false, reason: 'sectionLocked' });
  const latest = h.engine.snapshot();
  const inflated = structuredClone(latest);
  const timer = inflated.attempt!.sections.I.timer;
  if (timer.mode !== 'frozen') throw new Error('expected frozen exit');
  timer.remainingMs += 10;
  expect(h.engine.restore(inflated)).toEqual({ ok: false, reason: 'sectionLocked' });
  expect(h.engine.restore(latest)).toEqual({ ok: true });
  expect(h.attempt().sections.I.remainingSeconds).toBe(5100);
});

it('G08 protects retained nested references, phase events and scoped notes after lock', () => {
  const h = harness();
  h.start();
  h.send({ type: 'selectOption', question: 1, option: 'B' });
  h.send({ type: 'setAnnotations', scope: 'I:q', payload: { note: 'saved' } });
  const { questions, sections, annotations } = h.attempt();
  const timer = sections.I.timer;
  expect(Reflect.set(timer, 'deadline', h.clock.now() + 99_000_000)).toBe(false);
  h.engine.on('phaseChanged', event => {
    expect(Reflect.set(event.to, 'kind', 'home')).toBe(false);
  });
  h.advance(5_400_000);
  h.send(skip);
  expect(Reflect.set(questions[1], 'selected', 'D')).toBe(false);
  expect(Reflect.set(annotations['I:q'] as object, 'note', 'changed')).toBe(false);
  expect(h.engine.dispatch({ type: 'setAnnotations', scope: 'I:q', payload: {} }))
    .toEqual({ ok: false, reason: 'sectionLocked' });
  expect(h.engine.snapshot().attempt).toMatchObject({
    questions: { 1: { selected: 'B' } }, annotations: { 'I:q': { note: 'saved' } }
  });
});

it('T19 accepts an idle checkpoint behind the local clock without granting extra time', () => {
  const h = harness();
  h.start();
  const checkpoint = h.engine.snapshot();
  h.advance(120_000);
  h.send(lock);
  h.clock.advance(-120_000);
  h.send({ type: 'continueHere', snapshot: checkpoint });
  expect(h.engine.getState().readOnly).toBe(false);
  expect(h.attempt().sections.I.remainingSeconds).toBe(5280);
  expect(h.attempt().lastObservedNow).toBe(h.clock.now() + 120_000);
  expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
});
