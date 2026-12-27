// Where the scratch paper and the calculator come into the page (#721, #718). They are not in what the phone loads at
// its start: they are a script and a stylesheet of their own, fetched once when a math question is drawn and the page
// has nothing else to do, so that the first opening does not wait for them.
import { useEffect, useReducer } from 'preact/hooks';
import type * as Paper from './index';
import './shared';

export type PaperParts = typeof Paper;

let have: PaperParts | null = null;
let fetching: Promise<PaperParts | null> | null = null;
const waiting = new Set<() => void>();

const put = <Tag extends 'script' | 'link'>(tag: Tag, set: (node: HTMLElementTagNameMap[Tag]) => void): Promise<boolean> => new Promise(done => {
  const node = document.createElement(tag);
  set(node);
  node.onload = () => done(true);
  node.onerror = () => { node.remove(); done(false); };
  document.head.append(node);
});

/** Fetches them, once. Null where they could not be fetched: the next question tries again. */
export function loadPaper(): Promise<PaperParts | null> {
  if (have) return Promise.resolve(have);
  return fetching ??= Promise.all([
    put('link', link => { link.rel = 'stylesheet'; link.href = 'paper.css'; }),
    put('script', script => { script.src = 'paper.js'; }),
  ]).then(([styled, run]) => {
    have = styled && run ? (globalThis as { __apcyPaper?: PaperParts }).__apcyPaper ?? null : null;
    if (!have) fetching = null;
    for (const told of waiting) told();
    return have;
  });
}

/** For a page that has them already: a test, which loads no script. */
export function providePaper(parts: PaperParts | null): void {
  have = parts;
  for (const told of waiting) told();
}

/** The paper and the calculator, once they are there. `wanted`: the question on the page is one to work out. */
export function usePaper(wanted: boolean): PaperParts | null {
  const [, redraw] = useReducer((count: number, _: void) => count + 1, 0);
  useEffect(() => {
    if (!wanted || have) return undefined;
    const told = () => redraw();
    waiting.add(told);
    const idle = typeof requestIdleCallback === 'function'
      ? { id: requestIdleCallback(() => { void loadPaper(); }, { timeout: 1500 }), stop: (id: number) => cancelIdleCallback(id) }
      : { id: window.setTimeout(() => { void loadPaper(); }, 300), stop: (id: number) => clearTimeout(id) };
    return () => { waiting.delete(told); idle.stop(idle.id); };
  }, [wanted]);
  return wanted ? have : null;
}
