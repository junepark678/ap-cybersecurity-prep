import { useEffect, useRef, useState } from 'preact/hooks';
import type { Evaluation, Outputs } from './evaluation';

const NO_OUTPUTS: Outputs = new Map();
/** How long a result stays while the next one is computed: longer than a recomputation, so that typing does not make numbers blink. */
const HOLD_MS = 160;

/** The results to show: those of the rows as they are, or for a moment those of the rows as they just were. */
export function useHeld(evaluation: Evaluation): Outputs {
  const last = useRef<Outputs>(NO_OUTPUTS);
  const [, setDropped] = useState(0);
  if (evaluation.current) last.current = evaluation.outputs;
  useEffect(() => {
    if (evaluation.current) return;
    const timer = setTimeout(() => { last.current = NO_OUTPUTS; setDropped(count => count + 1); }, HOLD_MS);
    return () => clearTimeout(timer);
  }, [evaluation.current]);
  return last.current;
}
