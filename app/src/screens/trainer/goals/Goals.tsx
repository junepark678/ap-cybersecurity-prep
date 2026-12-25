import { useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { trainerText } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import { skillsText } from '../../../text/trainer-skills';
import { programsWithQuestions } from '../../../trainer/picker';
import type { EventLog, OpenSet, Program, TrainerIndex } from '../../../trainer/types';
import { Notice } from '../layout';
import { readHistory } from '../skills/history';
import { MocksPage } from './MocksPage';
import { MOCK_PROGRAMS, type FinishedMocks } from './mocks';
import { PlacementPage } from './PlacementPage';
import type { GoalsPlace } from './places';
import { usePrefs } from './prefs';
import { resetEvent } from './reset';
import { ResetPage } from './ResetPage';
import { StarsPage } from './StarsPage';
import './Goals.css';

export interface GoalsProps {
  place: GoalsPlace;
  index: TrainerIndex;
  log: EventLog;
  clock(): number;
  /** Absent where there are no mock exams, as on the phone. */
  mocks?: FinishedMocks;
  /** The set that this device can go on with now. */
  resumable(): Promise<OpenSet | null>;
  /** Begins a placement, or goes on with the open one of that program. Rejects when it could not be saved. */
  startPlacement(program: Program): Promise<void>;
  go(place: `summary/${string}`): void;
  back(): void;
}

/** Placement, stars, finished mock exams and reset, all over the log as it now stands. */
export function Goals({ place, index, log, clock, mocks, resumable, startPlacement, go, back }: GoalsProps) {
  const [version, setVersion] = useState(0);
  useLayoutEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  const lines = useMemo(() => log.lines(), [log, version]);
  const history = useMemo(() => readHistory(lines, index), [lines, index]);
  const [open, setOpen] = useState<OpenSet | null | undefined>(undefined);
  useLayoutEffect(() => {
    let here = true;
    void resumable().catch(() => null).then(found => { if (here) setOpen(found); });
    return () => { here = false; };
  }, [version]);
  const { prefs, change, retry } = usePrefs(log);
  const offered = programsWithQuestions(index);
  const programs = offered.filter(program => prefs.programs[program].on);

  const [failed, setFailed] = useState<{ retry: () => void } | null>(null);
  const notice = failed ? <Notice action={trainerText.tryAgain} onAction={failed.retry}>{skillsText.startFailed}</Notice> : null;
  const starting = useRef(false);
  function start(program: Program) {
    if (starting.current) return;
    starting.current = true;
    setFailed(null);
    startPlacement(program).catch(() => setFailed({ retry: () => start(program) })).finally(() => { starting.current = false; });
  }

  if (place === 'stars') return <StarsPage index={index} programs={programs} stars={prefs.stars} onBack={back}
    notice={retry ? <Notice action={trainerText.tryAgain} onAction={retry}>{goalsText.starFailed}</Notice> : null}
    onStar={(skill, on) => change(now => ({ ...now, stars: on ? [...new Set([...now.stars, skill])] : now.stars.filter(star => star !== skill) }))} />;
  if (place === 'reset') return <ResetPage index={index} history={history} onBack={back}
    prepare={scope => { const event = resetEvent(scope, log.stored()); return () => log.append(event); }} />;
  if (place === 'mocks') return mocks ? <MocksPage mocks={mocks} log={log} lines={lines} index={index} programs={offered.filter(program => MOCK_PROGRAMS.includes(program))} now={clock()} onBack={back} /> : null;
  return <PlacementPage index={index} programs={programs} open={open} history={history} now={clock()} notice={notice}
    onStart={start} onSummary={set => go(`summary/${set}`)} onBack={back} />;
}
