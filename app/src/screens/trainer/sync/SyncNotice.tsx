import { useLayoutEffect, useState } from 'preact/hooks';
import { syncStates } from '../../../text/trainer-sync';
import { Notice } from '../layout';
import { messages } from './messages';
import type { SyncSetup, SyncView } from './setup';

/** What `sync` says now, drawn again whenever that changes. It listens before the first paint: a change just after must not be missed. */
export function useSync(sync: SyncSetup | null): SyncView | null {
  const [, redraw] = useState(0);
  useLayoutEffect(() => sync?.subscribe(() => redraw(value => value + 1)), [sync]);
  return sync?.view() ?? null;
}

/** The line on Start, while the learner has to know something about sync or an unsaved answer. */
export function SyncNotice({ sync, clock, onOpen }: { sync: SyncSetup | null; clock: () => number; onOpen: () => void }) {
  const view = useSync(sync);
  if (!sync || !view) return null;
  const message = messages(view, sync.platform, clock()).find(({ attention }) => attention);
  if (!message) return null;
  // Only "Try again" is done here. The rest is explained on the Sync page.
  const retry = message.action?.act === 'retry';
  return <Notice action={retry ? message.action!.name : syncStates.review.action} onAction={retry ? () => { void sync.retry(); } : onOpen}>{message.words}</Notice>;
}
