import { h, type VNode } from 'preact';
import { artwork, type ArtworkName } from '../assets/generated/artwork';
import type { IconNode } from '../assets/generated/icons';

export type { ArtworkName };
export const ARTWORK_NAMES = Object.keys(artwork) as ArtworkName[];

const draw = ([tag, attributes, children]: IconNode, key: number): VNode => h(tag, { ...attributes, key }, children.map(draw));

/**
 * One of our own screen drawings (src/assets/own/artwork), drawn inline in its own colours. Artwork is decorative:
 * the screen that shows it says in words whatever matters. `cover` fills its box and crops the overflow, as a
 * background does; otherwise the whole drawing fits inside the box.
 */
export function Artwork({ art, cover = false, class: extra }: { art: ArtworkName; cover?: boolean; class?: string }) {
  const data = artwork[art];
  return h('svg', {
    class: ['Artwork', `Artwork--${art}`, extra ?? ''].filter(Boolean).join(' '),
    viewBox: data.viewBox, 'aria-hidden': 'true', focusable: 'false',
    preserveAspectRatio: cover ? 'xMidYMid slice' : 'xMidYMid meet', ...data.paint,
  }, data.nodes.map(draw));
}
