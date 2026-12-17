// Snapshot fixtures for UI work and screenshots (B0.5). Each is produced by driving the real
// engine with a fake clock, so it is valid by construction and stays in step with the engine.
// Pair each `snapshot` with its `now`: restoring against a later clock applies the transitions
// that time would have fired, which is the point of the deadline model but not of a screenshot.
import type { ExamQuestions } from '../content/types';
import type { Snapshot } from '../contracts/attempt';
import type { ResponseDoc } from '../contracts/response-doc';
import { createEngine } from '../engine';
import type { Command, Engine } from '../engine';
import { FakeClock } from './clock';

/** 2026-05-04 12:00:00 UTC, a fixed start for every fixture. */
export const FIXTURE_EPOCH = Date.UTC(2026, 4, 4, 12, 0, 0);
const MINUTE = 60_000;

export const FIXTURE_NAMES = ['fresh', 'midSectionOne', 'onBreak', 'midSectionTwo', 'finished'] as const;
export type FixtureName = (typeof FIXTURE_NAMES)[number];
export interface SnapshotFixture { name: FixtureName; now: number; snapshot: Snapshot }

/** A response of `paragraphs` paragraphs with every mark and two indent levels in use. */
export function longResponse(paragraphs: number, lead = 'Evidence'): ResponseDoc {
  return {
    v: 1,
    paragraphs: Array.from({ length: paragraphs }, (_, p) => ({
      indent: p % 3 === 2 ? 1 : 0,
      runs: [
        { text: `${lead} ${p + 1}: `, marks: ['bold'] },
        { text: 'the log shows repeated sign-in failures from one address before a success, ', marks: [] },
        { text: 'so the account was probably guessed', marks: ['italic'] },
        { text: ' and the rule on line 4 should be tightened with ', marks: [] },
        { text: 'chmod 640 report.txt', marks: ['underline'] },
        { text: ' as the fix; CO', marks: [] },
        { text: '2', marks: ['subscript'] },
        { text: ' and 10', marks: [] },
        { text: '3', marks: ['superscript'] },
        { text: ' appear only to exercise the marks.', marks: [] }
      ]
    }))
  };
}

function must(engine: Engine, command: Command) {
  const result = engine.dispatch(command);
  if (!result.ok) throw new Error(`fixture script refused ${command.type}: ${result.reason}`);
}

/** Answer, mark and strike the first `count` Section I questions in a fixed, varied pattern. */
function workSectionOne(engine: Engine, count: number) {
  const letters = ['A', 'B', 'C', 'D'] as const;
  for (let n = 1; n <= count; n++) {
    if (n % 5 !== 0) must(engine, { type: 'selectOption', question: n, option: letters[(n * 7) % 4] });
    if (n % 4 === 0) must(engine, { type: 'setMarked', question: n, marked: true });
    if (n % 3 === 0) must(engine, { type: 'setEliminated', question: n, option: letters[(n * 7 + 1) % 4], eliminated: true });
  }
}

export function buildSnapshotFixtures(questions: ExamQuestions): Record<FixtureName, SnapshotFixture> {
  const examId = questions.exam;
  const lastQuestion = questions.section1.questions.length;
  const parts = [...new Set(questions.section2.parts.map((part) => part.part))];
  const s1 = questions.section1.minutes * MINUTE;
  const s2 = questions.section2.minutes * MINUTE;
  // Points inside each clock: the stated minutes, or a third of a shorter clock.
  const into = (minutes: number, clock: number) => Math.min(minutes * MINUTE, Math.floor(clock / 3));

  function start(): { engine: Engine; clock: FakeClock } {
    const clock = new FakeClock(FIXTURE_EPOCH);
    let ids = 0;
    const engine = createEngine({ clock, newId: () => `fixture-${++ids}`, getQuestions: (id) => (id === examId ? questions : undefined) });
    must(engine, { type: 'openSetup', examId });
    must(engine, { type: 'startAttempt', studentName: 'Practice Student' });
    return { engine, clock };
  }
  function take(name: FixtureName, engine: Engine, clock: FakeClock): SnapshotFixture {
    return { name, now: clock.now(), snapshot: engine.snapshot()! };
  }

  // Fresh: setup done, on the untimed Section I intro.
  const fresh = start();

  // Mid Section I: 25 minutes in, answers, marks, strikes, two annotation scopes, eliminator on,
  // timer hidden, on question 12.
  const mid1 = start();
  mid1.clock.advance(2 * MINUTE);
  must(mid1.engine, { type: 'beginSection' });
  mid1.clock.advance(into(25, s1));
  workSectionOne(mid1.engine, Math.min(12, lastQuestion));
  must(mid1.engine, { type: 'setPref', key: 'eliminatorMode', value: true });
  must(mid1.engine, { type: 'setTimerHidden', hidden: true });
  must(mid1.engine, { type: 'setAnnotations', scope: 'q:1:stem', payload: { v: 1, items: [{ start: 4, end: 19, colour: 'yellow', underline: false, note: 'Check which asset is named.' }] } });
  must(mid1.engine, { type: 'setAnnotations', scope: 'q:3:option:B', payload: { v: 1, items: [{ start: 0, end: 7, colour: 'pink', underline: true, note: '' }] } });
  must(mid1.engine, { type: 'goToQuestion', index: Math.min(11, lastQuestion - 1) });

  // On the break: Section I ran out of time; three minutes of the break have passed.
  const brk = start();
  must(brk.engine, { type: 'beginSection' });
  workSectionOne(brk.engine, lastQuestion);
  brk.clock.advance(s1 + into(3, questions.break_minutes * MINUTE));
  must(brk.engine, { type: 'tick' });

  // Mid Section II: break skipped, 20 minutes in, A and B answered, C long, on part C.
  const mid2 = start();
  must(mid2.engine, { type: 'beginSection' });
  workSectionOne(mid2.engine, lastQuestion);
  mid2.clock.advance(s1);
  must(mid2.engine, { type: 'tick' });
  mid2.clock.advance(MINUTE);
  must(mid2.engine, { type: 'skipBreak' });
  mid2.clock.advance(into(20, s2));
  must(mid2.engine, { type: 'setResponse', part: parts[0], doc: longResponse(1, 'Part A') });
  if (parts[1]) must(mid2.engine, { type: 'setResponse', part: parts[1], doc: longResponse(2, 'Part B') });
  const longPart = parts[Math.min(2, parts.length - 1)];
  must(mid2.engine, { type: 'goToQuestion', index: parts.indexOf(longPart) });
  must(mid2.engine, { type: 'setResponse', part: longPart, doc: longResponse(40, 'Point') });
  must(mid2.engine, { type: 'setAnnotations', scope: 'source:S1', payload: { v: 1, items: [{ start: 0, end: 12, colour: 'blue', underline: false, note: 'Row 3 matters.' }] } });

  // Finished: every part answered, Section II ran out of time.
  const done = start();
  must(done.engine, { type: 'beginSection' });
  workSectionOne(done.engine, lastQuestion);
  done.clock.advance(s1);
  must(done.engine, { type: 'tick' });
  must(done.engine, { type: 'skipBreak' });
  for (const [index, part] of parts.entries()) {
    must(done.engine, { type: 'goToQuestion', index });
    must(done.engine, { type: 'setResponse', part, doc: longResponse(2, `Part ${part}`) });
  }
  done.clock.advance(s2);
  must(done.engine, { type: 'tick' });

  return {
    fresh: take('fresh', fresh.engine, fresh.clock),
    midSectionOne: take('midSectionOne', mid1.engine, mid1.clock),
    onBreak: take('onBreak', brk.engine, brk.clock),
    midSectionTwo: take('midSectionTwo', mid2.engine, mid2.clock),
    finished: take('finished', done.engine, done.clock)
  };
}
