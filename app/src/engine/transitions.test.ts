import { describe, expect, it, vi } from 'vitest';
import { full, harness } from '../testing/session-support';
import { FakeClock, practice, response } from '../testing/session-fixtures';
import { choiceCommand, createEngine, isAnswered, type Command, type Engine, type RejectReason,
  type ResponseDoc, type SectionId } from './index';

const sections: SectionId[] = ['I', 'II'];
const confirmed = { type: 'endSection', confirmed: true } as const;
const pause = { type: 'startUnscheduledBreak', confirmed: true } as const;
const resume = { type: 'endUnscheduledBreak' } as const;
const exit = { type: 'exitToHome', confirmed: true } as const;
const select = { type: 'selectOption', question: 1, option: 'A' } as const;
const edit = { type: 'setResponse', part: 'B', doc: response('answer') } as const;
const open = { type: 'openSetup', examId: full.pack.exam } as const;
const start = { type: 'startAttempt', studentName: 'Robin', options: practice } as const;
const results = { type: 'openResults', answers: full.answers } as const;
const score = { type: 'scoreCriterion', criterion: 'A.a-r1', value: 1 } as const;
const strike = { type: 'setEliminated', question: 1, option: 'A', eliminated: true } as const;
const mark = { type: 'setMarked', question: 1, marked: true } as const;
const annotations = { type: 'setAnnotations', scope: 'I:prompt', payload: [{ start: 3 }] } as const;
const pref = { type: 'setPref', key: 'eliminatorMode', value: true } as const;
const hidden = { type: 'setTimerHidden', hidden: true } as const;
const dismiss = { type: 'dismissFiveMinuteNotice' } as const;
const skip = { type: 'skipBreak' } as const;
const after = { type: 'resumeAfterBreak' } as const;

// Refusals at a fixed clock cannot silently publish a partial edit.
function refuse(engine: Engine, command: Command, reason: RejectReason = 'wrongPhase') {
  const state = engine.getState();
  const rejected = vi.fn();
  const off = engine.on('commandRejected', rejected);
  expect(engine.dispatch(command)).toEqual({ ok: false, reason });
  expect(rejected).toHaveBeenCalledExactlyOnceWith({ type: 'commandRejected', command: command.type, reason });
  expect(engine.getState()).toBe(state);
  off();
}

it('T01 T02 opens and cancels setup, with an unsubscribable store and event stream', () => {
  const { engine, phase, send, track, events } = harness();
  const changed = vi.fn();
  const off = engine.subscribe(changed);
  const [stop] = track('phaseChanged');
  expect(phase()).toEqual({ kind: 'home' });
  refuse(engine, { ...open, examId: 'absent' }, 'invalidPayload');
  send(open);
  expect(phase()).toEqual({ kind: 'setup', examId: full.pack.exam });
  expect(changed).toHaveBeenCalledTimes(1);
  off(); stop();
  refuse(engine, open);
  send({ type: 'cancelSetup' });
  expect(phase()).toEqual({ kind: 'home' });
  expect(changed).toHaveBeenCalledTimes(1);
  expect(events).toEqual([{ type: 'phaseChanged', from: { kind: 'home' },
    to: { kind: 'setup', examId: full.pack.exam }, cause: 'command' }]);
});

it('T03 T05 starts a fresh attempt and starts its clock only on Begin Section', () => {
  const { setup, phase, engine, attempt, send, advance, clock } = harness();
  setup();
  expect(phase()).toEqual({ kind: 'sectionIntro', section: 'I' });
  refuse(engine, start);
  refuse(engine, { type: 'cancelSetup' });
  refuse(engine, { type: 'exitToHome' }, 'needsConfirmation');
  advance(7_000_000);
  expect(attempt().sections.I.remainingSeconds).toBe(5400);
  send({ type: 'beginSection' });
  expect(phase()).toEqual({ kind: 'question', section: 'I', index: 0 });
  expect(attempt().sections.I.timer).toEqual({ mode: 'deadline', deadline: clock.now() + 5_400_000 });
  refuse(engine, { type: 'beginSection' });
  expect(Object.keys(attempt().responses)).toEqual(['A', 'B', 'C', 'D', 'E']);
  expect(attempt().questions[1]).toEqual({ selected: null, marked: false, eliminated: [] });
  expect(attempt().prefs).toEqual({ eliminatorMode: false, lineReader: false, dividerRatio: null });
});

it('T03 G02 checks name, package availability, and practice settings before creating an id', () => {
  let available = true;
  const newId = vi.fn(() => 'id');
  const engine = createEngine({ clock: new FakeClock(), newId, getQuestions: () => available ? full.pack : undefined });
  engine.dispatch(open);
  refuse(engine, { ...start, studentName: '  ' }, 'invalidPayload');
  for (const breakMinutes of [-1, 1.2, 61, NaN]) {
    refuse(engine, { ...start, options: { ...practice, breakMinutes } }, 'invalidPayload');
  }
  refuse(engine, { ...start, options: { ...practice, timing: 'extended', extendedMinutes: { I: 90, II: 0 } } }, 'invalidPayload');
  available = false;
  refuse(engine, start, 'invalidPayload');
  expect(newId).not.toHaveBeenCalled();
});

const outside: Command[] = [
  { type: 'cancelSetup' }, start, { type: 'beginSection' }, { type: 'next' }, { type: 'back' },
  { type: 'goToQuestion', index: 1 }, { type: 'openReview' }, confirmed, pause, resume, exit,
  select, { type: 'clearOption', question: 1 }, strike, mark, annotations, edit, pref, hidden,
  dismiss, skip, after, results, score, { type: 'setReadOnly', readOnly: true },
  { type: 'continueHere', snapshot: { version: 1, phase: { kind: 'home' }, attempt: null } }
];
it.each(outside)('refuses $type without a sitting at home', command => {
  refuse(harness().engine, command);
});

describe.each(sections)('Section %s', section => {
  const last = section === 'I' ? 59 : 4;
  it('T06 T07 T08 T09 G03 navigates questions, review, the last item and direct jumps', () => {
    const { start, engine, send, phase, attempt, track, events } = harness();
    start(section);
    track('positionChanged');
    const timer = attempt().sections[section].timer;
    refuse(engine, { type: 'back' }, 'outOfRange');
    for (const index of [-1, 0.5, last + 1]) refuse(engine, { type: 'goToQuestion', index }, 'outOfRange');
    send({ type: 'next' });
    expect(phase()).toEqual({ kind: 'question', section, index: 1 });
    send({ type: 'back' });
    send({ type: 'openReview' });
    expect(phase()).toEqual({ kind: 'review', section });
    for (const cmd of [{ type: 'next' }, { type: 'openReview' }, select, edit, annotations] as const) {
      refuse(engine, cmd, cmd === select && section === 'II' ? 'sectionLocked' : 'wrongPhase');
    }
    send({ type: 'back' });
    expect(phase()).toEqual({ kind: 'question', section, index: last });
    send({ type: 'next' });
    expect(phase()).toEqual({ kind: 'review', section });
    send({ type: 'goToQuestion', index: 2 });
    expect(attempt().sections[section]).toMatchObject({ index: 2, timer });
    expect(events).toEqual([1, 0, last, 2].map(index => ({ type: 'positionChanged', section, index })));
  });

  it('T10 G04 requires review and explicit confirmation, then locks the section', () => {
    const h = harness();
    h.start(section);
    refuse(h.engine, confirmed);
    h.send({ type: 'openReview' });
    refuse(h.engine, { ...confirmed, confirmed: false }, 'needsConfirmation');
    h.send(confirmed);
    expect(h.attempt().sections[section]).toMatchObject({ status: 'ended', endedBy: 'student' });
    expect(h.phase().kind).toBe(section === 'I' ? 'break' : 'finished');
    for (const command of [confirmed, pause, exit, select, edit, { type: 'back' }] as const) {
      if (command === exit && section === 'II') continue;
      refuse(h.engine, command);
    }
  });

  it('T10 G05 enforces strict timing but allows confirmed untimed endings', () => {
    const timed = harness();
    timed.start(section, { ...practice, allowEarlyEnd: false });
    timed.send({ type: 'openReview' });
    refuse(timed.engine, confirmed, 'notAllowedByOptions');
    const free = harness();
    free.start(section, { ...practice, timing: 'untimed', allowEarlyEnd: false });
    free.advance(100_000_000);
    expect(free.attempt().sections[section].remainingSeconds).toBeNull();
    refuse(free.engine, hidden, 'notAllowedByOptions');
    free.end();
    expect(free.phase().kind).toBe(section === 'I' ? 'break' : 'finished');
  });

  it.each(['question', 'review'])('T11 T12 G04 takes an unscheduled break from %s and returns', kind => {
    const h = harness();
    h.start(section);
    h.send({ type: 'next' });
    if (kind === 'review') h.send({ type: 'openReview' });
    const from = h.phase();
    const timer = h.attempt().sections[section].timer;
    refuse(h.engine, { ...pause, confirmed: false }, 'needsConfirmation');
    h.send(pause);
    expect(h.phase()).toEqual({ kind: 'unscheduledBreak', section, returnTo: kind });
    for (const command of [pause, hidden, select, edit, confirmed, exit, { type: 'next' }] as const) refuse(h.engine, command);
    h.advance(2000);
    h.send(resume);
    expect(h.phase()).toEqual(from);
    expect(h.attempt().sections[section]).toMatchObject({ index: 1, timer });
    refuse(h.engine, resume);
  });

  it.each(['question', 'review'])('T13 G04 exits %s after confirmation and resumes the last working position', kind => {
    const h = harness();
    h.start(section);
    h.send({ type: 'next' });
    h.send(hidden);
    const destination = h.phase();
    if (kind === 'review') h.send({ type: 'openReview' });
    const before = h.attempt().sections[section];
    refuse(h.engine, { type: 'exitToHome' }, 'needsConfirmation');
    h.send(exit);
    expect(h.phase()).toEqual({ kind: 'home' });
    h.advance(59_999);
    expect(h.engine.restore(h.engine.snapshot())).toEqual({ ok: true });
    expect(h.phase()).toEqual(destination);
    expect(h.attempt().sections[section]).toMatchObject({
      timerHidden: true, timer: before.timer, remainingSeconds: before.remainingSeconds! - 59
    });
  });
});

it('T14 T15 G06 skips immediately or waits for zero, with no Section II intro', () => {
  for (const wait of [false, true]) {
    const h = harness();
    h.start();
    refuse(h.engine, skip);
    h.end();
    refuse(h.engine, after);
    if (wait) h.advance(600_000);
    h.send(wait ? after : skip);
    expect(h.phase()).toEqual({ kind: 'question', section: 'II', index: 0 });
    expect(h.attempt().break.skipped).toBe(!wait);
    expect(h.attempt().sections.II.remainingSeconds).toBe(3600);
  }
});

it('T16 T17 opens results only after finish and returns home with a finished record', () => {
  for (const show of [false, true]) {
    const h = harness();
    h.start('II');
    refuse(h.engine, results);
    h.end();
    refuse(h.engine, score);
    if (show) {
      refuse(h.engine, { ...results, answers: { ...full.answers, keys: [] } } as unknown as Command, 'invalidPayload');
      h.send(results);
      expect(h.phase().kind).toBe('results');
      refuse(h.engine, results);
      refuse(h.engine, edit);
      h.send(score);
    }
    h.send({ type: 'exitToHome' });
    expect(h.phase().kind).toBe('home');
    const snapshot = h.engine.snapshot();
    expect(snapshot.phase.kind).toBe('finished');
    expect(h.engine.restore(snapshot)).toEqual({ ok: true });
    h.send(results);
    expect(h.attempt().results!.criteria[score.criterion]).toBe(show ? 1 : null);
  }
});

it('E01 E02 E03 keeps choices exclusive and translates an activation of the selected choice to clear', () => {
  const h = harness();
  h.start();
  h.track('answerChanged', 'markChanged', 'eliminationChanged');
  const first = h.engine.getState();
  h.send(select);
  h.send(select);
  h.send(mark);
  h.send({ ...strike, option: 'B' });
  expect(h.attempt().questions[1]).toEqual({ selected: 'A', eliminated: ['B'], marked: true });
  h.send(strike);
  expect(h.attempt().questions[1].selected).toBeNull();
  for (const option of ['A', 'B', 'C', 'D'] as const) h.send({ ...strike, option });
  expect(h.attempt().questions[1].eliminated.length).toBe(4);
  h.send(select);
  h.send({ ...strike, option: 'B', eliminated: false });
  expect(h.attempt().questions[1]).toEqual({ selected: 'A', eliminated: ['C', 'D'], marked: true });
  h.send(choiceCommand(h.attempt(), 1, 'B'));
  expect(h.attempt().questions[1].selected).toBe('B');
  h.send(choiceCommand(h.attempt(), 1, 'B'));
  expect(h.attempt().questions[1].selected).toBeNull();
  expect(first.attempt!.questions[1].selected).toBeNull();
  expect(Object.isFrozen(h.attempt().questions[1].eliminated)).toBe(true);
  expect(h.events.filter(e => e.type === 'answerChanged')).toHaveLength(5);
  expect(h.events.filter(e => e.type === 'eliminationChanged')).toHaveLength(6);
  expect(h.events.filter(e => e.type === 'markChanged')).toHaveLength(1);
  refuse(h.engine, { ...select, question: 61 }, 'outOfRange');
  refuse(h.engine, { ...select, option: 'E' } as unknown as Command, 'invalidPayload');
  refuse(h.engine, { ...mark, marked: 1 } as unknown as Command, 'invalidPayload');
  refuse(h.engine, { ...strike, eliminated: null } as unknown as Command, 'invalidPayload');
  refuse(h.engine, edit);
});

it('E04 E05 G09 stores isolated scoped annotations and keeps only line reader across sections', () => {
  const h = harness();
  h.start();
  h.track('annotationsChanged', 'prefChanged');
  const payload = [{ note: 'First' }];
  h.send({ ...annotations, payload });
  payload[0].note = 'Later';
  refuse(h.engine, { ...annotations, scope: 'I:' }, 'invalidPayload');
  refuse(h.engine, { ...annotations, payload: { bad: NaN } }, 'invalidPayload');
  refuse(h.engine, { ...annotations, scope: 'II:source' }, 'sectionLocked');
  refuse(h.engine, { ...pref, value: 1 }, 'invalidPayload');
  refuse(h.engine, { ...pref, key: 'dividerRatio', value: 0.71 }, 'invalidPayload');
  h.send({ ...pref, key: 'dividerRatio', value: 0.3 });
  h.send({ ...pref, key: 'lineReader' });
  h.send(pref);
  h.send({ type: 'next' });
  expect(h.attempt().prefs.eliminatorMode).toBe(true);
  h.end();
  h.send(skip);
  expect(h.attempt().prefs).toEqual({ eliminatorMode: false, dividerRatio: null, lineReader: true });
  expect(h.attempt().annotations[annotations.scope]).toEqual([{ note: 'First' }]);
  for (const command of [pref, annotations, select, mark, strike]) refuse(h.engine, command, 'sectionLocked');
  h.send({ ...annotations, scope: 'II:source' });
  expect(h.events.filter(e => e.type === 'annotationsChanged')).toHaveLength(2);
  expect(h.events.filter(e => e.type === 'prefChanged')).toHaveLength(5);
});

it('E06 G10 isolates response trees and enforces the character limit and mark grammar', () => {
  const h = harness();
  h.start('II');
  h.track('responseChanged');
  const doc = response('x'.repeat(20_000));
  h.send({ ...edit, doc });
  doc.paragraphs[0].runs[0].text = 'changed';
  expect(h.attempt().responses.B.paragraphs[0].runs[0].text).toHaveLength(20_000);
  expect(isAnswered(h.attempt().responses.B)).toBe(true);
  expect(isAnswered(response(' \n\t'))).toBe(false);
  refuse(h.engine, { ...edit, part: 'B.i' }, 'outOfRange');
  const bad: ResponseDoc[] = [
    response('x'.repeat(20_001)), { v: 1, paragraphs: [] },
    { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'y', marks: ['subscript', 'superscript'] }] }] },
    { v: 1, paragraphs: [{ indent: -1, runs: [] }] }
  ];
  for (const invalid of bad) refuse(h.engine, { ...edit, doc: invalid }, 'invalidPayload');
  expect(h.events).toEqual([{ type: 'responseChanged', part: 'B' }]);
});

it('T18 T19 G15 G16 makes a superseded window inert until the latest matching snapshot is accepted', () => {
  const h = harness();
  h.start();
  const current = h.engine.snapshot();
  const other = createEngine(h.deps);
  other.restore(current);
  other.dispatch(select);
  h.send({ type: 'setReadOnly', readOnly: true });
  for (const command of [...outside.filter(c => c.type !== 'continueHere'), open,
    { type: 'tick' }, { type: 'setReadOnly', readOnly: false }] as const) refuse(h.engine, command, 'readOnly');
  expect(h.engine.restore(current)).toEqual({ ok: false, reason: 'readOnly' });
  current.attempt!.id = 'different';
  refuse(h.engine, { type: 'continueHere', snapshot: current }, 'invalidPayload');
  h.send({ type: 'continueHere', snapshot: other.snapshot() });
  expect(h.engine.getState().readOnly).toBe(false);
  expect(h.attempt().questions[1].selected).toBe('A');
  refuse(h.engine, { type: 'continueHere', snapshot: current });
});

it('T20 refuses stale restores and takeovers that would reopen I after II started', () => {
  const h = harness();
  h.start();
  const stale = h.engine.snapshot();
  h.end(); h.send(skip);
  expect(h.engine.restore(stale)).toEqual({ ok: false, reason: 'wrongPhase' });
  h.send({ type: 'setReadOnly', readOnly: true });
  refuse(h.engine, { type: 'continueHere', snapshot: stale }, 'sectionLocked');
  h.send({ type: 'continueHere', snapshot: h.engine.snapshot() });
  h.send(exit);
  expect(h.engine.restore(stale)).toEqual({ ok: false, reason: 'sectionLocked' });
});

it('T04 exits the untimed intro only with confirmation and resumes before the first start', () => {
  const h = harness();
  h.setup();
  refuse(h.engine, { type: 'exitToHome' }, 'needsConfirmation');
  h.send(exit);
  expect(h.phase().kind).toBe('home');
  h.clock.advance(12_000_000);
  expect(h.engine.restore(h.engine.snapshot())).toEqual({ ok: true });
  expect(h.phase()).toEqual({ kind: 'sectionIntro', section: 'I' });
  h.send({ type: 'beginSection' });
  expect(h.attempt().sections.I.remainingSeconds).toBe(5400);
});

it.each([
  { type: 'selectOption', question: 1 },
  { type: 'setEliminated', question: 1, eliminated: true },
  { type: 'selectOption', question: 1, option: null },
  { type: 'setEliminated', question: 1, option: ['A'], eliminated: true },
  { type: 'setMarked', question: 1 },
  { type: 'setTimerHidden' },
  { type: 'setPref', key: '__proto__', value: true },
  { type: 'setAnnotations', scope: '__proto__', payload: { note: 1 } },
  { type: 'setAnnotations', scope: 'I:prompt', payload: Array(2) },
  { type: 'setAnnotations', scope: 'I:prompt' },
  { type: 'setReadOnly', readOnly: 'true' }
])('G07 rejects incomplete or malformed $type without poisoning the snapshot', data => {
  const h = harness();
  h.start();
  refuse(h.engine, data as unknown as Command, 'invalidPayload');
  expect(createEngine(h.deps).restore(JSON.parse(JSON.stringify(h.engine.snapshot())))).toEqual({ ok: true });
});

it('G19 rejects non-command values exactly once without throwing', () => {
  const h = harness();
  h.start();
  h.track('commandRejected');
  for (const command of [null, undefined, [], {}, { type: { toString: 1 } }]) {
    const before = h.engine.getState();
    expect(h.engine.dispatch(command as unknown as Command)).toEqual({ ok: false, reason: 'invalidPayload' });
    expect(h.engine.getState()).toBe(before);
  }
  expect(h.events).toEqual(Array(5).fill({ type: 'commandRejected', command: 'unknown', reason: 'invalidPayload' }));
});

it('E01 edits by valid question number within I without moving the reading position', () => {
  const h = harness();
  h.start();
  h.send({ ...select, question: 5 });
  expect(h.attempt().questions[5].selected).toBe('A');
  expect(h.phase()).toMatchObject({ index: 0 });
  refuse(h.engine, { ...select, question: 0 }, 'outOfRange');
});

it('E04 qualifies opaque annotation ids by section without overwriting a locked note', () => {
  const h = harness();
  h.start();
  h.track('annotationsChanged');
  h.send({ type: 'setAnnotations', scope: 'source:1', payload: { note: 'first' } });
  h.end();
  h.send(skip);
  h.send({ type: 'setAnnotations', scope: 'source:1', payload: { note: 'second' } });
  expect(h.events).toEqual([
    { type: 'annotationsChanged', scope: 'I:source:1' },
    { type: 'annotationsChanged', scope: 'II:source:1' }
  ]);
  const other = createEngine(h.deps);
  expect(other.restore(h.engine.snapshot())).toEqual({ ok: true });
  expect(other.getState().attempt!.annotations).toEqual({
    'I:source:1': { note: 'first' }, 'II:source:1': { note: 'second' }
  });
});
