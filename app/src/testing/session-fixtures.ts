import { createEngine, type Command, type PracticeOptions, type QuestionPackage, type ResponseDoc, type Snapshot } from '../engine';

export const FIXTURE_EPOCH = 1_900_000_000_000;
export class FakeClock {
  constructor(public time = FIXTURE_EPOCH) {}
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
export function sessionFixtures(pack: QuestionPackage, epoch = FIXTURE_EPOCH): Record<FixtureName, Snapshot> {
  const clock = new FakeClock(epoch);
  const into = (minutes: number, duration: number) => Math.min(minutes * 60_000, duration * 20_000);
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
  const letters = ['A', 'B', 'C', 'D'] as const;
  const middle = Math.floor(pack.section1.questions.length / 2);
  function work(from: number, through: number) {
    for (let question = from; question <= through; question++) {
      send({ type: 'goToQuestion', index: question - 1 });
      if (question % 5) send({ type: 'selectOption', question, option: letters[(question - 1) % 4] });
      if (question % 4 === 0) send({ type: 'setMarked', question, marked: true });
      if (question % 3 === 0) send({ type: 'setEliminated', question, option: letters[question % 4], eliminated: true });
    }
  }
  work(2, middle);
  clock.advance(into(25, pack.section1.minutes));
  send({ type: 'goToQuestion', index: middle });
  const sectionI = engine.snapshot();
  work(middle + 1, pack.section1.questions.length);
  finish();
  clock.advance(into(3, pack.break_minutes));
  send({ type: 'tick' });
  const onBreak = engine.snapshot();
  send({ type: 'skipBreak' });
  send({ type: 'setResponse', part: 'A', doc: response('The two records describe the same event.') });
  send({ type: 'next' });
  clock.advance(into(20, pack.section2.minutes));
  const doc: ResponseDoc = {
    v: 1,
    paragraphs: Array.from({ length: 75 }, (_, i) => ({
      indent: i % 2,
      runs: [
        { text: 'Observation ' + (i + 1), marks: ['bold'] },
        { text: ' — Compare the timestamp and device address in both records before drawing a conclusion. ', marks: [] },
        { text: 'Check the source.', marks: ['italic', 'underline'] },
        { text: ' 10', marks: [] }, { text: '3', marks: ['superscript'] },
        { text: ' entries in sample S', marks: [] }, { text: '1', marks: ['subscript'] }
      ]
    }))
  };
  send({ type: 'setResponse', part: 'B', doc });
  const sectionII = engine.snapshot();
  for (const part of Object.keys(sectionII.attempt!.responses).slice(2)) {
    send({ type: 'setResponse', part, doc: response('Evidence for part ' + part) });
  }
  clock.advance(pack.section2.minutes * 60_000);
  send({ type: 'tick' });
  return { fresh, sectionI, onBreak, sectionII, finished: engine.snapshot() };
}
