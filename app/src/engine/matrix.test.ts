import { expect, it } from 'vitest';
import { practice, response } from '../testing/session-fixtures';
import { full, harness } from '../testing/session-support';
import { createEngine, type Command } from './index';

type Name = Command['type'];
const commands = {
  openSetup: { type: 'openSetup', examId: full.pack.exam },
  cancelSetup: { type: 'cancelSetup' },
  startAttempt: { type: 'startAttempt', studentName: 'Jules', options: practice },
  beginSection: { type: 'beginSection' },
  next: { type: 'next' }, back: { type: 'back' },
  goToQuestion: { type: 'goToQuestion', index: 2 },
  openReview: { type: 'openReview' },
  endSection: { type: 'endSection', confirmed: true },
  selectOption: { type: 'selectOption', question: 2, option: 'B' },
  clearOption: { type: 'clearOption', question: 2 },
  setMarked: { type: 'setMarked', question: 2, marked: true },
  setEliminated: { type: 'setEliminated', question: 2, option: 'B', eliminated: true },
  setAnnotations: { type: 'setAnnotations', scope: 'I:2', payload: [{ note: 'check' }] },
  setResponse: { type: 'setResponse', part: 'B', doc: response('answer') },
  setTimerHidden: { type: 'setTimerHidden', hidden: true },
  dismissFiveMinuteNotice: { type: 'dismissFiveMinuteNotice' },
  setPref: { type: 'setPref', key: 'lineReader', value: true },
  startUnscheduledBreak: { type: 'startUnscheduledBreak', confirmed: true },
  endUnscheduledBreak: { type: 'endUnscheduledBreak' },
  skipBreak: { type: 'skipBreak' },
  resumeAfterBreak: { type: 'resumeAfterBreak' },
  exitToHome: { type: 'exitToHome', confirmed: true },
  openResults: { type: 'openResults', answers: full.answers },
  scoreCriterion: { type: 'scoreCriterion', criterion: 'A.a-r1', value: 0 },
  tick: { type: 'tick' },
  setReadOnly: { type: 'setReadOnly', readOnly: true },
  continueHere: { type: 'continueHere', snapshot: { version: 1, phase: { kind: 'home' }, attempt: null } }
} satisfies { [K in Name]: Extract<Command, { type: K }> };

const header: Name[] = ['back', 'goToQuestion', 'setTimerHidden', 'setPref', 'startUnscheduledBreak', 'exitToHome'];
const work: Name[] = [...header, 'next', 'openReview', 'setAnnotations'];
const replay: Name[] = ['skipBreak', 'resumeAfterBreak'];
const allowed = {
  home: ['openSetup'], setup: ['cancelSetup', 'startAttempt'], intro: ['beginSection', 'exitToHome'],
  questionI: [...work, 'selectOption', 'clearOption', 'setEliminated', 'setMarked'],
  reviewI: [...header, 'endSection'], pausedI: ['endUnscheduledBreak'],
  break: ['skipBreak'], ended: replay,
  questionII: [...work, 'setResponse', ...replay],
  reviewII: [...header, 'endSection', ...replay], pausedII: ['endUnscheduledBreak', ...replay],
  finished: ['openResults', 'exitToHome', ...replay], results: ['scoreCriterion', 'exitToHome', ...replay]
} satisfies Record<string, Name[]>;
type Start = keyof typeof allowed;

function prepare(start: Start) {
  const h = harness();
  if (start === 'setup') h.send(commands.openSetup);
  else if (start === 'intro') h.setup();
  else if (start === 'break' || start === 'ended') {
    h.start();
    h.end();
    if (start === 'ended') h.advance(600_000);
  } else if (start === 'finished' || start === 'results') {
    h.start('II');
    h.end();
    if (start === 'results') h.send(commands.openResults);
  } else if (start !== 'home') {
    h.start(start.endsWith('II') ? 'II' : 'I');
    h.send(commands.next);
    if (start.startsWith('review')) h.send(commands.openReview);
    if (start.startsWith('paused')) h.send(commands.startUnscheduledBreak);
  }
  return h;
}

// Exercise the public API from every writable screen, including inapplicable
// commands. The clock stays fixed so a refusal must preserve identity.
it.each(Object.keys(allowed) as Start[])('G01 checks every command from %s', start => {
  const permitted = new Set<Name>([...allowed[start], 'tick']);
  if (start !== 'home' && start !== 'setup') permitted.add('setReadOnly');
  for (const command of Object.values(commands)) {
    const h = prepare(start);
    const before = h.engine.getState();
    h.track('commandRejected');
    const result = h.engine.dispatch(command.type === 'setAnnotations' && start === 'questionII'
      ? { ...command, scope: 'II:B' } : command);
    expect(result.ok, command.type).toBe(permitted.has(command.type));
    if (!result.ok) {
      expect(h.engine.getState()).toBe(before);
      expect(h.events).toEqual([{ type: 'commandRejected', command: command.type, reason: result.reason }]);
    } else expect(h.events).toEqual([]);
    if (before.attempt?.sections.I.status === 'ended') expect(h.attempt().sections.I.status).toBe('ended');
    expect(createEngine(h.deps).restore(h.engine.snapshot()), command.type).toEqual({ ok: true });
  }
});
