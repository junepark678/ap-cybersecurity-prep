import { useEffect, useState } from 'preact/hooks';
import type { TrainerIndex, TrainerPack, TrainerSheet } from '../../../trainer/types';

export type ReadPack = (group: string) => Promise<TrainerPack>;

/** The sheet of a skill, or null when its pack holds none. Rejects when the pack cannot be loaded. */
export async function loadSheet(index: TrainerIndex, pack: ReadPack, skill: string): Promise<TrainerSheet | null> {
  const group = index.packs.find(({ skills }) => skills.includes(skill));
  return group ? (await pack(group.id)).sheets.find(sheet => sheet.skill === skill) ?? null : null;
}

/** `sheet` is undefined until it is loaded, and null when there is none. */
export function useSheet(index: TrainerIndex, pack: ReadPack, skill: string): { sheet: TrainerSheet | null | undefined; failed: boolean; retry: () => void } {
  const [found, setFound] = useState<{ skill: string; sheet: TrainerSheet | null } | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let here = true;
    setFailed(false);
    loadSheet(index, pack, skill).then(sheet => { if (here) setFound({ skill, sheet }); }, () => { if (here) setFailed(true); });
    return () => { here = false; };
  }, [skill, attempt]);
  return { sheet: found?.skill === skill ? found.sheet : undefined, failed, retry: () => setAttempt(count => count + 1) };
}
