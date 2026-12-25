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

export interface Items {
  /** The question, when its pack is loaded already. Null when the pack does not hold it. */
  ready(pick: Pick): TrainerItem | null | undefined;
  /** Loads the question's pack. Rejects when that fails, and asking again tries again. */
  load(pick: Pick): Promise<void>;
}

/** Keeps the loaded packs at hand, so that the next question of a loaded pack is there at once. */
export function createItems(index: TrainerIndex, pack: (group: string) => Promise<TrainerPack>): Items {
  const loaded = new Map<string, TrainerPack>();
  const packOf = ({ skill }: Pick) => index.packs.find(({ skills }) => skills.includes(skill))?.id ?? '';
  return {
    ready: pick => {
      const found = loaded.get(packOf(pick));
      return found && (found.items.find(({ id, rev }) => id === pick.item && rev === pick.rev) ?? null);
    },
    async load(pick) {
      const id = packOf(pick);
      loaded.set(id, await pack(id));
    },
  };
}

/** The key as the shortcuts read it. While a Korean layout is on, a letter is known only by its physical key. */
export function shortcut({ key, code }: { key: string; code: string }): string {
  if (key === 'Enter' || code === 'Enter' || code === 'NumpadEnter') return 'enter';
  if (/^[\x21-\x7e]$/.test(key)) return key.toLowerCase();
  return /^(?:Key|Digit|Numpad)([A-Z0-9])$/.exec(code)?.[1].toLowerCase() ?? '';
}
