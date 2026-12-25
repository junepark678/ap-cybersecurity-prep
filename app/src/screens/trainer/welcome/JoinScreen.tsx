import { useLayoutEffect } from 'preact/hooks';
import type { SyncSetup } from '../sync/setup';
import { useSync } from '../sync/SyncNotice';
import { SyncScreen } from '../sync/SyncScreen';

/**
 * Sync as the first step of a learner who has progress on another device. Once the folder is in use and has been read,
 * it goes back to Start, which knows by then whether there is anything left to ask.
 */
export function JoinScreen({ sync, clock, onBack }: { sync: SyncSetup | null; clock: () => number; onBack: () => void }) {
  const view = useSync(sync);
  const pass = view && !view.busy && !view.review ? view.pass : null;
  const joined = pass?.folder === 'ready' && pass.passedAt !== null && !pass.error;
  useLayoutEffect(() => { if (joined) onBack(); }, [joined]);
  return <SyncScreen sync={sync} clock={clock} onBack={onBack} />;
}
