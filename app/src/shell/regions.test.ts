// @vitest-environment jsdom
import { afterEach, describe, expect, it } from 'vitest';
import { revealUncovered } from '../components/reveal';
import { cycleRegion, hasRegions } from './regions';

/** Left, top, width and height, in CSS px. */
type Box = readonly [number, number, number, number];

/**
 * A frame laid out by hand: jsdom draws nothing, so every region and control is given the box a browser would draw it
 * at (the 1280 × 800 frame of a Math prompt, its calculator panel over or beside the band), and anything without one
 * is not drawn.
 */
function frame(build: () => Node[], boxes: Record<string, Box>) {
  document.body.replaceChildren(...build());
  for (const [id, [left, top, width, height]] of Object.entries(boxes)) {
    const element = document.getElementById(id);
    if (!element) continue;
    const rect = { left, top, width, height, x: left, y: top, right: left + width, bottom: top + height, toJSON: () => ({}) } as DOMRect;
    element.getBoundingClientRect = () => rect;
    element.getClientRects = () => [rect] as unknown as DOMRectList;
  }
}

/** An element with its attributes and children: the frames below are built node by node, never from markup. */
function el(tag: string, attributes: Record<string, string>, ...children: (Node | string)[]): HTMLElement {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children);
  return element;
}

const BANDS: Record<string, Box> = {
  header: [0, 0, 1280, 84], directions: [26, 48, 92, 24],
  band: [0, 86, 1280, 639], answer: [500, 300, 200, 40],
  layer: [0, 86, 1280, 639], move: [505, 95, 32, 32], expression: [510, 150, 300, 30],
  footer: [0, 725, 1280, 75], pill: [563, 745, 154, 37],
};

/** The single-column frame: the band takes focus itself (DEC-10), and the calculator's layer lies over it. */
const header = () => el('header', { 'data-region': 'header', id: 'header' }, el('button', { id: 'directions' }, 'Directions'));
const footer = () => el('footer', { 'data-region': 'footer', id: 'footer' }, el('button', { id: 'pill' }, 'Question 1 of 22'));
const SINGLE = () => [
  header(),
  el('main', { 'data-region': 'content', tabindex: '0', id: 'band' }, el('input', { id: 'answer' })),
  el('div', { 'data-region': 'calculator', id: 'layer' }, el('div', { id: 'panel' }, el('button', { id: 'move' }, 'Move'), el('input', { id: 'expression' }))),
  footer(),
];

const focused = () => document.activeElement?.id;
/** Where each press lands, from `start`. */
function presses(start: string, directions: readonly (1 | -1)[]) {
  document.getElementById(start)!.focus();
  return directions.map(direction => { cycleRegion(direction); return focused(); });
}

afterEach(() => { document.body.replaceChildren(); });

describe('region cycling under a floating calculator (#481)', () => {
  it('lands on the band a panel lies partly over: the rest of the band and its ring show', () => {
    frame(SINGLE, { ...BANDS, panel: [496, 86, 400, 639] });
    expect(presses('directions', [1, 1, 1, 1])).toEqual(['band', 'move', 'pill', 'directions']);
    expect(presses('directions', [-1, -1, -1, -1])).toEqual(['pill', 'move', 'band', 'directions']);
  });

  it('passes over a band a panel lies over whole, both ways, as over a covered region', () => {
    frame(SINGLE, { ...BANDS, panel: [0, 86, 1280, 639] });
    expect(presses('directions', [1, 1, 1])).toEqual(['move', 'pill', 'directions']);
    expect(presses('directions', [-1, -1, -1])).toEqual(['pill', 'move', 'directions']);
    expect(hasRegions()).toBe(true);
  });

  it('goes on from a buried band to the regions either side of it, for focus a click or Tab put there', () => {
    frame(SINGLE, { ...BANDS, panel: [0, 86, 1280, 639] });
    expect(presses('answer', [1])).toEqual(['move']);
    expect(presses('answer', [-1])).toEqual(['directions']);
  });

  it('never counts the panel as burying its own controls, and a panel beside the band covers nothing', () => {
    frame(SINGLE, { ...BANDS, band: [0, 86, 880, 639], panel: [880, 86, 400, 639] });
    expect(presses('expression', [1, 1, 1, 1])).toEqual(['pill', 'directions', 'band', 'move']);
  });

  it('enters a split prompt at its first control left uncovered, skipping what lies in a buried pane', () => {
    const split = () => [
      header(),
      el('main', { 'data-region': 'content', id: 'band' },
        el('div', { tabindex: '0', id: 'passage' }, el('button', { id: 'stop' }, 'Highlight')),
        el('div', { tabindex: '0', role: 'separator', id: 'divider' }),
        el('div', { tabindex: '0', id: 'question' }, el('input', { id: 'answer' }))),
      el('div', { 'data-region': 'calculator', id: 'layer' }, el('div', { id: 'panel' }, el('button', { id: 'move' }, 'Move'))),
      footer(),
    ];
    // A highlight stop scrolled out of the passage pane, below it, lies in the pane all the same.
    const panes: Record<string, Box> = { ...BANDS, passage: [0, 86, 380, 639], divider: [380, 86, 8, 639], question: [388, 86, 892, 639], stop: [40, 900, 120, 24] };
    frame(split, { ...panes, panel: [0, 86, 400, 639] });
    expect(presses('directions', [1, 1])).toEqual(['question', 'move']);
    frame(split, { ...panes, panel: [600, 86, 400, 639] });
    expect(presses('directions', [1])).toEqual(['passage']);
  });

  it('still passes over an inert region, and starts at the first or the last region from outside them all', () => {
    frame(SINGLE, { ...BANDS, panel: [496, 86, 400, 639] });
    document.getElementById('footer')!.setAttribute('inert', '');
    expect(presses('directions', [1, 1, 1])).toEqual(['band', 'move', 'directions']);
    document.getElementById('footer')!.removeAttribute('inert');
    (document.activeElement as HTMLElement).blur();
    cycleRegion(1);
    expect(focused()).toBe('directions');
    (document.activeElement as HTMLElement).blur();
    cycleRegion(-1);
    expect(focused()).toBe('pill');
  });

  it('leaves no sliver thinner than a ring as uncovered: a band the panel lies over all but 3 px of is passed over', () => {
    frame(SINGLE, { ...BANDS, panel: [0, 86, 1277, 639] });
    expect(presses('directions', [1])).toEqual(['move']);
    frame(SINGLE, { ...BANDS, panel: [0, 86, 1276, 639] });
    expect(presses('directions', [1])).toEqual(['band']);
  });

  it('has nowhere to go with no region drawn', () => {
    document.body.replaceChildren(...SINGLE());
    expect(hasRegions()).toBe(false);
    expect(cycleRegion(1)).toBeNull();
  });
});

/**
 * Below the 960 × 540 floor the frame keeps that size and scrolls, the panel with it: a window can show only the part
 * of the band a panel lies over. `scrolled` is the frame's scroll offset as the reveal leaves it (jsdom moves nothing).
 */
function scrolling(window: Box, client: { width: number; height: number }, boxes: Record<string, Box>) {
  const scrolled = { left: 0, top: 0 };
  frame(() => [el('div', { id: 'frame', style: 'overflow-x: auto; overflow-y: auto' }, ...SINGLE())], { frame: window, ...boxes });
  const scroller = document.getElementById('frame')!;
  Object.defineProperties(scroller, {
    clientWidth: { value: client.width }, clientHeight: { value: client.height },
    scrollLeft: { get: () => scrolled.left, set: (value: number) => { scrolled.left = value; } },
    scrollTop: { get: () => scrolled.top, set: (value: number) => { scrolled.top = value; } },
  });
  return scrolled;
}

describe('a band the window shows only under the panel, below the frame\'s floor (#481)', () => {
  // The 960 × 540 frame: the band below the 84 px header, above the 75 px footer.
  const FLOOR: Record<string, Box> = {
    header: [0, 0, 960, 84], directions: [26, 48, 92, 24], band: [0, 86, 960, 379], answer: [380, 200, 200, 40],
    layer: [0, 86, 960, 379], move: [5, 95, 32, 32], expression: [10, 150, 300, 30], footer: [0, 465, 960, 75], pill: [403, 485, 154, 37],
  };

  it('at 200% zoom, with the panel moved left and made 656 px wide, lands on the band and scrolls the frame to its uncovered right', () => {
    for (const direction of [1, -1] as const) {
      const scrolled = scrolling([0, 0, 640, 384], { width: 628, height: 372 }, { ...FLOOR, panel: [0, 86, 656, 379] });
      expect(presses(direction === 1 ? 'directions' : 'move', [direction])).toEqual(['band']);
      // The strip right of the panel, 304 px wide, fits: brought wholly in, the band's right edge and ring with it. The
      // band already shows top to bottom of the window, so the frame does not scroll down.
      expect(scrolled).toEqual({ left: 960 - 628, top: 0 });
    }
  });

  it('in a 320 px window, with the 400 px panel moved left, brings in the band\'s right edge, where its ring is drawn', () => {
    for (const direction of [1, -1] as const) {
      const scrolled = scrolling([0, 0, 320, 420], { width: 308, height: 408 }, { ...FLOOR, panel: [0, 86, 400, 379] });
      expect(presses(direction === 1 ? 'directions' : 'move', [direction])).toEqual(['band']);
      expect(scrolled).toEqual({ left: 960 - 308, top: 0 });
    }
  });

  it('brings the uncovered part back when the frame shows the band\'s start again, as its own reveal does on a resize', () => {
    const scrolled = scrolling([0, 0, 640, 384], { width: 628, height: 372 }, { ...FLOOR, panel: [0, 86, 656, 379] });
    expect(presses('directions', [1])).toEqual(['band']);
    // The frame's reveal of a box too large for the window shows its start: back under the panel.
    scrolled.left = 0;
    revealUncovered(document.getElementById('band')!);
    expect(scrolled).toEqual({ left: 960 - 628, top: 0 });
    // A control in the panel itself, or one no panel lies over, is left to the frame.
    scrolled.left = 0;
    revealUncovered(document.getElementById('move')!);
    revealUncovered(document.getElementById('directions')!);
    expect(scrolled).toEqual({ left: 0, top: 0 });
  });

  it('leaves the frame where it is when an uncovered part of the band already shows, and still passes over a buried band', () => {
    const scrolled = scrolling([0, 0, 640, 384], { width: 628, height: 372 }, { ...FLOOR, panel: [0, 86, 500, 379] });
    expect(presses('directions', [1])).toEqual(['band']);
    expect(scrolled).toEqual({ left: 0, top: 0 });
    const still = scrolling([0, 0, 640, 384], { width: 628, height: 372 }, { ...FLOOR, panel: [0, 86, 960, 379] });
    expect(presses('directions', [1, -1])).toEqual(['move', 'directions']);
    expect(still).toEqual({ left: 0, top: 0 });
  });

  it('goes down to the strip below a panel moved high and short, where no other part shows', () => {
    const scrolled = scrolling([0, 0, 320, 200], { width: 308, height: 188 }, { ...FLOOR, header: [0, -120, 960, 84], directions: [26, -72, 92, 24],
      band: [0, -34, 960, 379], layer: [0, -34, 960, 379], panel: [0, -34, 960, 260], move: [5, -25, 32, 32], expression: [10, 30, 300, 30] });
    expect(presses('directions', [1])).toEqual(['band']);
    // Below the panel, 119 px of the band: brought in at the window's foot.
    expect(scrolled).toEqual({ left: 0, top: 345 - 188 });
  });
});
