import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { trainerText } from '../../../text/trainer';
import { skillsText } from '../../../text/trainer-skills';
import { foldLearner } from '../../../trainer/model';
import type { EventLog, Program, SetPlan, TrainerIndex } from '../../../trainer/types';
import { ActivityPage } from '../activity/ActivityPage';
import { Notice } from '../layout';
import { SummaryPage } from '../summary/SummaryPage';
import { AnswerPage, type OpenItem } from './AnswerPage';
import { readHistory } from './history';
import type { ProgressPlace } from './places';
import { SkillList } from './SkillList';
import { SkillPage } from './SkillPage';
import './Skills.css';

const NOW_TICK_MS = 60_000;

export interface ProgressProps {
  place: ProgressPlace;
  index: TrainerIndex;
  log: EventLog;
  clock(): number;
  openItem: OpenItem;
  go(place: ProgressPlace | 'settings'): void;
  back(): void;
  /** Begins a set in place of any open one. Rejects when it could not be saved. */
  startSet(choice: Omit<SetPlan, 'set'>): Promise<void>;
  /** Opens the focus sheet of a skill (#533). */
  openSheet?: (skill: string) => void;
  /** Saves the text as a file of that name. Absent where there are no files to save, as on the phone. */
  saveFile?: (text: string, name: string) => void;
}

/** What to hold still while records arrive: the control in use if it can be seen, else the first row in view. */
function anchorOf(page: Element): Element | undefined {
  const { top, bottom } = page.getBoundingClientRect();
  const edge = Math.max(top, page.querySelector('.TrainerPage__header')!.getBoundingClientRect().bottom);
  const seen = (element: Element) => { const box = element.getBoundingClientRect(); return box.height > 0 && box.bottom > edge && box.top < bottom; };
  const active = document.activeElement;
  if (active && active !== page && page.contains(active) && !active.closest('.TrainerPage__header, .TrainerPage__action') && seen(active)) return active;
  return [...page.querySelectorAll('.TrainerPage__body :is(li, tr, p, h2)')].find(seen);
}

/** Skills, one skill, an old question, the end of a set and Activity, all over the log as it now stands. */
export function Progress({ place, index, log, clock, openItem, go, back, startSet, openSheet, saveFile }: ProgressProps) {
  const root = useRef<HTMLDivElement>(null);
  const [version, setVersion] = useState(0);
  const [now, setNow] = useState(clock);
  const held = useRef<{ anchor: Element; top: number } | null>(null);
  useLayoutEffect(() => log.subscribe(() => {
    const page = root.current?.querySelector('.TrainerPage');
    const anchor = page?.scrollTop ? anchorOf(page) : undefined;
    if (anchor) held.current ??= { anchor, top: anchor.getBoundingClientRect().top };
    setVersion(value => value + 1);
  }), [log]);
  useEffect(() => { const tick = setInterval(() => setNow(clock()), NOW_TICK_MS); return () => clearInterval(tick); }, [clock]);
  // Records that arrive may make what is above longer. What the learner is looking at stays where it was.
  useLayoutEffect(() => {
    const page = root.current?.querySelector('.TrainerPage');
    if (page && held.current?.anchor.isConnected) page.scrollTop += held.current.anchor.getBoundingClientRect().top - held.current.top;
    held.current = null;
  }, [version]);

  const lines = useMemo(() => log.lines(), [log, version]);
  const state = useMemo(() => foldLearner(lines, index), [lines, index]);
  const [, id = ''] = place.split('/');
  // The list alone needs no single answers, and it is what has to open fast.
  const history = useMemo(() => place === 'skills' ? null : readHistory(lines, index), [lines, index, place === 'skills']);

  const [program, setProgram] = useState<Program | null>(null);
  const listAt = useRef(0);
  const [failed, setFailed] = useState<{ words: string; retry: () => void } | null>(null);
  useEffect(() => setFailed(null), [place]);
  const saving = useRef(false);
  function save(work: () => Promise<unknown>, words: string) {
    if (saving.current) return;
    saving.current = true;
    setFailed(null);
    work().catch(() => setFailed({ words, retry: () => save(work, words) })).finally(() => { saving.current = false; });
  }
  const start = (choice: Omit<SetPlan, 'set'>) => save(() => startSet(choice), skillsText.startFailed);
  const notice = failed ? <Notice action={trainerText.tryAgain} onAction={failed.retry}>{failed.words}</Notice> : null;

  function screen() {
    if (place === 'skills' || !history) return <SkillList state={state} index={index} now={now} program={program} scroll={listAt.current}
      onProgram={setProgram} onOpen={(skill, scroll) => { listAt.current = scroll; go(`skill/${skill}`); }}
      onActivity={() => go('activity')} onSettings={() => go('settings')} />;
    if (place === 'activity') return <ActivityPage history={history} now={now} onBack={back} onExport={saveFile && (() => {
      // Every line held, also those that lost a merge: whoever imports the file merges them alike.
      saveFile(log.stored().map(({ raw }) => `${raw}\n`).join(''), `trainer-log-${new Date(clock()).toISOString().slice(0, 10)}.jsonl`);
    })} />;
    if (place.startsWith('skill/')) return <SkillPage key={id} skill={id} state={state} index={index} history={history} now={now} notice={notice} onBack={back}
      onStar={on => save(() => {
        const { stars, ...prefs } = foldLearner(log.lines(), index).prefs;
        return log.append({ type: 'prefs', ...prefs, stars: on ? [...new Set([...stars, id])] : stars.filter(star => star !== id) });
      }, skillsText.starFailed)}
      onPractise={() => start({ mode: 'skill', minutes: state.prefs.minutes, program: null, skills: [id] })}
      onAnswer={answer => go(`answer/${answer}`)} onSheet={openSheet && (() => openSheet(id))} />;
    if (place.startsWith('summary/')) return <SummaryPage key={id} set={id} lines={lines} index={index} history={history} notice={notice}
      onSkill={skill => go(`skill/${skill}`)} onAnswer={answer => go(`answer/${answer}`)} onDone={back}
      onAgain={({ mode, minutes, program: of, skills }) => start({ mode, minutes, program: of, skills })} />;
    const entry = history.answers.find(answer => answer.id === id);
    return entry?.answer ? <AnswerPage key={id} entry={entry} index={index} now={now} openItem={openItem} onBack={back} /> : null;
  }
  return <div class="Progress" ref={root}>{screen()}</div>;
}
