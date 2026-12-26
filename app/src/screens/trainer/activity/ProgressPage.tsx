import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useMemo, useRef } from 'preact/hooks';
import { fill, programNames, trainerText } from '../../../text/trainer';
import { numbersText } from '../../../text/trainer-progress';
import { bandNames } from '../../../text/trainer-skills';
import { startText } from '../../../text/trainer-start';
import { programsWithQuestions } from '../../../trainer/picker';
import type { LearnerState, Program, TrainerIndex, TrainerPack } from '../../../trainer/types';
import { Button, Page } from '../layout';
import { BandMark } from '../skills/BandMark';
import { midnight } from '../skills/days';
import type { History } from '../skills/history';
import { hasQuestions } from '../skills/model';
import { ProgramFilter } from '../skills/ProgramFilter';
import { inView } from '../skills/view';
import { Days, Export } from './Days';
import { changeWords, countWords, Levels, Mistakes, periodWords, Times, useTraps } from './Parts';
import { inSeconds, numbersOf, type Numbers } from './numbers';
import { SkillTable, type TableView } from './SkillTable';
import './Numbers.css';

const FILTER_GROUP = 'trainer-progress-program';
const WEAK = 4;
const SLOW = 3;

/** How the page was left: from which skill's row, if any, scrolled how far, and how the table stood. */
export interface PageLeft { skill: string | null; scroll: number; view: TableView }
export interface ProgressPageProps {
  state: LearnerState;
  index: TrainerIndex;
  /** The last eight weeks. */
  history: History;
  now: number;
  program: Program | null;
  left: PageLeft;
  notice?: ComponentChildren;
  pack: (skill: string) => Promise<TrainerPack>;
  onProgram(program: Program | null): void;
  /** Comes before each of the ways to another page. */
  onLeave(left: PageLeft): void;
  onSkill(skill: string): void;
  onPractise(skills: string[]): void;
  onSheet?: (skill: string) => void;
  onStart(): void;
  onSettings(): void;
  /** Where the log can be saved as a file, so not on the phone. */
  onExport?: () => void;
}

/** The learner's numbers: better or not, what is weak, how long a question takes, which mistakes were made more than once; then every skill and the days. */
export function ProgressPage({ state, index, history, now, program, left, notice, pack, onProgram, onLeave, onSkill, onPractise, onSheet, onStart, onSettings, onExport }: ProgressPageProps) {
  const body = useRef<HTMLDivElement>(null), view = useRef(left.view);
  const page = () => body.current?.closest('.TrainerPage');
  useLayoutEffect(() => {
    page()?.scrollTo(0, left.scroll);
    const row = body.current?.querySelector('[data-arrive]');
    if (row && !inView(page()!, row)) row.scrollIntoView({ block: 'center' });
  }, []);
  const leave = (skill: string | null) => onLeave({ skill, scroll: page()?.scrollTop ?? 0, view: view.current });
  const open = (skill: string) => { leave(skill); onSkill(skill); };

  const on = programsWithQuestions(index).filter(id => state.prefs.programs[id].on);
  const chosen = program && on.includes(program) && on.length > 1 ? program : null;
  const subject = chosen ? [chosen] : on, name = subject.join(' ');
  const programs = useMemo(() => new Map(index.skills.map(skill => [skill.id, skill.program])), [index]);
  const inside = (skill: string) => subject.includes(programs.get(skill)!);
  const today = midnight(now);
  const numbers = useMemo(() => numbersOf(history, index, inside, today), [history, index, name, today]);
  const traps = useTraps(history.answers, name, ({ skill }) => inside(skill), index, pack);
  const rows = useMemo(() => numbers?.skills.map(skill => {
    const { n: answers, band, strength } = state.skills.get(skill.skill)!;
    return { ...skill, answers, band, strength };
  }) ?? [], [numbers, state]);

  const mine = index.skills.filter(({ id }) => inside(id)).map(skill => ({ ...skill, ...state.skills.get(skill.id)! }));
  const weak = mine.filter(({ band, misses }) => misses && (band === 'shaky' || band === 'building')).sort((a, b) => a.strength - b.strength).slice(0, WEAK);
  const ready = weak.filter(({ id }) => hasQuestions(index, state, id)).map(({ id }) => id);
  const answered = mine.some(({ n }) => n);

  const end = <>
    <Days history={history} now={now} />
    {onExport ? <Export onExport={onExport} /> : null}
  </>;
  if (!on.length) return <Page title={trainerText.progress} class="Numbers" action={<Button variant="primary" onClick={onSettings}>{startText.openSettings}</Button>}>
    <div class="Numbers__parts"><p>{startText.noProgram}</p>{end}</div>
  </Page>;
  return <Page title={trainerText.progress} class="Numbers" notice={notice}
    action={numbers ? null : <Button variant="primary" onClick={onStart}>{numbersText.toStart}</Button>}>
    <div class="Numbers__parts" ref={body}>
      {on.length > 1 ? <ProgramFilter name={FILTER_GROUP} programs={on} chosen={chosen} onChoose={onProgram} /> : null}
      {numbers ? <Better numbers={numbers} now={now} /> : <p class="Numbers__none">{answered ? numbersText.noneRecent : numbersText.empty}</p>}
      {answered ? <section class="Numbers__weak" aria-labelledby="numbers-weak">
        <h2 id="numbers-weak">{numbersText.weak}</h2>
        {weak.length ? <ul class="TrainerList">{weak.map(({ id, title, band, n, misses }) => <li key={id}><button type="button" class="NumberRow" onClick={() => open(id)}>
          <BandMark band={band} />
          <span class="NumberRow__title">{title}</span>
          <span class="NumberRow__words"><b>{bandNames[band]}</b><span>{fill(numbersText.weakCount, { right: n - misses, total: n })}</span></span>
        </button></li>)}</ul> : <p>{mine.some(({ band }) => band !== 'new') ? numbersText.weakNone : numbersText.weakUnknown}</p>}
        {ready.length ? <Button onClick={() => { leave(null); onPractise(ready); }}>{ready.length === 1 ? numbersText.practiseOne : fill(numbersText.practise, { count: ready.length })}</Button> : null}
      </section> : null}
      {numbers ? <>
        <section class="Numbers__time" aria-labelledby="numbers-time">
          <h2 id="numbers-time">{numbersText.time}</h2>
          <Times times={numbers.times} name={of => on.length > 1 ? programNames[of] : null} />
          {numbers.times.some(({ now: { ms } }) => ms !== null) ? <p class="Quiet">{numbersText.timeAbout}</p> : null}
          {numbers.slow.length ? <>
            <p>{numbersText.slow}</p>
            <ul class="TrainerList">{numbers.slow.slice(0, SLOW).map(({ skill, ms, seconds }) => <li key={skill}><button type="button" class="NumberRow NumberRow--plain" onClick={() => open(skill)}>
              <span class="NumberRow__title">{mine.find(({ id }) => id === skill)!.title}</span>
              <span class="NumberRow__words"><span>{fill(numbersText.slowRow, { seconds: inSeconds(ms), gives: seconds })}</span></span>
            </button></li>)}</ul>
          </> : null}
        </section>
        <section class="Numbers__mistakes" aria-labelledby="numbers-mistakes">
          <h2 id="numbers-mistakes">{numbersText.mistakes}</h2>
          <Mistakes result={traps} index={index} now={now} onSheet={onSheet && (skill => { leave(null); onSheet(skill); })} />
        </section>
        <section class="Numbers__kept" aria-labelledby="numbers-kept">
          <h2 id="numbers-kept">{numbersText.kept}</h2>
          {numbers.kept.now.total || numbers.kept.before.total ? <>
            <p class="Quiet">{numbersText.keptAbout}</p>
            <p><b>{numbersText.now}</b> {countWords(numbers.kept.now)}{'. '}{numbersText.before} {countWords(numbers.kept.before)}{'.'}</p>
          </> : <p>{numbersText.keptNone}</p>}
        </section>
        <SkillTable key={name} rows={rows} index={index} view={left.view} arrive={left.skill} onView={next => { view.current = next; }} onOpen={open} />
      </> : null}
      {end}
    </div>
  </Page>;
}

/** The first answer: whether more is right than before, by what, and out of how many. */
function Better({ numbers, now }: { numbers: Numbers; now: number }) {
  const compared = numbers.periods.before !== null;
  return <section class="Numbers__better" aria-labelledby="numbers-better">
    <h2 id="numbers-better">{numbersText[numbers.change.verdict]}</h2>
    <p>{changeWords(numbers)}</p>
    <Levels levels={numbers.levels} compared={compared} />
    <p class="Quiet">{periodWords(numbers.periods, now)}</p>
  </section>;
}
