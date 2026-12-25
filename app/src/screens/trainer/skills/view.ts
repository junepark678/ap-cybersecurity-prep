import { useLayoutEffect, useState } from 'preact/hooks';

/** Whether a part of `element` shows in the scrolling page, below its heading where that stays in place. */
export function inView(page: Element, element: Element): boolean {
  const { top, bottom } = page.getBoundingClientRect(), box = element.getBoundingClientRect();
  const edge = Math.max(top, page.querySelector('.TrainerPage__header')!.getBoundingClientRect().bottom);
  return box.height > 0 && box.bottom > edge && box.top < bottom;
}

/** Where the action stands in the page and not at the thumb, as Layout.css has it. */
const WIDE = '(min-width: 720px), (max-height: 480px)';

/** Whether the action comes before the list. It then does so in the markup too, so that Tab goes in the order seen. */
export function useWide(): boolean {
  const [wide, setWide] = useState(() => matchMedia(WIDE).matches);
  useLayoutEffect(() => {
    const list = matchMedia(WIDE), change = () => setWide(list.matches);
    list.addEventListener('change', change);
    return () => list.removeEventListener('change', change);
  }, []);
  return wide;
}
