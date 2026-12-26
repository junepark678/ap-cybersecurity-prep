import type { Destination, GoalsPlace, ProgressPlace, SheetPlace } from '../screens/trainer';

/** Where the Trainer is: one of its destinations, a page opened from one, the Sync page, the dropped packs, the
 * licences, the grid that chooses skills (#675) or the running set. `join` is the Sync page as a new learner meets it, which leads back to Start once a folder is in use. */
export type Place = Destination | ProgressPlace | GoalsPlace | SheetPlace | 'sync' | 'packs' | 'licences' | 'join' | 'choose' | 'set';
const DESTINATIONS: readonly Place[] = ['start', 'skills', 'sheets', 'progress', 'settings'];
export const isDestination = (place: Place): boolean => DESTINATIONS.includes(place);
/**
 * A set and its end are one stop: Back never leads into a set that is over, nor to the end of an earlier one. The page
 * that begins a focus session is the same stop, so Back does not offer to begin it again.
 */
const isSitting = (place: Place): boolean => place === 'set' || place === 'focus' || place.startsWith('summary/');
/** What a set takes out of the way as it opens: also the grid that began it. Opening the grid from a question keeps the question to go back to. */
const endsWithSet = (place: Place): boolean => isSitting(place) || place === 'choose';

/**
 * The Trainer's own history. `back` is the one way back for the browser, Android's Back (#543) and Escape: from the
 * set or a page to where it was opened, from a destination to Start, and from Start out to Home where there is one.
 */
export interface TrainerNav {
  place(): Place;
  go(place: Place): void;
  /** False when there is nothing left to go back to, so the system may close the app. */
  back(): boolean;
  canGoBack(): boolean;
  /** Asks `handler` before each step back; true means it dealt with it and the Trainer stays. Returns how to take it away. */
  intercept(handler: () => boolean): () => void;
  subscribe(listener: () => void): () => void;
}

export function createTrainerNav(leave?: () => void): TrainerNav {
  let trail: Place[] = [];
  let left = false;
  let guard: (() => boolean) | null = null;
  const listeners = new Set<() => void>();
  const move = (next: Place[]) => { trail = next; for (const listener of [...listeners]) listener(); };
  const nav: TrainerNav = {
    place: () => trail[trail.length - 1] ?? 'start',
    go(place) {
      if (place === nav.place()) return;
      move(place === 'start' ? [] : isDestination(place) ? [place] : [...isSitting(place) ? trail.filter(at => !endsWithSet(at)) : trail, place]);
    },
    back() {
      if (guard?.()) return true;
      if (trail.length) move(trail.slice(0, -1));
      else if (nav.canGoBack()) { left = true; leave!(); }
      else return false;
      return true;
    },
    canGoBack: () => trail.length > 0 || (!!leave && !left),
    intercept(handler) { guard = handler; return () => { if (guard === handler) guard = null; }; },
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
  };
  return nav;
}

const held = (win: Window): boolean => !!(win.history.state as { trainer?: boolean } | null)?.trainer;

/**
 * What a window remembers between one binding and the next. Taking the entry away is a step back that arrives later,
 * perhaps when the Trainer has been closed and opened again, so the window listens for it, not the binding.
 */
interface WindowSteps { dropping: boolean; bound: { back(): void; settle(): void } | null }
const windows = new WeakMap<Window, WindowSteps>();
function stepsOf(win: Window): WindowSteps {
  let steps = windows.get(win);
  if (!steps) {
    const made: WindowSteps = steps = { dropping: false, bound: null };
    windows.set(win, made);
    win.addEventListener('popstate', () => {
      // Our own step back has arrived, or the reader went forward onto the entry. Anything else is Back.
      if (made.dropping) made.dropping = false;
      else if (!held(win)) made.bound?.back();
      made.bound?.settle();
    });
  }
  return steps;
}

/**
 * Sends the browser's Back and Escape to `nav.back`. While there is somewhere to go back to, the page holds one extra
 * entry in the browser's history, so Back stays in the Trainer; the entry is taken away again when there is not.
 */
export function bindBack(nav: TrainerNav, win: Window = window): () => void {
  const steps = stepsOf(win);
  const drop = () => { if (held(win) && !steps.dropping) { steps.dropping = true; win.history.back(); } };
  const settle = () => {
    if (!nav.canGoBack()) drop();
    else if (!held(win)) win.history.pushState({ trainer: true }, '');
  };
  const onKey = (event: KeyboardEvent) => {
    if (event.defaultPrevented || event.repeat || (event.key !== 'Escape' && event.code !== 'Escape')) return;
    if (nav.back()) event.preventDefault();
  };
  const bound = { back: () => { nav.back(); }, settle };
  steps.bound = bound;
  win.document.addEventListener('keydown', onKey);
  const stop = nav.subscribe(settle);
  settle();
  return () => {
    stop();
    if (steps.bound === bound) steps.bound = null;
    win.document.removeEventListener('keydown', onKey);
    drop();
  };
}
