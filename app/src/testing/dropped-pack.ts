// A synthetic dropped pack for the tests: what `apcy trainer pack` writes, with nothing real in it.
import type { TrainerItem, TrainerPack } from '../content/generated/trainer';

const paragraph = (text: string) => [{ type: 'paragraph', text }];

/** One choice question of the pack `pack`, numbered `n`, with `a` right. */
export function droppedItem(pack = 'mine', n = 1, skill = 'cy-1-1', over: Partial<Record<keyof TrainerItem, unknown>> = {}): TrainerItem {
  const cy = skill.startsWith('cy-');
  return {
    skill, id: `x-${pack}-${String(n).padStart(3, '0')}`, rev: 1, difficulty: 'medium', est_seconds: 60,
    tags: cy ? { lo: ['1.1.A'], code: '2.A' } : { lo: [], code: null },
    passage: null,
    stem: paragraph(`Made-up question ${n} of the ${pack} pack. Which answer is the first one?`),
    answer: {
      kind: 'choice', order: 'shuffle',
      options: (['a', 'b', 'c', 'd'] as const).map((id, i) => ({
        id, correct: i === 0, content: paragraph(`The ${['first', 'second', 'third', 'fourth'][i]} answer`),
        feedback: i === 0 ? 'This is the one that was asked for.' : 'Another one was asked for.',
        ...(i === 1 ? { trap: 'second-for-first' } : {}),
      })),
    },
    explanation: paragraph('The question asks for the first answer.'),
    origin: { kind: 'authored', author: 'synthetic' },
    check: { kind: 'blind' },
    ...over,
  } as TrainerItem;
}

export const droppedPack = (id = 'mine', items: TrainerItem[] = [droppedItem(id)]): TrainerPack =>
  ({ format: 1, id, items: items as TrainerPack['items'], sheets: [] });
