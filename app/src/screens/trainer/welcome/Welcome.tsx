import type { ComponentChildren } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill, trainerText } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import { nextText } from '../../../text/trainer-next';
import { syncText } from '../../../text/trainer-sync';
import { hasPrefs, prefsChange, type NewPrefs } from '../../../trainer/prefs';
import type { LearnerState, Line, Prefs, Program, TrainerIndex } from '../../../trainer/types';
import { Programs } from '../goals/Programs';
import { Page } from '../layout';
import type { Choice } from '../start/choice';
import { outlook, startWords } from '../start/plan';
import { SetButton, switchHead } from '../start/StartScreen';
import { holdings, type SyncSetup } from '../sync/setup';
import { useSync } from '../sync/SyncNotice';
import { placementLength } from './placement';
import './Welcome.css';

/** Records that say nothing about whether the learner has begun. Mock exams are taken in before the first set. */
const BEFORE = new Set(['device', 'prefs', 'evidence', 'sheet']);
/** No set was ever begun, here or on a device whose records have arrived. */
export const isNew = (lines: readonly Line[], state: LearnerState): boolean =>
  lines.every(({ type }) => BEFORE.has(type)) && !state.seen.size && !state.openSets.size && !state.recent.length;

/** Whether `lines` hold any progress, or any that device `dev` made. */
export const hasProgress = (lines: readonly Line[], dev?: string): boolean =>
  lines.some(line => line.type !== 'device' && line.type !== 'prefs' && (dev === undefined || line.dev === dev));

/**
 * The devices whose progress this one now has, while it has made none of its own: for the line on Start after a join.
 * Empty when nothing has arrived, or when there was something here before.
 */
export function arrivedFrom(lines: readonly Line[], dev: string): string[] {
  if (hasProgress(lines, dev)) return [];
  const from = new Set(lines.filter(({ type }) => !BEFORE.has(type)).map(line => line.dev));
  return holdings(lines.filter(line => from.has(line.dev))).map(({ name }) => name ?? syncText.another);
}

/** What the learner has chosen on the first page and has not begun with. The host holds it, so that it outlasts a
 * visit to Sync; `held` while there, since the goals of the other device come first. `tried` is what is being saved or
 * could not be. */
export interface Asked { prefs: Prefs | null; tried: { prefs: Prefs; change: NewPrefs } | null; held: boolean }

export interface WelcomeProps {
  state: LearnerState; index: TrainerIndex; lines: readonly Line[]; now: number;
  /** What is asked, for a learner with these goals: a choice can have been made on the grid already. */
  choice(state: LearnerState): Choice;
  /** The programs this copy of the app has questions for. */
  programs: readonly Program[];
  asked: Asked;
  sync: SyncSetup | null;
  /** How many finished mock exams are not used yet. */
  mocks: number;
  notice?: ComponentChildren;
  /** Next up is on: the first button leads to the first question, and no set is spoken of. */
  nextUp?: boolean;
  /** Moves the switch of Next up. */
  onSwitch?: (on: boolean) => void;
  /** Saves a change of the goals. Rejects when it could not be. */
  onSave(change: NewPrefs): Promise<unknown>;
  /** `save` runs first and may reject. Then a set starts. */
  onStart(save: () => Promise<unknown>): void;
  /** The same for placement. Without a program it is the page of placement that opens, to choose one. */
  onPlacement(program: Program | null, save: () => Promise<unknown>): void;
  onOpen(place: 'join' | 'sync' | 'mocks'): void;
}

/**
 * Start for a learner who has not begun. It is one page and asks for nothing: either button leads to a question. What is
 * chosen here is written only as the learner goes on, so that nothing competes with the goals of another device.
 */
export function Welcome({ state, index, lines, choice, now, programs, asked, sync, mocks, notice, nextUp = false, onSwitch, onSave, onStart, onPlacement, onOpen }: WelcomeProps) {
  const view = useSync(sync);
  const inUse = !!view && !view.review && !!view.pass && view.pass.folder !== 'off';
  // The first look at the folder takes a moment, and may bring the goals along.
  const unknown = !!view && !view.review && !view.pass;
  // What the folder was last seen to hold. While something is wrong with it, the notice says what.
  const empty = inUse && view.pass!.folder === 'ready' && view.pass!.passedAt !== null && !view.pass!.error;
  // A folder that holds no goals yet brings none to wait for. Those that arrive later take the place of what is asked here.
  const asks = !hasPrefs(lines) && !unknown;
  const [, redraw] = useState(0);
  const prefs = (asks ? asked.prefs : null) ?? state.prefs;
  const on = programs.filter(program => prefs.programs[program].on);

  const save = async () => {
    if (!asks || !asked.prefs) return;
    const chosen = asked.prefs;
    // What failed before goes along with the next change, so that one starts from there. With nothing new, it is tried again itself.
    const change = prefsChange(asked.tried?.prefs ?? state.prefs, chosen) ?? asked.tried?.change;
    if (change) {
      asked.tried = { prefs: chosen, change };
      await onSave(change);
      asked.tried = null;
    }
    if (asked.prefs === chosen) asked.prefs = null;
  };
  // Whoever goes on another way, such as by a skill's page, keeps the choice as well. Only on the way to Sync does it wait.
  const latest = useRef(save);
  latest.current = save;
  useEffect(() => {
    asked.held = false;
    return () => { if (!asked.held) void latest.current().catch(() => {}); };
  }, []);

  const row = (words: string, why: string | null, open: () => void) => <li class="SettingsRow"><button type="button" class="WelcomeRow" onClick={open}>
    <span>{words}{why ? <span class="WelcomeRow__why">{why}</span> : null}</span><Icon icon="chevron-right" />
  </button></li>;
  const ways = <>
    {inUse ? row(goalsText.waitingFolder, null, () => onOpen('sync')) : null}
    {view && !inUse ? row(goalsText.elsewhere, goalsText.elsewhereWhy, () => onOpen('join')) : null}
    {mocks ? row(goalsText.mocks, goalsText.mocksWhy, () => onOpen('mocks')) : null}
  </>;
  const then = { ...state, prefs }, words = startWords(outlook(then, index, now, choice(then)), prefs.minutes);
  const one = on.length === 1 ? on[0] : null;
  const holds = one ? fill(goalsText.placementHolds, { count: placementLength(index, one) })
    : fill(goalsText.placementHoldsAny, { count: Math.max(0, ...on.map(program => placementLength(index, program))) });

  return <Page title={trainerText.area} class="TrainerStart Welcome" {...onSwitch ? switchHead(nextUp, onSwitch) : {}} notice={notice} action={words ? <>
    <div class="SetBlock SetBlock--main"><SetButton words={nextUp ? { action: nextText.start, holds: nextText.startHolds, name: `${nextText.start} ${nextText.startHolds}` } : words} onClick={() => onStart(save)} /></div>
    <div class="SetBlock"><SetButton words={{ action: goalsText.placement, holds, name: `${goalsText.placement}: ${holds}` }} onClick={() => onPlacement(one, save)} /></div>
  </> : <p>{goalsText.noneOn}</p>}>
    <p>{nextUp ? nextText.lead : goalsText.lead}</p>
    {empty ? <section aria-labelledby="welcome-waiting" class="Welcome__waiting">
      <h2 id="welcome-waiting">{goalsText.waitingTitle}</h2>
      <p>{goalsText.waiting}</p>
      <p>{goalsText.waitingGoOn}</p>
    </section> : null}
    {view || mocks ? <ul class="TrainerList Welcome__ways">
      {ways}
    </ul> : null}
    {asks ? <Programs programs={programs} prefs={prefs} now={now} asked onChange={next => { asked.prefs = next(asked.prefs ?? state.prefs); redraw(count => count + 1); }} /> : null}
  </Page>;
}
