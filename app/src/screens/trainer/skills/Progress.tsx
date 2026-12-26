import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { trainerText } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import { skillsText } from '../../../text/trainer-skills';
import { foldLearner } from '../../../trainer/model';
import type { SetController } from '../../../trainer/set';
import type { EventLog, Program, SetPlan, TrainerIndex, TrainerPack } from '../../../trainer/types';
import { ProgressPage, type PageLeft } from '../activity/ProgressPage';
import { windowStart } from '../activity/numbers';
import { FIRST_VIEW } from '../activity/SkillTable';
import { Notice } from '../layout';
import { useNow } from '../now';
import { SummaryPage } from '../summary/SummaryPage';
import { useSetView } from '../set/hooks';
import { itemFinder } from '../set/question';
import { AnswerPage } from './AnswerPage';
import { isoDay, midnight } from './days';
import { readHistory, setOf, type History } from './history';
import type { ProgressPlace } from './places';
import { SkillList, type ListLeft } from './SkillList';
import { SkillPage } from './SkillPage';
import { inView } from './view';
import './Skills.css';

/** How the list of skills and Progress were left. The host holds it, so that it also outlasts a set. */
export interface ListView { program: Program | null; left: ListLeft; numbers: PageLeft }
export const wholeList = (): ListView => ({ program: null, left: { skill: null, scroll: 0 }, numbers: { skill: null, scroll: 0, view: FIRST_VIEW } });

export interface ProgressProps {
  place: ProgressPlace;
  index: TrainerIndex;
  log: EventLog;
  clock(): number;
  sets: SetController;
  list: ListView;
  /** Loads the questions of a skill. */
  pack: (skill: string) => Promise<TrainerPack>;
  go(place: ProgressPlace | 'settings' | 'start' | 'choose'): void;
  back(): void;
  /** Begins a set in place of any open one. Rejects when it could not be saved. */
  startSet(choice: Omit<SetPlan, 'set'>): Promise<void>;
  /** The set that follows `plan`. */
  next(plan: SetPlan): Omit<SetPlan, 'set'>;
  /** Next up is on: the end of a set leads there. */
  onNextUp?: () => void;
  /** Opens the focus sheet of a skill (#533). */
  openSheet?: (skill: string) => void;
  /** Saves the text as a file of that name. Absent where there are no files to save, as on the phone. */
  saveFile?: (text: string, name: string) => void;
}

/** What to hold still while records arrive: the control in use if it can be seen, else the first row in view. */
function anchorOf(page: Element): Element | undefined {
  const active = document.activeElement;
  if (active && active !== page && page.contains(active) && !active.closest('.TrainerPage__header, .TrainerPage__action') && inView(page, active)) return active;
  return [...page.querySelectorAll('.TrainerPage__body :is(li, tr, p, h2)')].find(element => inView(page, element));
}

/** Skills, one skill, an old question, the end of a set and Progress, all over the log as it now stands. */
export function Progress({ place, index, log, clock, sets, list, pack, go, back, startSet, next, onNextUp, openSheet, saveFile }: ProgressProps) {
  const root = useRef<HTMLDivElement>(null);
  const [version, setVersion] = useState(0);
  const now = useNow(clock);
  const held = useRef<{ anchor: Element; top: number } | null>(null);
  useLayoutEffect(() => log.subscribe(() => {
    const page = root.current?.querySelector('.TrainerPage');
    const anchor = page?.scrollTop ? anchorOf(page) : undefined;
    if (anchor) held.current ??= { anchor, top: anchor.getBoundingClientRect().top };
    setVersion(value => value + 1);
  }), [log]);
  // Records that arrive may make what is above longer. What the learner is looking at stays where it was.
  useLayoutEffect(() => {
    const page = root.current?.querySelector('.TrainerPage');
    if (page && held.current?.anchor.isConnected) page.scrollTop += held.current.anchor.getBoundingClientRect().top - held.current.top;
    held.current = null;
  }, [version]);

  const lines = useMemo(() => log.lines(), [log, version]);
  const state = useMemo(() => foldLearner(lines, index), [lines, index]);
  const openItem = useMemo(() => itemFinder(index, pack), [index, pack]);
  const [, id = ''] = place.split('/');
  // The list alone needs no single answers, and it is what has to open fast.
  const history = useMemo(() => place === 'skills' || place === 'progress' ? null
    : readHistory(lines, index, place.startsWith('answer/') ? setOf(lines, id) : id), [lines, index, place]);
  // Progress looks at eight weeks, so it opens as fast over a log of years. Its parts know it again by this one object.
  const today = midnight(now);
  const recent = useMemo(() => {
    let read: History | null = null;
    return () => read ??= readHistory(lines, index, '', windowStart(today));
  }, [lines, index, today]);

  const [program, setProgram] = useState(list.program);
  const [failed, setFailed] = useState<{ words: string; retry: () => void } | null>(null);
  useEffect(() => setFailed(null), [place]);
  const saving = useRef(false);
  function save(work: () => Promise<unknown>, words: string) {
    if (saving.current) return;
    saving.current = true;
    setFailed(null);
    work().catch(() => setFailed({ words, retry: () => save(work, words) })).finally(() => { saving.current = false; });
  }
  const set = useSetView(sets);
  const start = (choice: Omit<SetPlan, 'set'>) => save(() => startSet(choice), skillsText.startFailed);
  const notice = failed ? <Notice action={trainerText.tryAgain} onAction={failed.retry}>{failed.words}</Notice>
    : set.phase === 'ended' && set.saved === 'failed' && place === `summary/${set.plan.set}`
      ? <Notice action={trainerText.tryAgain} onAction={() => { void sets.retry(); }}>{setText.unsavedEnd}</Notice> : null;

  function screen() {
    const choose = (chosen: Program | null) => { list.program = chosen; setProgram(chosen); };
    if (place === 'progress') return <ProgressPage state={state} index={index} history={recent()} now={now} program={program} left={list.numbers} notice={notice} pack={pack}
      onProgram={choose} onLeave={left => { list.numbers = left; }} onSkill={skill => go(`skill/${skill}`)} onSheet={openSheet} onStart={() => go('start')} onSettings={() => go('settings')}
      onPractise={skills => start({ mode: 'skill', minutes: state.prefs.minutes, program: null, skills })}
      onExport={saveFile && (() => {
        // Every line held, also those that lost a merge: whoever imports the file merges them alike.
        saveFile(log.stored().map(({ raw }) => `${raw}\n`).join(''), `trainer-log-${isoDay(clock())}.jsonl`);
      })} />;
    if (place === 'skills' || !history) return <SkillList state={state} index={index} now={now} program={program} left={list.left}
      onProgram={choose} onLeave={(skill, scroll) => { list.left = { skill, scroll }; go(`skill/${skill}`); }}
      onSettings={() => go('settings')} onChoose={() => go('choose')} />;
    if (place.startsWith('skill/')) return <SkillPage key={id} skill={id} state={state} index={index} history={history} now={now} notice={notice} pack={pack} onBack={back}
      onStar={on => save(() => log.append({ type: 'prefs', stars: { [id]: on } }), skillsText.starFailed)}
      onPractise={() => start({ mode: 'skill', minutes: state.prefs.minutes, program: null, skills: [id] })}
      onAnswer={answer => go(`answer/${answer}`)} onSheet={openSheet && (() => openSheet(id))} />;
    if (place.startsWith('summary/')) return <SummaryPage key={id} set={id} lines={lines} index={index} history={history} notice={notice}
      onSkill={skill => go(`skill/${skill}`)} onAnswer={answer => go(`answer/${answer}`)} onDone={back}
      next={next} onAgain={start} onNextUp={onNextUp} />;
    const entry = history.answers.find(answer => answer.id === id);
    return entry?.answer ? <AnswerPage key={id} entry={entry} index={index} now={now} openItem={openItem} onBack={back} /> : null;
  }
  return <div class="Progress" ref={root}>{screen()}</div>;
}
