import { createEngine, type Command, type PracticeOptions, type QuestionPackage, type ResponseDoc, type Snapshot } from '../engine';

export class FakeClock {
  constructor(public time = 1_900_000_000_000) {}
  now() { return this.time; }
  advance(ms: number) { this.time += ms; }
}

export const response = (text: string): ResponseDoc => ({
  v: 1, paragraphs: [{ indent: 0, runs: [{ text, marks: [] }] }]
});

/** Test settings only. The setup screen owns practice defaults. */
export const practice: PracticeOptions = {
  timing: 'standard', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs'
};

export type FixtureName = 'fresh' | 'sectionI' | 'onBreak' | 'sectionII' | 'finished';

/** Build from the development question package, without opening the answer script. */
export function sessionFixtures(pack: QuestionPackage, epoch = new FakeClock().now()): Record<FixtureName, Snapshot> {
  const clock = new FakeClock(epoch - 90_000);
  const engine = createEngine({ clock, newId: () => 'demo', getQuestions: () => pack });
  const send = (command: Command) => {
    const result = engine.dispatch(command);
    if (!result.ok) throw new Error(command.type + '/' + result.reason);
  };
  const finish = () => {
    send({ type: 'openReview' });
    send({ type: 'endSection', confirmed: true });
  };
  send({ type: 'openSetup', examId: pack.exam });
  send({ type: 'startAttempt', studentName: 'Robin', options: { ...practice, breakMinutes: pack.break_minutes } });
  const fresh = engine.snapshot();
  send({ type: 'beginSection' });
  send({ type: 'selectOption', question: 1, option: 'A' });
  send({ type: 'setMarked', question: 1, marked: true });
  send({ type: 'setEliminated', question: 1, option: 'D', eliminated: true });
  send({ type: 'setAnnotations', scope: 'I:' + pack.section1.questions[0].id, payload: [{ start: 1, end: 5, note: 'Check this' }] });
  send({ type: 'next' });
  send({ type: 'selectOption', question: 2, option: 'B' });
  clock.advance(30_000);
  send({ type: 'goToQuestion', index: Math.floor(pack.section1.questions.length / 2) });
  const sectionI = engine.snapshot();
  finish();
  const onBreak = engine.snapshot();
  send({ type: 'skipBreak' });
  send({ type: 'next' });
  clock.advance(60_000);
  const doc: ResponseDoc = {
    v: 1,
    paragraphs: Array.from({ length: 75 }, (_, i) => ({
      indent: i % 2,
      runs: [
        { text: 'Observation ' + (i + 1), marks: ['bold'] },
        { text: ' — Compare the timestamp and device address in both records before drawing a conclusion.', marks: [] }
      ]
    }))
  };
  send({ type: 'setResponse', part: 'B', doc });
  const sectionII = engine.snapshot();
  finish();
  return { fresh, sectionI, onBreak, sectionII, finished: engine.snapshot() };
}
