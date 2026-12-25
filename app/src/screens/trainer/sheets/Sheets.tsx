import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { trainerText } from '../../../text/trainer';
import { sheetText } from '../../../text/trainer-sheets';
import { checkSteps, sessionSteps } from '../../../trainer/focus';
import type { Step } from '../../../trainer/set';
import type { EventLog, FoldLearner, SetPlan, TrainerIndex, TrainerSheet } from '../../../trainer/types';
import { FocusSetup } from '../focus/FocusSetup';
import { Notice } from '../layout';
import { openSheet, type SheetMemory } from './memory';
import type { SheetPlace } from './places';
import { SheetList } from './SheetList';
import { SheetPage } from './SheetPage';
import { loadSheet, type ReadPack } from './view';
import './Sheets.css';

export interface SheetsProps {
  place: SheetPlace;
  index: TrainerIndex;
  log: EventLog;
  fold: FoldLearner;
  clock: () => number;
  pack: ReadPack;
  memory: SheetMemory;
  go: (place: SheetPlace | 'settings') => void;
  back: () => void;
  /** Begins a set in place of any open one, and shows it. Rejects when it did not start. */
  startSet: (choice: Omit<SetPlan, 'set'>, steps?: readonly Step[]) => Promise<void>;
}

/** The sheets, one of them, and the page that begins a focus session. */
export function Sheets({ place, index, log, fold, clock, pack, memory, go, back, startSet }: SheetsProps) {
  const [version, setVersion] = useState(0);
  useLayoutEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  const state = useMemo(() => fold(log.lines(), index), [log, fold, index, version]);
  const [now] = useState(clock);
  const [failed, setFailed] = useState<(() => void) | null>(null);
  const starting = useRef(false);
  const [busy, setBusy] = useState(false);
  useEffect(() => setFailed(null), [place]);

  /** One at a time, so that a second tap opens nothing twice. */
  async function start(work: () => Promise<void>) {
    if (starting.current) return;
    starting.current = true;
    setBusy(true);
    setFailed(null);
    const begun = await work().then(() => true, () => false);
    starting.current = false;
    setBusy(false);
    if (!begun) setFailed(() => () => { void start(work); });
  }
  const notice = failed ? <Notice action={trainerText.tryAgain} onAction={failed}>{sheetText.startFailed}</Notice> : null;
  const only = (skill: string) => ({ mode: 'skill', minutes: state.prefs.minutes, program: null, skills: [skill] }) as const;

  if (place === 'sheets') return <SheetList state={state} index={index} now={now} memory={memory}
    onOpen={skill => go(`sheet/${skill}`)} onSession={() => go('focus')} onSettings={() => go('settings')} />;
  if (place === 'focus') return <FocusSetup state={state} index={index} now={now} busy={busy} notice={notice} onBack={back}
    onStart={(minutes, skills) => { void start(async () => {
      const sheets = await Promise.all(skills.map(skill => loadSheet(index, pack, skill)));
      return startSet({ mode: 'focus', minutes, program: null, skills }, sessionSteps(sheets.filter((sheet): sheet is TrainerSheet => sheet !== null)));
    }); }} />;
  const [, skill, trap] = place.split('/');
  return <SheetPage key={place} skill={skill} trap={trap} index={index} pack={pack} kept={openSheet(memory, skill)} clock={clock} notice={notice} onBack={back}
    onRead={({ rev }, ms) => log.append({ type: 'sheet', skill, rev, ms })}
    onChecks={sheet => { void start(() => startSet({ ...only(skill), skills: [skill] }, checkSteps(sheet))); }}
    onPractise={() => { void start(() => startSet({ ...only(skill), skills: [skill] })); }} />;
}
