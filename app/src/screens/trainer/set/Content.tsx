import { Blocks, PlanBlocks, TRAINER_FIGURES, type BlocksProps, type PlanBlock } from '../../../render';
import type { TrainerItem } from '../../../trainer/types';

const FIGURES = { directory: TRAINER_FIGURES, inventory: {} };

/** Blocks of a question, drawn by the exam's renderers. The program decides the block set (ADR 0010 section 3.5). */
export function Content({ item, part, blocks }: { item: TrainerItem; part: string; blocks: TrainerItem['stem'] }) {
  const scope = `${item.id}-${part}`;
  return item.skill.startsWith('cy-')
    ? <Blocks blocks={blocks as BlocksProps['blocks']} scope={scope} exam={TRAINER_FIGURES} />
    : <PlanBlocks blocks={blocks as readonly PlanBlock[]} scope={scope} figures={FIGURES} />;
}

/** One sentence of a question, such as the feedback of an option. It can hold formulas. */
export const Sentence = ({ item, part, words }: { item: TrainerItem; part: string; words: string }) =>
  <Content item={item} part={part} blocks={[{ type: 'paragraph', text: words }]} />;
