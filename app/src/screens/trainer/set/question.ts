import { fill } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import { PLAIN_LIMIT } from '../../../trainer/grade';
import { fnv1a } from '../../../trainer/hash';
import type { Pick, TrainerIndex, TrainerItem, TrainerPack } from '../../../trainer/types';

export type Choice = Extract<TrainerItem['answer'], { kind: 'choice' }>['options'][number];

/**
 * The options in the order they are shown. It depends only on the set and the question, so a question that is resumed
 * shows them as before. The option's id comes first in the hash: last, it would leave only a few regular orders.
 */
export function optionOrder(set: string, item: TrainerItem): Choice[] {
  if (item.answer.kind !== 'choice') return [];
  const options = [...item.answer.options];
  if (item.answer.order === 'fixed') return options;
  const rank = new Map(options.map(({ id }) => [id, fnv1a(id + item.id + set)]));
  return options.sort((a, b) => rank.get(a.id)! - rank.get(b.id)!);
}

const packOf = (index: TrainerIndex, skill: string) => index.packs.find(({ skills }) => skills.includes(skill))?.id;

/** Loads the pack of the skill that comes next. One that does not load is asked for again when it is needed. */
export function loadAhead(index: TrainerIndex, pack: (group: string) => Promise<TrainerPack>, skill: string | undefined): void {
  const group = skill && packOf(index, skill);
  if (group) pack(group).catch(() => {});
}

/** Finds a question that was asked before, as it is now. Null when this copy of the app does not hold it. */
export const itemFinder = (index: TrainerIndex, pack: (group: string) => Promise<TrainerPack>) => async (skill: string, item: string): Promise<TrainerItem | null> => {
  const group = packOf(index, skill);
  return group === undefined ? null : (await pack(group)).items.find(({ id }) => id === item) ?? null;
};

export interface Items {
  /** The question, when its pack is loaded already. Null when the pack does not hold it. */
  ready(pick: Pick): TrainerItem | null | undefined;
  /** Loads the question's pack. Rejects when that fails, and asking again tries again. */
  load(pick: Pick): Promise<void>;
}

/** Keeps the loaded packs at hand, so that the next question of a loaded pack is there at once. Make a new one for a new index. */
export function createItems(index: TrainerIndex, pack: (group: string) => Promise<TrainerPack>): Items {
  const loaded = new Map<string, TrainerPack>();
  return {
    ready: pick => {
      const found = loaded.get(packOf(index, pick.skill) ?? '');
      return found && (found.items.find(({ id, rev }) => id === pick.item && rev === pick.rev) ?? null);
    },
    async load(pick) {
      const id = packOf(index, pick.skill) ?? '';
      loaded.set(id, await pack(id));
    },
  };
}

/** What to correct in an entry that was not taken as a number. */
export function numberProblem(entry: 'plain' | 'sat', text: string): string {
  const number = text.replace(/\u2212/g, '-');
  const limit = entry === 'plain' ? PLAIN_LIMIT : number.startsWith('-') ? 6 : 5;
  return number.length > limit && /^-?(?:\d+\.?\d*|\.\d+|\d+\/\d+)$/.test(number) ? fill(setText.tooLong, { limit }) : setText.notANumber;
}

/** The key as the shortcuts read it. While a Korean layout is on, a letter is known only by its physical key. */
export function shortcut({ key, code }: { key: string; code: string }): string {
  if (key === 'Enter' || code === 'Enter' || code === 'NumpadEnter') return 'enter';
  if (/^[\x21-\x7e]$/.test(key)) return key.toLowerCase();
  return /^(?:Key|Digit|Numpad)([A-Z0-9])$/.exec(code)?.[1].toLowerCase() ?? '';
}
