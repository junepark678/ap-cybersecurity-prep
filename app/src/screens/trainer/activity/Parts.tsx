// The parts that Progress and the page of a skill share. Each number of a drawing stands beside it in words.
import { useEffect, useState } from 'preact/hooks';
import { fill } from '../../../text/trainer';
import { numbersText } from '../../../text/trainer-progress';
import { levelNames } from '../../../text/trainer-skills';
import type { Program, TrainerIndex, TrainerPack } from '../../../trainer/types';
import { Sentence } from '../set/Content';
import { dayName, daysBetween, shiftDay } from '../skills/days';
import type { Answered } from '../skills/history';
import { titleOf } from '../skills/model';
import { inSeconds, percent, shareOf, TEST_SECONDS, type Count, type Middle, type Numbers, type Pair, type Periods } from './numbers';
import { findTraps, type TrapCount } from './traps';

/** A count with its share, or the count alone while it is too small for one. */
export function countWords(count: Count): string {
  const share = shareOf(count);
  if (!count.total) return numbersText.noAnswers;
  return share === null ? fill(numbersText.count, { ...count }) : fill(numbersText.shareCount, { share: percent(share), ...count });
}

/** Easy, Medium and Hard apart: a full dot for now and a ring for before, and both in words. */
export function Levels({ levels, compared }: { levels: Numbers['levels']; compared: boolean }) {
  return <ul class="Levels">
    {levels.filter(({ now, before }) => now.total || before.total).map(({ d, now, before }) => {
      const at = shareOf(now), was = compared ? shareOf(before) : null;
      return <li key={d} class="Level">
        <span class="Level__name">{levelNames[d]}</span>
        {at === null && was === null ? null : <span class="Level__line" aria-hidden="true">
          {at !== null && was !== null ? <span class="Level__way" style={{ '--from': String(Math.min(at, was)), '--to': String(Math.max(at, was)) }} /> : null}
          {was === null ? null : <span class="Level__mark Level__mark--before" style={{ '--at': String(was) }} />}
          {at === null ? null : <span class="Level__mark" style={{ '--at': String(at) }} />}
        </span>}
        <span class="Level__words">
          <span><i class="Level__key" aria-hidden="true" /><b>{numbersText.now}</b> {countWords(now)}</span>{' '}
          {compared ? <span class="Level__before"><i class="Level__key Level__key--before" aria-hidden="true" />{numbersText.before} {countWords(before)}</span> : null}
        </span>
      </li>;
    })}
  </ul>;
}

/** The name of a day inside a sentence. */
const dayWord = (t: number, now: number): string => daysBetween(t, now) < 2 ? dayName(t, now).toLowerCase() : dayName(t, now);

/** Which days the two periods are. */
export function periodWords({ now: from, before }: Periods, now: number): string {
  if (before === null) return numbersText.period;
  const last = shiftDay(from, -1), day = (t: number) => dayWord(t, now);
  return fill(numbersText.periods, {
    now: daysBetween(from, now) ? fill(numbersText.since, { day: day(from) }) : day(from),
    before: daysBetween(before, last) ? fill(numbersText.range, { from: day(before), to: day(last) }) : day(last),
  });
}

export function changeWords({ change: { verdict, now, before }, total, again, periods }: Numbers): string {
  if (periods.before === null) return numbersText.firstDay;
  if (verdict === 'few') return `${fill(numbersText.answered, { now: total.now.total, before: total.before.total })} ${again > total.now.total ? numbersText.fewNew : numbersText.fewHelp}`;
  return fill(numbersText.like, { now: percent(now), before: percent(before) });
}

const seconds = (count: number): string => fill(numbersText.seconds, { seconds: count });

/** Middle times as bars on one scale, each with a line where the time of its own test ends. */
export function Times({ times, name }: { times: Numbers['times']; name: (program: Program) => string | null }) {
  const most = 1.1 * Math.max(...times.map(({ program, now: { ms } }) => Math.max(TEST_SECONDS[program], inSeconds(ms ?? 0))));
  return <>{times.map(time => <Time key={time.program} {...time} most={most} name={name(time.program)} />)}</>;
}

function Time({ program, now, before, most, name }: { program: Program; most: number; name: string | null } & Pair<Middle>) {
  const gives = TEST_SECONDS[program];
  return <div class="Time">
    <p class="Time__name">{name ? <span>{name}</span> : null}{now.ms === null ? <span>{numbersText.timeFew}</span> : <b>{seconds(inSeconds(now.ms))}</b>}</p>
    {now.ms === null ? null : <span class="Time__line" aria-hidden="true" style={{ '--part': String(inSeconds(now.ms) / most), '--test': String(gives / most) }} />}
    <p class="Quiet">{fill(numbersText.gives, { seconds: gives })}{' '}{before.ms === null ? null : fill(numbersText.timeBefore, { seconds: inSeconds(before.ms) })}</p>
  </div>;
}

interface Found { traps: TrapCount[]; failed: boolean }
/** What was found, for a return to the page: it is there at once then. */
const found = new WeakMap<readonly Answered[], Map<string, Found>>();

/** Looks for the mistakes made more than once when the page is open. Null at first; answers that arrive leave the old result until there is a new one. */
export function useTraps(answers: readonly Answered[], name: string, inside: (answer: Answered) => boolean, index: TrainerIndex, pack: (skill: string) => Promise<TrainerPack>): Found | null {
  const [shown, setShown] = useState<{ name: string; found: Found } | null>(null);
  const known = found.get(answers)?.get(name);
  useEffect(() => {
    if (known) { setShown({ name, found: known }); return; }
    let going = true;
    const timer = setTimeout(() => {
      void findTraps(answers.filter(inside), index, pack, () => going).then(result => {
        if (!going) return;
        const kept = found.get(answers) ?? new Map<string, Found>();
        found.set(answers, kept);
        if (!result.failed) kept.set(name, result);
        setShown({ name, found: result });
      });
    });
    return () => { going = false; clearTimeout(timer); };
  }, [answers, name, index, pack]);
  return known ?? (shown?.name === name ? shown.found : null);
}

export function Mistakes({ result, index, now, onSheet }: { result: Found | null; index: TrainerIndex; now: number; onSheet?: (skill: string) => void }) {
  if (!result) return <p role="status">{numbersText.mistakesLooking}</p>;
  return <>
    {result.traps.length ? <ul class="Mistakes">{result.traps.map(({ skill, trap, words, fell, chances, last }) => <li key={`${skill} ${trap}`}>
      <Sentence item={{ id: `mistake-${skill}`, skill }} id={trap} words={words} />
      <p class="Quiet">{fill(daysBetween(last, now) < 2 ? numbersText.fellRecent : numbersText.fell, { fell, chances, day: dayWord(last, now) })}</p>
      {onSheet ? <button type="button" class="NumbersLink" onClick={() => onSheet(skill)}>{fill(numbersText.sheet, { skill: titleOf(index, skill) })}</button> : null}
    </li>)}</ul> : result.failed ? null : <p>{numbersText.mistakesNone}</p>}
    {result.failed ? <p>{numbersText.mistakesFailed}</p> : null}
  </>;
}
