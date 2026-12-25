// The saved draft of the open question (ADR 0010 section 3.6): which question is on screen and what was typed, so that an
// interrupted set comes back as it was. It is never synced, and it is not an answer: once the log holds one for its set
// and item, the draft is dropped.
import type { AnswerEvent } from '../content/generated/trainer-event';
import type { PrivateStore } from '../native/types';
import { asciiJson, readPrivate } from './log';
import type { EventLog, Pick } from './types';

const PATH = 'trainer/draft.json';

/** `item` is null while the set shows no question: a focus session at a sheet, or asking whether to go on (#533). */
export type Draft = {
  set: string;
  /** The option chosen or the text typed; null while there is neither. */
  given: string | null;
} & (Pick | { item: null });

function parse(text: string): Draft | null {
  try {
    const value = JSON.parse(text) as Partial<Pick & Draft> | null;
    const asked = value && [value.item, value.skill, value.why].every(field => typeof field === 'string') && Number.isInteger(value.rev);
    if (value && (asked || value.item === null) && typeof value.set === 'string'
      && (value.given === null || typeof value.given === 'string')) return value as Draft;
  } catch { /* Empty, or cut off by a kill during the write. */ }
  return null;
}

const answered = (log: EventLog, draft: Draft): boolean => log.lines().some(line => {
  // Only a line that mentions the set is parsed: a long log holds very many answers.
  if (line.v !== 1 || line.type !== 'answer' || !line.raw.includes(draft.set)) return false;
  const answer = JSON.parse(line.raw) as AnswerEvent;
  return answer.set === draft.set && answer.item === draft.item;
});

export function draftFile(store: PrivateStore) {
  let tail: Promise<unknown> = Promise.resolve();
  /** One at a time, in the order asked for: a slow write cannot land after a newer one, nor a clear after a later save. */
  const queue = <T>(job: () => Promise<T>): Promise<T> => {
    const run = tail.then(job);
    tail = run.catch(() => {});
    return run;
  };
  return {
    /** Null clears it. The text is taken now, not when its turn comes. */
    save(draft: Draft | null): Promise<void> {
      const text = draft ? `${asciiJson(draft)}\n` : '';
      return queue(() => store.replace(PATH, text));
    },
    /** The draft as it stands, answered or not, dropping nothing: the time it counted still holds after the answer. */
    peek: (): Promise<Draft | null> => queue(async () => parse(await readPrivate(store, PATH))),
    /** The draft to come back to, or null. One whose question was answered is cleared. */
    load: (log: EventLog): Promise<Draft | null> => queue(async () => {
      const draft = parse(await readPrivate(store, PATH));
      if (!draft || !answered(log, draft)) return draft;
      // If this fails the next start drops it again.
      await store.replace(PATH, '').catch(() => {});
      return null;
    })
  };
}
