/**
 * The room the page has on the phone (#721). In the app the page has no height that a style sheet can ask for: there
 * `100vh` is 0 and a media query sees a view of no height, so every phone would count as lying on its side. The
 * script knows the height, and says it on the root: `--phone-height`, `Phone--short` for half a screen or a phone on
 * its side, and `Phone--beside` where the question and the paper stand side by side.
 */
import { useEffect, useState } from 'preact/hooks';

/** At this height and under it the keys are lower, so that the paper keeps a line. */
export const SHORT = 460;
/** From this width on, a view that is wider than tall has the question beside the paper. */
export const BESIDE = 560;

export interface Room { height: number; short: boolean; beside: boolean }

export const roomOf = (width: number, height: number): Room => ({ height, short: height <= SHORT, beside: width >= BESIDE && width > height });

const room = (): Room => roomOf(window.innerWidth, window.innerHeight);

/** Keeps the root told of the room. Returns what ends it. */
export function watchRoom(root: HTMLElement = document.documentElement): () => void {
  const tell = () => {
    const { height, short, beside } = room();
    root.style.setProperty('--phone-height', `${height}px`);
    root.classList.toggle('Phone--short', short);
    root.classList.toggle('Phone--beside', beside);
  };
  tell();
  window.addEventListener('resize', tell);
  return () => window.removeEventListener('resize', tell);
}

/** Whether the question stands beside the paper, and is still used there. */
export function useBeside(): boolean {
  const [beside, setBeside] = useState(() => room().beside);
  useEffect(() => {
    const told = () => setBeside(room().beside);
    window.addEventListener('resize', told);
    told();
    return () => window.removeEventListener('resize', told);
  }, []);
  return beside;
}
