import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { createEngine, type Command, type EngineEvent, type PracticeOptions, type QuestionPackage, type SectionId } from '../engine';
import type { ExamPackage } from '../content/types';
import { FakeClock, practice } from './session-fixtures';

function fixture(name: string) {
  // A path, not `new URL(..., import.meta.url)`, which Vite rewrites under the jsdom environment.
  const path = resolve(import.meta.dirname, '../../../exams/fixtures', name, 'package.json');
  const { answers, ...pack } = JSON.parse(readFileSync(path, 'utf8')) as ExamPackage;
  return { pack, answers };
}
export const full = fixture('fx-full');
export const mini = fixture('fx-mini');

export function harness(pack: QuestionPackage = full.pack, clock = new FakeClock()) {
  const deps = { clock, newId: () => 'test', getQuestions: (id: string) => id === pack.exam ? pack : undefined };
  const engine = createEngine(deps);
  const events: EngineEvent[] = [];
  const track = (...types: EngineEvent['type'][]) => types.map(type => engine.on(type, e => events.push(e)));
  const send = (command: Command) => {
    const result = engine.dispatch(command);
    if (!result.ok) throw new Error(command.type + '/' + result.reason);
  };
  const attempt = () => engine.getState().attempt!;
  const phase = () => engine.getState().phase;
  const advance = (ms: number) => { clock.advance(ms); send({ type: 'tick' }); };
  function end() {
    send({ type: 'openReview' });
    send({ type: 'endSection', confirmed: true });
  }
  function setup(options: PracticeOptions = practice) {
    send({ type: 'openSetup', examId: pack.exam });
    send({ type: 'startAttempt', studentName: 'Robin', options });
  }
  function start(section: SectionId = 'I', options: PracticeOptions = practice) {
    setup(options);
    send({ type: 'beginSection' });
    if (section === 'II') {
      if (options.allowEarlyEnd || options.timing === 'untimed') end();
      else advance(attempt().sections.I.remainingSeconds! * 1000);
      send({ type: 'skipBreak' });
    }
  }
  return { clock, deps, engine, events, track, send, advance, end, setup, start, attempt, phase };
}
