import { expect, it } from 'vitest';
import { full, harness } from '../testing/session-support';
import { FakeClock, sessionFixtures } from '../testing/session-fixtures';
import { createEngine, type Snapshot } from './index';

const fixtures = sessionFixtures(full.pack);
it.each(Object.entries(fixtures))('T20 restores the %s fixture exactly through plain JSON', (name, fixture) => {
  const { engine, attempt, phase } = harness(full.pack, new FakeClock(fixture.attempt!.lastObservedNow));
  expect(engine.restore(JSON.parse(JSON.stringify(fixture)))).toEqual({ ok: true });
  expect(engine.snapshot()).toEqual(fixture);
  expect(phase().kind).toEqual({
    fresh: 'sectionIntro', sectionI: 'question', onBreak: 'break', sectionII: 'question', finished: 'finished'
  }[name]);
  if (name !== 'fresh') {
    expect(attempt().questions[1]).toEqual({ selected: 'A', eliminated: ['D'], marked: true });
    expect(Object.values(attempt().annotations)).toHaveLength(1);
    expect(attempt().sections.I.index).toBe(name === 'sectionI' ? 30 : 59);
    expect(Object.values(attempt().questions).filter(q => q.selected)).toHaveLength(name === 'sectionI' ? 24 : 48);
  }
  if (name === 'onBreak') expect(attempt().break.remainingSeconds).toBe(420);
  if (name === 'finished') expect(attempt().sections.II.endedBy).toBe('timeUp');
  if (name === 'sectionII' || name === 'finished') {
    expect(attempt().sections.II.index).toBe(1);
    expect(attempt().responses.B.paragraphs).toHaveLength(75);
  }
});

it.each(['home', 'setup', 'review', 'unscheduledBreak'])('T20 round trips %s without firing a start action', kind => {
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

it('T20 detaches snapshots on input and output, and catches up before the first edit', () => {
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
it.each(corruptions)('T20 rejects a corrupt %s without replacing state', (_, corrupt) => {
  const { engine } = harness();
  const snapshot = structuredClone(fixtures.sectionI);
  corrupt(snapshot);
  const state = engine.getState();
  expect(engine.restore(snapshot)).toEqual({ ok: false, reason: 'invalidPayload' });
  expect(engine.getState()).toBe(state);
});

it('T20 refuses malformed records without throwing', () => {
  const { engine } = harness();
  for (const value of [null, {}, [], 0, '', { version: 1, phase: null, attempt: null }]) {
    expect(engine.restore(value)).toEqual({ ok: false, reason: 'invalidPayload' });
  }
});

const inconsistent: [keyof typeof fixtures, string, (s: Snapshot) => void][] = [
  ['fresh', 'answer before I', s => { s.attempt!.questions[1].selected = 'B'; }],
  ['fresh', 'annotation before I', s => { s.attempt!.annotations['I:prompt'] = []; }],
  ['fresh', 'shortened initial timer', s => { s.attempt!.sections.I.timer = { mode: 'frozen', remainingMs: 5_399_999 }; }],
  ['sectionI', 'response before II', s => { s.attempt!.responses.A.paragraphs[0].runs.push({ text: 'x', marks: [] }); }],
  ['sectionI', 'annotation before II', s => { s.attempt!.annotations['II:source'] = []; }],
  ['sectionI', 'early break deadline', s => { s.attempt!.break.deadline = 10; }],
  ['sectionI', 'object version', s => { Object.assign(s, { version: { toString: 1 } }); }],
  ['sectionI', 'hidden warning', s => {
    s.attempt!.sections.I.fiveMinuteReached = true;
    s.attempt!.sections.I.timerHidden = true;
  }],
  ['onBreak', 'strict early end', s => { s.attempt!.options.allowEarlyEnd = false; }],
  ['onBreak', 'early decision', s => { s.attempt!.decisions['A.rule'] = 1; }],
  ['sectionII', 'incorrect break remainder at skip', s => { s.attempt!.break.remainingSeconds!--; }],
  ['finished', 'unknown decision part', s => { s.attempt!.decisions['Z.rule'] = 1; }],
  ['finished', 'injected derived results', s => { Object.assign(s.attempt!, { results: { byUnit: { fake: {} } } }); }]
];
it.each(inconsistent)('G18 rejects %s with %s', (name, _, mutate) => {
  const record = structuredClone(fixtures[name]);
  mutate(record);
  expect(harness().engine.restore(record)).toEqual({ ok: false, reason: 'invalidPayload' });
});

it('G18 rejects a timeout break moved seven minutes later despite consistent remaining seconds', () => {
  const h = harness();
  h.start();
  h.advance(5_400_000 + 480_000);
  const record = h.engine.snapshot();
  record.attempt!.break.deadline! += 420_000;
  record.attempt!.break.remainingSeconds! += 420;
  expect(harness().engine.restore(record)).toEqual({ ok: false, reason: 'invalidPayload' });
});

it('C03 preserves fractional milliseconds in a timer and a JSON reload', () => {
  const h = harness(full.pack, new FakeClock(1_900_000_000_000.125));
  h.start();
  h.advance(5_099_999.75);
  const other = createEngine(h.deps);
  expect(other.restore(JSON.parse(JSON.stringify(h.engine.snapshot())))).toEqual({ ok: true });
  expect(other.getState().attempt!.sections.I.remainingSeconds).toBe(301);
  h.clock.advance(0.25);
  other.dispatch({ type: 'tick' });
  expect(other.getState().attempt!.sections.I.remainingSeconds).toBe(300);
});

it.each(['deadline', 'frozen', 'finished'])('G18 rejects impossible Section II chronology with freezes and %s', mode => {
  const h = harness();
  h.start('II', { timing: 'standard', clockOnExit: 'freezes', allowEarlyEnd: false, breakMinutes: 10 });
  if (mode === 'frozen') h.send({ type: 'exitToHome', confirmed: true });
  const s = h.engine.snapshot();
  expect(createEngine(h.deps).restore(s)).toEqual({ ok: true });
  const section = s.attempt!.sections.II;
  if (mode === 'finished') {
    s.phase = { kind: 'finished' };
    Object.assign(section, { status: 'ended', endedBy: 'timeUp', remainingSeconds: 0,
      timer: { mode: 'deadline', deadline: h.clock.now() - 5_400_000 } });
  } else {
    section.remainingSeconds = 300;
    section.fiveMinuteReached = true;
    section.timer = mode === 'frozen' ? { mode: 'frozen', remainingMs: 300_000 }
      : { mode: 'deadline', deadline: h.clock.now() + 300_000 };
  }
  expect(createEngine(h.deps).restore(s)).toEqual({ ok: false, reason: 'invalidPayload' });
});

it('G18 bounds clock arithmetic while accepting fractional timestamps', () => {
  const h = harness();
  h.clock.advance(0.25);
  h.setup();
  const s = h.engine.snapshot();
  expect(createEngine(h.deps).restore(s)).toEqual({ ok: true });
  s.attempt!.lastObservedNow = 1e24;
  expect(createEngine(h.deps).restore(s)).toEqual({ ok: false, reason: 'invalidPayload' });
  h.clock.time = 1e24;
  expect(h.engine.dispatch({ type: 'beginSection' })).toEqual({ ok: false, reason: 'invalidPayload' });
});

it.each([[2 ** 52, 1], [1_900_000_000_000, 0.000244140625]])(
  'G18 keeps the final clock step at %d when break time is zero', (epoch, step) => {
    const h = harness(full.pack, new FakeClock(epoch));
    h.start('II', { timing: 'standard', clockOnExit: 'freezes', allowEarlyEnd: false, breakMinutes: 0 });
    h.advance(full.pack.section2.minutes * 60_000 - step);
    const s = h.engine.snapshot();
    expect(s.attempt!.sections.II.remainingSeconds).toBe(1);
    expect(createEngine(h.deps).restore(s)).toEqual({ ok: true });
    s.phase = { kind: 'finished' };
    Object.assign(s.attempt!.sections.II, { status: 'ended', endedBy: 'timeUp', remainingSeconds: 0,
      timer: { mode: 'deadline', deadline: h.clock.now() } });
    expect(createEngine(h.deps).restore(s)).toEqual({ ok: false, reason: 'invalidPayload' });
    h.advance(step);
    expect(h.phase().kind).toBe('finished');
    expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
  }
);

for (const clockOnExit of ['runs', 'freezes'] as const) {
  it.each([1, 10])('G18 restores a fractional skip with %d break minutes when the clock ' + clockOnExit, breakMinutes => {
    for (const delay of [0, 5000, 5000.125, 59999.875]) {
      const h = harness(full.pack, new FakeClock(0.013));
      h.start('I', { timing: 'standard', clockOnExit, allowEarlyEnd: true, breakMinutes });
      h.advance(240_000);
      h.end();
      h.advance(delay);
      h.send({ type: 'skipBreak' });
      expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
      h.advance(full.pack.section2.minutes * 60_000);
      expect(h.phase().kind).toBe('finished');
      expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
    }
  });
}

it('G18 accepts the last fractional instant of a break even when adding Section II rounds up', () => {
  const h = harness(full.pack, new FakeClock(0.013));
  h.start();
  h.advance(240_000);
  h.end();
  h.clock.time = 840000.0129999999;
  h.send({ type: 'skipBreak' });
  expect(h.attempt().break.remainingSeconds).toBe(1);
  expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
  h.advance(3_600_001);
  expect(createEngine(h.deps).restore(h.engine.snapshot())).toEqual({ ok: true });
});

it.each([1, 10])('G18 rejects a skipped second that starts after the true skip (%d min)', breakMinutes => {
  const h = harness(full.pack, new FakeClock(2 ** 52));
  h.start('I', { timing: 'standard', clockOnExit: 'runs', allowEarlyEnd: true, breakMinutes });
  h.end();
  h.advance(4999);
  h.send({ type: 'skipBreak' });
  h.advance(3_600_000);
  const s = h.engine.snapshot();
  expect(createEngine(h.deps).restore(s)).toEqual({ ok: true });
  s.attempt!.break.remainingSeconds!--;
  expect(createEngine(h.deps).restore(s)).toEqual({ ok: false, reason: 'invalidPayload' });
});
