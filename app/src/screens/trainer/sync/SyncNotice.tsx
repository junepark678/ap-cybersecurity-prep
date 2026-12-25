import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useState } from 'preact/hooks';
import { syncStates } from '../../../text/trainer-sync';
import { Notice } from '../layout';
import { folderTrouble, messages } from './messages';
import type { SyncSetup, SyncView } from './setup';

/** What `sync` says now, drawn again whenever that changes. It listens before the first paint: a change just after must not be missed. */
export function useSync(sync: SyncSetup | null): SyncView | null {
  const [, redraw] = useState(0);
  useLayoutEffect(() => sync?.subscribe(() => redraw(value => value + 1)), [sync]);
  return sync?.view() ?? null;
}

/**
 * The line on Start, while the learner has to know something about sync or an unsaved answer. `line` is one of the
 * page's own, which gives way only to a folder that has to be looked after: nothing else on it can work before that.
 * `news` stands where there is nothing to look after.
 */
export function SyncNotice({ sync, clock, onOpen, line, news = null }: {
  sync: SyncSetup | null; clock: () => number; onOpen: () => void; line?: string | null; news?: ComponentChildren;
}) {
  const view = useSync(sync);
  if (line && !(sync && view && folderTrouble(view, sync.platform, clock())?.attention)) return <Notice>{line}</Notice>;
  if (!sync || !view) return <>{news}</>;
  const message = messages(view, sync.platform, clock()).find(({ attention }) => attention);
  if (!message) return <>{news}</>;
  // Only "Try again" is done here. The rest is explained on the Sync page.
  const retry = message.action?.act === 'retry';
  return <Notice action={retry ? message.action!.name : syncStates.review.action} onAction={retry ? () => { void sync.retry(); } : onOpen}>{message.words}</Notice>;
}
