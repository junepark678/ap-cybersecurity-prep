import { fill } from '../../../text/trainer';
import { syncDetails, syncStates, syncText } from '../../../text/trainer-sync';
import type { SyncSetup, SyncView } from './setup';

/** What a message's button does. `open` leads to the Sync page and is not shown there. */
export type Act = 'retry' | 'choose' | 'details' | 'open';
export interface Message {
  state: keyof typeof syncStates;
  words: string;
  short: string;
  action?: { act: Act; name: string };
  /** The learner has to know, so Start says it as well. */
  attention: boolean;
  /** What the words were filled with, for a screen that words the state itself: the other device, how many, and when it last answered. */
  about?: { name: string | null; count?: number; at?: number };
}

const DAY = 86_400_000;
/** The Trainer was first built on this day, so no build of it is older. A clock before it is wrong. */
const FIRST_BUILD = Date.UTC(2026, 11, 25);
const LATE = 5 * 60_000;

// Made when one is wanted: the first formatters of a page took 29 ms of each start in Chromium at 4x slowdown.
export const timeOnly = (t: number): string => new Date(t).toLocaleTimeString(undefined, { timeStyle: 'short' });
const dayAndTime = (t: number): string => new Date(t).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
const midnight = (t: number): number => new Date(t).setHours(0, 0, 0, 0);

export function when(t: number, now: number): string {
  const days = Math.round((midnight(now) - midnight(t)) / DAY);
  return days === 0 ? fill(syncText.today, { time: timeOnly(t) })
    : days === 1 ? fill(syncText.yesterday, { time: timeOnly(t) }) : dayAndTime(t);
}

/**
 * What is true now, the most pressing first (section 3.7). "Up to date" and "in a moment" are said only when nothing
 * else is.
 */
export function messages(view: SyncView, platform: SyncSetup['platform'], now: number): Message[] {
  const { pass, review } = view;
  const found: Message[] = [];
  const say = (state: Message['state'], act?: Act, attention = !!act, values: Record<string, string | number> = {}, about?: Message['about']): void => {
    const { words, short, action } = syncStates[state] as { words: string; short: string; action?: string };
    found.push({ state, words: fill(words, values), short, attention, ...(about ? { about } : {}), ...(act && action ? { action: { act, name: action } } : {}) });
  };

  if (view.unsaved) say('unsaved', 'retry');
  if (review) say('review', 'open');
  else if (!pass) say('checking');
  else if (pass.folder === 'off') say('off');
  else if (pass.folder === 'no-permission' || pass.error === 'no-permission') {
    if (platform === 'android') say('withdrawn', 'choose');
    else say('denied', 'choose');
  } else if (pass.folder === 'missing' || pass.error === 'missing') say('missing', 'choose');
  else if (pass.error && view.ownStorage) say('ownStorage', 'details');
  else if (pass.error || pass.folder === 'read-only') say('unwritten', 'details');

  if (now < FIRST_BUILD || (view.lastOwn !== null && now < view.lastOwn - LATE)) say('clock', undefined, true);
  if (pass && !review && pass.folder !== 'off') {
    if (pass.unsynced && !pass.error) say('unsynced');
    for (const { name, gap } of pass.devices) if (gap) say(gap === 1 ? 'gapOne' : 'gap', undefined, false, { name: name ?? syncText.another, count: gap }, { name, count: gap });
    if (pass.newer) say('newer');
    if (!found.length && view.waiting) say('waiting');
    // Lines held here that the folder lacks: it is not whole, though nothing is wrong and nothing is asked of the learner.
    if (!found.length && pass.lacking.length) {
      const name = pass.devices.find(({ dev }) => dev === pass.lacking[0])?.name ?? null;
      say(pass.lacking.length === 1 ? 'lacks' : 'lacksMany', undefined, false, { name: name ?? syncText.another, count: pass.lacking.length }, { name, count: pass.lacking.length });
    }
    if (!found.length) {
      // Who answered last is in the desktop's list of devices. The phone says it beside the state, from `about`.
      const last = pass.devices.reduce<{ name: string | null; t: number } | null>((best, { name, lastAnswer }) =>
        lastAnswer !== null && lastAnswer > (best?.t ?? 0) ? { name, t: lastAnswer } : best, null);
      say('ready', undefined, false, {}, last ? { name: last.name, at: last.t } : undefined);
    }
  }
  return found;
}

/** The states in which what the folder holds is not to be had. */
const NOT_READY: readonly Message['state'][] = ['review', 'checking', 'off', 'withdrawn', 'denied', 'missing'];

/** What the Sync page says of a folder that cannot be read, or undefined for one that can. */
export const folderTrouble = (view: SyncView, platform: SyncSetup['platform'], now: number): Message | undefined =>
  messages(view, platform, now).find(({ state }) => NOT_READY.includes(state));

/** The sentences behind Details, for a pass that failed. */
export function details({ pass, ownStorage }: SyncView, now: number): string[] {
  if (!pass) return [];
  const code = pass.folder === 'read-only' ? 'read-only' : pass.error;
  return [
    code === 'read-only' || code === 'no-space' ? syncDetails[code] : syncDetails.io,
    ownStorage ? syncDetails.notImported : syncDetails.safe,
    pass.passedAt === null ? syncDetails.never : fill(syncDetails.last, { when: when(pass.passedAt, now) }),
  ];
}
