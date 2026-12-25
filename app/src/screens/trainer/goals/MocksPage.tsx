import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { fill, programNames, trainerText } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import type { EventLog, Line, Program, TrainerIndex } from '../../../trainer/types';
import { Button, Notice } from '../layout';
import { dayName } from '../skills/days';
import { SubPage } from '../skills/SubPage';
import { useWide } from '../skills/view';
import { unusedEvidence, type FinishedMock, type FinishedMocks } from './mocks';

/** Finished mock exams as a starting point: which there are, what using them does, and which are used already. */
export function MocksPage({ mocks, log, lines, index, programs, now, onBack }: {
  mocks: FinishedMocks; log: EventLog; lines: readonly Line[]; index: TrainerIndex;
  /** The programs this copy of the app has questions for. A mock exam of any other would lead nowhere. */
  programs: readonly Program[]; now: number; onBack(): void;
}) {
  const [found, setFound] = useState<{ mocks: FinishedMock[]; unread: number } | 'reading' | 'failed'>('reading');
  const [state, setState] = useState<'idle' | 'saving' | 'failed' | 'done'>('idle');
  const here = useRef(true);
  useEffect(() => () => { here.current = false; }, []);
  const read = () => {
    setFound('reading');
    mocks.read(index, programs).then(next => { if (here.current) setFound(next); }, () => { if (here.current) setFound('failed'); });
  };
  useEffect(read, []);

  const listed = typeof found === 'string' ? [] : found.mocks;
  const unused = listed.flatMap(mock => unusedEvidence(mock, lines));
  async function use() {
    setState('saving');
    try {
      for (const evidence of unused) await log.append(evidence);
      if (here.current) setState('done');
    } catch { if (here.current) setState('failed'); }
  }
  const names = programs.map(program => programNames[program]).join(', ');
  const action = state === 'saving' || (listed.length && unused.length) ? <Button variant="primary" busy={state === 'saving'} onClick={() => { void use(); }}>
    {state === 'saving' ? goalsText.mocksUsing : goalsText.mocksUse}
  </Button> : null;
  const wide = useWide();

  // The button goes away once all is used, and "Try again" as it is pressed. Focus goes to the heading then, not to the document.
  const root = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    if (state !== 'idle' && document.activeElement === document.body) root.current?.closest('.TrainerPage')?.querySelector('h1')?.focus({ preventScroll: true });
  }, [state]);

  return <SubPage title={goalsText.mocks} class="GoalsPage" onBack={onBack} action={wide ? null : action}
    notice={found === 'failed' ? <Notice action={trainerText.tryAgain} onAction={read}>{goalsText.mocksFailed}</Notice>
      : state === 'failed' ? <Notice action={trainerText.tryAgain} onAction={() => { void use(); }}>{goalsText.mocksUnsaved}</Notice> : null}>
    <span ref={root} hidden />
    <div class="GoalsPage__about">
      <p>{goalsText.mocksLead}</p>
      <p class="GoalsPage__quiet">{goalsText.mocksSafe} {fill(goalsText.mocksFor, { programs: names })}</p>
    </div>
    {wide && action ? <div class="TrainerPage__action">{action}</div> : null}
    <p role="status" class="GoalsPage__done">{found === 'reading' ? goalsText.mocksReading : state === 'done' ? goalsText.mocksDone : null}</p>
    {typeof found === 'string' ? null : listed.length ? <ul class="TrainerList">
      {listed.map(mock => <li key={mock.attempt}>
        <span>{mock.title}<span class="GoalsPage__program">{mock.taken === null ? null : `${dayName(mock.taken, now)}, `}{mock.evidence.length === 1 ? goalsText.mocksOneAnswer : fill(goalsText.mocksAnswers, { count: mock.evidence.length })}</span></span>
        <span class="TrainerList__state">{unusedEvidence(mock, lines).length ? goalsText.mocksNew : goalsText.mocksUsed}</span>
      </li>)}
    </ul> : <p>{fill(goalsText.mocksNone, { programs: names })}</p>}
    {typeof found !== 'string' && found.unread ? <p class="GoalsPage__quiet">{fill(goalsText.mocksUnread, { count: found.unread })}</p> : null}
  </SubPage>;
}
