import type { Destination } from '../screens/trainer';

/** Where the Trainer is: one of its destinations, or the running set. */
export type Place = Destination | 'set';

/**
 * The Trainer's own history. `back` is the one way back for the browser, Android's Back (#543) and Escape: from the
 * set to where it was opened, from a destination to Start, and from Start out to Home where there is one.
 */
export interface TrainerNav {
  place(): Place;
  go(place: Place): void;
  /** False when there is nothing left to go back to, so the system may close the app. */
  back(): boolean;
  canGoBack(): boolean;
  subscribe(listener: () => void): () => void;
}

export function createTrainerNav(leave?: () => void): TrainerNav {
  let trail: Place[] = [];
  let left = false;
  const listeners = new Set<() => void>();
  const move = (next: Place[]) => { trail = next; for (const listener of [...listeners]) listener(); };
  const nav: TrainerNav = {
    place: () => trail[trail.length - 1] ?? 'start',
    go(place) {
      if (place === nav.place()) return;
      move(place === 'start' ? [] : place === 'set' ? [...trail, place] : [place]);
    },
    back() {
      if (trail.length) move(trail.slice(0, -1));
      else if (nav.canGoBack()) { left = true; leave!(); }
      else return false;
      return true;
    },
    canGoBack: () => trail.length > 0 || (!!leave && !left),
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
  };
  return nav;
}

/**
 * Sends the browser's Back and Escape to `nav.back`. While there is somewhere to go back to, the page holds one extra
 * entry in the browser's history, so Back stays in the Trainer; the entry is taken away again when there is not.
 */
export function bindBack(nav: TrainerNav, win: Window = window): () => void {
  const held = () => !!(win.history.state as { trainer?: boolean } | null)?.trainer;
  let dropping = false;
  const settle = () => {
    if (nav.canGoBack() && !held()) win.history.pushState({ trainer: true }, '');
    else if (!nav.canGoBack() && held() && !dropping) { dropping = true; win.history.back(); }
  };
  const onPop = () => {
    // Our own step back has arrived, or the reader went forward onto the entry. Anything else is Back.
    if (dropping) dropping = false;
    else if (!held()) nav.back();
    settle();
  };
  const onKey = (event: KeyboardEvent) => {
    if (event.defaultPrevented || event.repeat || (event.key !== 'Escape' && event.code !== 'Escape')) return;
    if (nav.back()) event.preventDefault();
  };
  win.addEventListener('popstate', onPop);
  win.document.addEventListener('keydown', onKey);
  const stop = nav.subscribe(settle);
  settle();
  return () => {
    stop();
    win.removeEventListener('popstate', onPop);
    win.document.removeEventListener('keydown', onKey);
    if (held() && !dropping) win.history.back();
  };
}
