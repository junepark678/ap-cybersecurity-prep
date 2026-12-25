// The bank with the dropped packs in it (ADR 0010 section 3.5). A dropped pack has no index, so its pool entries are
// built from its items. Nothing else of the bank changes. Their ids, which begin with `x-`, are what tells them apart.
import type { PoolEntry, TrainerIndex, TrainerPack } from '../content/generated/trainer';

const LEVEL: Record<string, PoolEntry['d']> = { easy: 'e', medium: 'm', hard: 'h' };

export function withPacks(base: TrainerIndex, dropped: readonly TrainerPack[]): TrainerIndex {
  const items = dropped.flatMap(pack => pack.items);
  if (!items.length) return base;
  const pools = { ...base.pools };
  const packs = base.packs.map(pack => ({ ...pack, skills: [...pack.skills] }));
  for (const { skill, id, rev, difficulty, est_seconds } of items) {
    pools[skill] = [...pools[skill] ?? [], { id, rev, d: LEVEL[difficulty], s: est_seconds }];
    if (packs.some(pack => pack.skills.includes(skill))) continue;
    // A skill that no built-in question belongs to: its group gets an entry without a file.
    const { group, program } = base.skills.find(found => found.id === skill)!;
    const entry = packs.find(pack => pack.id === group);
    if (entry) entry.skills.push(skill);
    else packs.push({ id: group, program, file: '', hash: '', skills: [skill] });
  }
  return { ...base, pools, packs };
}

export interface Bank {
  index(): TrainerIndex;
  /** The questions of a group: the built-in ones, and the dropped ones of its skills. */
  pack(group: string): Promise<TrainerPack>;
  /** Called after the dropped packs changed, and so the index. */
  subscribe(listener: () => void): () => void;
  drop(packs: readonly TrainerPack[]): void;
}

/** `load` reads a built-in group pack. */
export function createBank(base: TrainerIndex, load: (group: string) => Promise<TrainerPack>): Bank {
  let dropped: readonly TrainerPack[] = [];
  let index: TrainerIndex = base;
  const listeners = new Set<() => void>();
  return {
    index: () => index,
    async pack(group) {
      const skills = new Set(index.packs.find(pack => pack.id === group)?.skills);
      const added = dropped.flatMap(pack => pack.items).filter(item => skills.has(item.skill));
      if (!added.length) return load(group);
      const built = base.packs.some(pack => pack.id === group) ? await load(group) : null;
      return { format: 1, id: group, items: [...built?.items ?? [], ...added] as TrainerPack['items'], sheets: built?.sheets ?? [] };
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },
    drop(packs) {
      if (packs.length === dropped.length && packs.every((pack, i) => pack === dropped[i])) return;
      dropped = packs;
      index = withPacks(base, dropped);
      for (const listener of [...listeners]) listener();
    },
  };
}
