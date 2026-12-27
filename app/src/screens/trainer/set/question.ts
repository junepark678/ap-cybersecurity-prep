import { figureUrl, TRAINER_FIGURES } from '../../../render';
import { fill } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import { PLAIN_LIMIT } from '../../../trainer/grade';
import { fnv1a } from '../../../trainer/hash';
import type { Coming } from '../../../trainer/set';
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

/** The letter of the choice at a place on the screen, the first being A. The ids of the options stay out of sight. */
export const choiceLetter = (index: number): string => String.fromCharCode(65 + index);

const packOf = (index: TrainerIndex, skill: string) => index.packs.find(({ skills }) => skills.includes(skill))?.id;

/** Finds a question that was asked before, as it is now. Null when this copy of the app does not hold it. */
export const itemFinder = (index: TrainerIndex, pack: (skill: string) => Promise<TrainerPack>) => async (skill: string, item: string): Promise<TrainerItem | null> => {
  const held = packOf(index, skill);
  return held === undefined ? null : (await pack(held)).items.find(({ id }) => id === item) ?? null;
};

/** The longest a question waits for a drawing. Then it is shown without it, and the drawing takes its place when it comes. */
const DRAWING_MS = 3000;

/** The drawings of a question, loaded. One that is not there resolves too: the page then shows its words. */
const drawings = (item: TrainerItem): Promise<HTMLImageElement>[] => item.stem.flatMap(block => {
  const url = block.type === 'figure' && figureUrl(TRAINER_FIGURES, block.src);
  return url ? [new Promise<HTMLImageElement>(done => {
    const image = new Image();
    image.onload = image.onerror = () => done(image);
    setTimeout(() => done(image), DRAWING_MS);
    image.src = url;
  })] : [];
});

export interface Items {
  /** The question, when its pack and its drawings are loaded already. Null when the pack does not hold it. */
  ready(pick: Pick): TrainerItem | null | undefined;
  /** Loads the question's pack and its drawings. Rejects when that fails, and asking again tries again. */
  load(pick: Pick): Promise<void>;
  /** Loads what comes next, a question or the pack of a sheet. What does not load is asked for again when it is needed. */
  ahead(coming: Coming | null): void;
}

/** Keeps the loaded packs at hand, so that the next question of a loaded pack is there at once. Make a new one for a new index. */
export function createItems(index: TrainerIndex, pack: (skill: string) => Promise<TrainerPack>): Items {
  const loaded = new Map<string, TrainerPack>();
  /** Held, so that the page has their size at once: with none, the choices would jump down when a drawing comes. */
  const drawn = new Map<TrainerItem, HTMLImageElement[]>();
  const find = (pick: Pick) => {
    const found = loaded.get(packOf(index, pick.skill) ?? '');
    return found && (found.items.find(({ id, rev }) => id === pick.item && rev === pick.rev) ?? null);
  };
  async function load(pick: Pick): Promise<void> {
    const id = packOf(index, pick.skill) ?? '';
    loaded.set(id, await pack(id));
    const item = find(pick);
    if (item) drawn.set(item, await Promise.all(drawings(item)));
  }
  const ready = (pick: Pick) => {
    const item = find(pick);
    return item?.stem.some(({ type }) => type === 'figure') && !drawn.has(item) ? undefined : item;
  };
  return {
    load, ready,
    ahead(coming) {
      if (!coming || (coming.pick && ready(coming.pick) !== undefined)) return;
      (coming.pick ? load(coming.pick) : pack(packOf(index, coming.skill) ?? '')).catch(() => {});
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
