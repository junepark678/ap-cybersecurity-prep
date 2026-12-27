import { useMemo } from 'preact/hooks';
import { strikeKeys, useStrikeKeys } from '../screens/trainer';
import { bindAction, useShortcuts } from './keys';

const ROWS = ['eliminateA', 'eliminateB', 'eliminateC', 'eliminateD'] as const;

function Keys({ question }: { question: string }) {
  const shortcuts = useMemo(() => {
    const available = () => strikeKeys.question() !== null;
    return [
      bindAction('eliminator', { available, run: () => strikeKeys.press('mode') }),
      ...ROWS.map((id, place) => bindAction(id, { available, run: () => strikeKeys.press(place) })),
    ];
  }, []);
  useShortcuts(shortcuts, question);
  return null;
}

/**
 * The exam's keys for striking a choice out, in the Trainer (#714): the same bindings of the generated keymap
 * (UI-KEY-08, UI-KEY-09), through the shell's one key dispatcher, so that they follow its rules in both places: the
 * layout, a held key, a dialog, and the Control + comma fallback. As in a plan sitting (`PlanRegionKeys`), the
 * dispatcher is there only while it has something to do: while a question with choices waits for its answer. Another
 * question cancels an armed prefix. It is drawn beside the Trainer by the exam's window (`root.tsx`), and not in the
 * Trainer's host, which the phone app builds too, without the exam's shell.
 */
export function TrainerStrikeKeys() {
  const question = useStrikeKeys();
  return question === null ? null : <Keys question={question} />;
}
