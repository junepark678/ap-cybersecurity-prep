import type { ComponentChildren } from 'preact';
import { fill, programNames } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import type { OpenSet, Program, TrainerIndex } from '../../../trainer/types';
import { Button } from '../layout';
import { dayName } from '../skills/days';
import type { History } from '../skills/history';
import { SubPage } from '../skills/SubPage';
import { lastPlacement, placementLength } from '../welcome/placement';

/** Placement, for each program in use: begin it, go on with it, or read what the last one found. */
export function PlacementPage({ index, programs, open, history, now, notice, onStart, onSummary, onBack }: {
  index: TrainerIndex; programs: readonly Program[];
  /** The set this device can go on with. Undefined for the moment until that is known. */
  open: OpenSet | null | undefined;
  history: History; now: number; notice?: ComponentChildren;
  onStart(program: Program): void; onSummary(set: string): void; onBack(): void;
}) {
  return <SubPage title={goalsText.placement} class="GoalsPage" onBack={onBack} notice={notice}>
    {/* Nothing to tap yet, as on Start. It is the same page, so that its heading keeps focus. */}
    {open === undefined ? null : <><p>{programs.length ? goalsText.placementLead : goalsText.placementNone}</p>
    {programs.length ? <p class="GoalsPage__quiet">{goalsText.placementCounts}</p> : null}
    {programs.map(program => {
      const running = open?.plan.mode === 'placement' && open.plan.program === program ? open : null;
      const last = lastPlacement(history, program), of = placementLength(index, program);
      const name = programNames[program];
      return <section key={program} aria-labelledby={`placement-${program}`}>
        <h2 id={`placement-${program}`}>{name}</h2>
        <p class="GoalsPage__quiet">{running ? fill(goalsText.placementProgress, { count: running.done.length, of })
          : last ? fill(goalsText.placementLast, { when: dayName(last.t, now), count: last.count, of })
          : fill(goalsText.placementHolds, { count: of })}</p>
        <div class="GoalsPage__buttons">
          <Button variant={programs.length === 1 ? 'primary' : 'quiet'} onClick={() => onStart(program)}>
            {running ? goalsText.placementResume : goalsText.placementStart}{programs.length > 1 ? <span class="Hidden">{` ${fill(goalsText.placementOf, { program: name })}`}</span> : null}
          </Button>
          {last && !running ? <Button onClick={() => onSummary(last.set)}>{goalsText.placementView}</Button> : null}
        </div>
      </section>;
    })}</>}
  </SubPage>;
}
