import { h, type VNode } from 'preact';
import { icons, type IconName, type IconNode } from '../assets/generated/icons';
import './Icon.css';

export type { IconName };
export const ICON_NAMES = Object.keys(icons) as IconName[];

const draw = ([tag, attributes, children]: IconNode, key: number): VNode => h(tag, { ...attributes, key }, children.map(draw));

/**
 * One of our own icons (src/assets/own), drawn inline so it takes `currentColor` and stays crisp at any zoom. Icons
 * are decorative: the control that holds one carries the name. `filled` paints the parts drawn as outlines when idle
 * (the marked bookmark, for example). `width` and `height` are SVG attributes in CSS px; by default 1em square.
 */
export function Icon({ icon, filled = false, width, height, class: extra }: { icon: IconName; filled?: boolean; width?: number; height?: number; class?: string }) {
  const data = icons[icon];
  const classes = ['Icon', `Icon--${icon}`, filled ? 'Icon--filled' : '', extra ?? ''].filter(Boolean).join(' ');
  return h('svg', {
    class: classes, viewBox: data.viewBox, 'aria-hidden': 'true', focusable: 'false',
    ...(width === undefined ? {} : { width }), ...(height === undefined ? {} : { height }), ...data.paint,
  }, data.nodes.map(draw));
}
