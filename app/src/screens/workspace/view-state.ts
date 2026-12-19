import type { ResponsePosition } from '../../shell/hooks/response-editor';
import { ALL_SOURCES } from './model';

/** Where one view of the left pane was scrolled: the pane itself and each wide block inside it, in order. */
export interface PaneOffsets { top: number; left: number; wide: number[] }

/**
 * The Section II workspace's view state (DEC-54, DEC-55): which source tab is selected, each view's scroll offsets and
 * the right pane's offset. It belongs to the sitting window, never to the attempt, and outlives the workspace's own
 * mount, so a visit to the review page (S9) or an unscheduled break returns to the same tab and positions.
 *
 * It also carries one-shot focus requests (DEC-59): Back, Next, the parts menu and the review letters ask for a part's
 * editor; a mounted workspace serves the request at once, and one that is about to mount serves it on mount.
 */
export interface WorkspaceView {
  tab: string;
  readonly offsets: Map<string, PaneOffsets>;
  readonly positions: Map<string, ResponsePosition>;
  /** The right pane's scrollTop and the part current when it was last shown. */
  right: number;
  rightPart: string | null;
  /** Ask for `letter`'s editor to be scrolled to and focused. */
  requestFocus(letter: string): void;
  /** The pending request, cleared. */
  takeFocus(): string | null;
  subscribe(listener: () => void): () => void;
}

export function createWorkspaceView(): WorkspaceView {
  let pending: string | null = null;
  const listeners = new Set<() => void>();
  return {
    tab: ALL_SOURCES,
    offsets: new Map(),
    positions: new Map(),
    right: 0,
    rightPart: null,
    requestFocus(letter) {
      pending = letter;
      for (const listener of [...listeners]) listener();
    },
    takeFocus() {
      const letter = pending;
      pending = null;
      return letter;
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },
  };
}
