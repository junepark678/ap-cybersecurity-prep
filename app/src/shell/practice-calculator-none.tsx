import type { ComponentChildren } from 'preact';

/**
 * In the phone's build (`scripts/paper-chunk.mjs`): the desktop's calculator panel is left out, since the phone shows
 * none of the desktop's pages. The phone's calculator comes with its scratch paper (`phone/paper`), when it is needed.
 */
export function PracticeCalculator({ children }: { storage: unknown; children: ComponentChildren }) {
  return <>{children}</>;
}
