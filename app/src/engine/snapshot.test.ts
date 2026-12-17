import { expect, it } from 'vitest';
import { full, harness } from '../testing/session-support';
import { FakeClock, sessionFixtures } from '../testing/session-fixtures';
import { createEngine, type Snapshot } from './index';

const fixtures = sessionFixtures(full.pack);
it.each(Object.entries(fixtures))('T16 restores the %s fixture exactly through plain JSON', (name, fixture) => {
  const { engine, attempt, phase } = harness(full.pack, new FakeClock(fixture.attempt!.lastObservedNow));
  expect(engine.restore(JSON.parse(JSON.stringify(fixture)))).toEqual({ ok: true });
  expect(engine.snapshot()).toEqual(fixture);
  expect(phase().kind).toEqual({
    fresh: 'sectionIntro', sectionI: 'question', onBreak: 'break', sectionII: 'question', finished: 'finished'
  }[name]);
  if (name !== 'fresh') {
    expect(attempt().questions[1]).toEqual({ selected: 'A', eliminated: ['D'], marked: true });
    expect(Object.values(attempt().annotations)).toHaveLength(1);
    expect(attempt().sections.I.index).toBe(30);
  }
  if (name === 'sectionII' || name === 'finished') {
    expect(attempt().sections.II.index).toBe(1);
    expect(attempt().responses.B.paragraphs).toHaveLength(75);
  }
});

it.each(['home', 'setup', 'review', 'unscheduledBreak'])('T16 round trips %s without firing a start action', kind => {
  const h = harness();
  if (kind === 'setup') h.send({ type: 'openSetup', examId: full.pack.exam });
  if (kind === 'review' || kind === 'unscheduledBreak') {
    h.start('II');
    h.send({ type: 'openReview' });
    if (kind === 'unscheduledBreak') h.send({ type: 'startUnscheduledBreak', confirmed: true });
  }
  const other = createEngine(h.deps);
  const events: unknown[] = [];
  other.on('phaseChanged', event => events.push(event));
  expect(other.restore(h.engine.snapshot())).toEqual({ ok: true });
  expect(other.getState()).toEqual(h.engine.getState());
  expect(events).toEqual([{ type: 'phaseChanged', cause: 'restore', from: { kind: 'home' }, to: h.phase() }]);
});

it('T16 detaches snapshots on input and output, and catches up before the first edit', () => {
  const h = harness();
  h.start();
  h.send({ type: 'next' });
  h.advance(12_345);
  const snapshot = h.engine.snapshot();
  const other = createEngine(h.deps);
  h.clock.advance(1_099);
  expect(other.restore(snapshot)).toEqual({ ok: true });
  snapshot.attempt!.questions[1].eliminated.push('B');
  expect(h.attempt().questions[1].eliminated).toEqual([]);
  expect(other.getState().attempt!.questions[1].eliminated).toEqual([]);
  expect(other.getState().attempt!.sections.I.remainingSeconds).toEqual(5400 - 13);
  expect(other.getState().phase).toEqual({ kind: 'question', section: 'I', index: 1 });
});

const corruptions: [string, (snapshot: Snapshot) => void][] = [
  ['version', s => { Object.assign(s, { version: 2 }); }],
  ['answers injected', s => { Object.assign(s.attempt!, { answers: {} }); }],
  ['exam unavailable', s => { s.attempt!.examId = 'unknown'; }],
  ['exam hash', s => { s.attempt!.examHash = 'wrong'; }],
  ['unknown phase', s => { Object.assign(s.phase, { kind: 'invalid' }); }],
  ['wrong section', s => { Object.assign(s.phase, { section: 'II' }); }],
  ['incorrect position', s => { s.attempt!.sections.I.index++; }],
  ['missing question', s => { delete s.attempt!.questions[10]; }],
  ['contradictory choice', s => { s.attempt!.questions[1].eliminated.push('A'); }],
  ['missing response', s => { delete s.attempt!.responses.A; }],
  ['bad response', s => { s.attempt!.responses.A.paragraphs = []; }],
  ['invalid annotation', s => { s.attempt!.annotations['I:draft'] = new Map(); }],
  ['inactive timer', s => { s.attempt!.sections.I.timer = { mode: 'untimed' }; }],
  ['extra seconds', s => { s.attempt!.sections.I.remainingSeconds!++; }],
  ['invalid clock', s => { s.attempt!.lastObservedNow = NaN; }],
  ['invalid break', s => { s.attempt!.break.ended = true; }],
  ['bad preferences', s => { s.attempt!.prefs.dividerRatio = 1; }]
];
it.each(corruptions)('T16 rejects a corrupt %s without replacing state', (_, corrupt) => {
  const { engine } = harness();
  const snapshot = structuredClone(fixtures.sectionI);
  corrupt(snapshot);
  const state = engine.getState();
  expect(engine.restore(snapshot)).toEqual({ ok: false, reason: 'invalidPayload' });
  expect(engine.getState()).toBe(state);
});

it('T16 refuses malformed records without throwing', () => {
  const { engine } = harness();
  for (const value of [null, {}, [], 0, '', { version: 1, phase: null, attempt: null }]) {
    expect(engine.restore(value)).toEqual({ ok: false, reason: 'invalidPayload' });
  }
});
