import { clamp } from '../plot/numbers';
import type { PlotRect, Viewport } from '../plot/viewport';

/**
 * Where the Home button is (#720). It lies over the picture, so it takes a corner where it covers nothing that is read:
 * no dot, no number of an axis, no sentence. The numbers and the labels keep out of the corner it is in (`paint.ts`).
 */

export type Corner = 'top-right' | 'top-left' | 'bottom-right' | 'bottom-left';

/** In the order they are tried: the button is at the top right unless something is there. */
const CORNERS: readonly Corner[] = ['top-right', 'top-left', 'bottom-right', 'bottom-left'];

/** The button from the edges of the picture, and its size, in pixels: as the style sheet has them. */
const EDGE = 8, BUTTON = 36;
/** Kept free around the button for a dot, whose middle is what is asked about. */
const DOT_ROOM = 12;
/** The corner as far as a dot must stay out of it. */
export const CORNER = EDGE + BUTTON + DOT_ROOM;

export interface Box { readonly left: number; readonly top: number; readonly width: number; readonly height: number }

/** The button in its corner, with `room` around it. */
export function cornerBox(corner: Corner, size: PlotRect, room = 0): Box {
  const side = EDGE + BUTTON + room;
  return {
    left: corner.endsWith('right') ? size.width - side : EDGE - room, top: corner.startsWith('top') ? EDGE - room : size.height - side,
    width: BUTTON + 2 * room, height: BUTTON + 2 * room
  };
}

const holds = (box: Box, x: number, y: number): boolean => x >= box.left && x <= box.left + box.width && y >= box.top && y <= box.top + box.height;

export interface Taken {
  /** The dots of the picture, in pixels. */
  readonly dots: readonly { readonly x: number; readonly y: number }[];
  /** The size of the numbers, in pixels. */
  readonly type: number;
  /** Sentences stand at the top left. */
  readonly notes: boolean;
}

/**
 * The corner for the Home button: the first where it covers no dot and no number, or else no dot, or else the top right.
 * The numbers stand under the x axis and left of the y axis, or at the edge an axis left by; how wide the widest is, is
 * taken amply here, and exactly where they are written.
 */
export function freeCorner(view: Viewport, size: PlotRect, taken: Taken): Corner {
  const { width, height } = size;
  const row = clamp((view.yMax - 0) / (view.yMax - view.yMin) * height + 7, 4, height - taken.type - 4);
  const widest = 4 * taken.type;
  const column = clamp((0 - view.xMin) / (view.xMax - view.xMin) * width - 6, widest + 4, width - 4);
  const dotted = (corner: Corner): boolean => {
    const box = cornerBox(corner, size, DOT_ROOM);
    return taken.dots.some(dot => holds(box, dot.x, dot.y));
  };
  const written = (corner: Corner): boolean => {
    const box = cornerBox(corner, size, 2);
    return (box.top < row + taken.type && box.top + box.height > row) || (box.left < column && box.left + box.width > column - widest)
      || (taken.notes && corner === 'top-left');
  };
  return CORNERS.find(corner => !dotted(corner) && !written(corner)) ?? CORNERS.find(corner => !dotted(corner)) ?? 'top-right';
}
