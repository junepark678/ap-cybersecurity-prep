import { Blocks, PlanBlocks, TRAINER_FIGURES, type BlocksProps, type PlanBlock } from '../../../render';
import type { TrainerItem } from '../../../trainer/types';

const FIGURES = { directory: TRAINER_FIGURES, inventory: {} };

/** What the blocks belong to: a question, or a focus sheet under an id of its own. */
export type Owner = Pick<TrainerItem, 'id' | 'skill'>;

/**
 * Blocks of a question or a sheet, drawn by the exam's renderers. The program decides the block set (ADR 0010 section 3.5). `id`
 * names the part within it.
 */
export function Content({ item, id, blocks }: { item: Owner; id: string; blocks: TrainerItem['stem'] }) {
  const scope = `${item.id}-${id}`;
  return item.skill.startsWith('cy-')
    ? <Blocks blocks={blocks as BlocksProps['blocks']} scope={scope} exam={TRAINER_FIGURES} />
    : <PlanBlocks blocks={blocks as readonly PlanBlock[]} scope={scope} figures={FIGURES} />;
}

/** One sentence, such as the feedback of an option. It can hold formulas. */
export const Sentence = ({ item, id, words }: { item: Owner; id: string; words: string }) =>
  <Content item={item} id={id} blocks={[{ type: 'paragraph', text: words }]} />;
