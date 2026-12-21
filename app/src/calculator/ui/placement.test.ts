import { describe, expect, it } from 'vitest';
import {
  arrowStep, clampRect, DOCKED, growRect, moveRect, PANEL_MIN, PANEL_STEP, PANEL_STEP_LARGE, PanelPlacementHolder, resizeRect,
} from './placement';

const band = { width: 1280, height: 640 };
const box = { x: 100, y: 50, width: 400, height: 500 };

describe('the calculator panel\'s place in the content band (#350)', () => {
  it('keeps a box whole inside the band, moving it the least distance and never larger than the band', () => {
    expect(clampRect(box, band)).toEqual(box);
    expect(clampRect({ ...box, x: -40, y: -10 }, band)).toEqual({ ...box, x: 0, y: 0 });
    expect(clampRect({ ...box, x: 2000, y: 900 }, band)).toEqual({ ...box, x: 880, y: 140 });
    // A band smaller than the box: the box takes the band's size and its top left corner.
    expect(clampRect(box, { width: 300, height: 200 })).toEqual({ x: 0, y: 0, width: 300, height: 200 });
    // No smaller than the smallest size while the band has room for it.
    expect(clampRect({ ...box, width: 10, height: 10 }, band)).toEqual({ ...box, width: PANEL_MIN.width, height: PANEL_MIN.height });
    // Numbers that are not numbers never reach the page.
    expect(clampRect({ x: Number.NaN, y: Infinity, width: Number.NaN, height: 300 }, band))
      .toEqual({ x: 0, y: 0, width: PANEL_MIN.width, height: 300 });
  });

  it('moves by a drag or the arrow keys and stops at every edge of the band', () => {
    expect(moveRect(box, 30, -20, band)).toEqual({ ...box, x: 130, y: 30 });
    expect(moveRect(box, -5000, 5000, band)).toEqual({ ...box, x: 0, y: band.height - box.height });
    expect(moveRect(box, 5000, -5000, band)).toEqual({ ...box, x: band.width - box.width, y: 0 });
  });

  it('resizes from the dragged edges only: the opposite edges stay, and the size stays between the smallest and the band', () => {
    // The corner grip: right and bottom.
    expect(resizeRect(box, 60, -200, { x: 1, y: 1 }, band)).toEqual({ ...box, width: 460, height: 300 });
    expect(resizeRect(box, 5000, 5000, { x: 1, y: 1 }, band)).toEqual({ ...box, width: band.width - box.x, height: band.height - box.y });
    expect(resizeRect(box, -5000, -5000, { x: 1, y: 1 }, band)).toEqual({ ...box, width: PANEL_MIN.width, height: PANEL_MIN.height });
    // The left edge: the right edge stays put.
    const right = box.x + box.width;
    const left = resizeRect(box, -40, 0, { x: -1, y: 0 }, band);
    expect([left.x, left.x + left.width, left.height]).toEqual([60, right, box.height]);
    expect(resizeRect(box, -5000, 0, { x: -1, y: 0 }, band)).toEqual({ ...box, x: 0, width: right });
    expect(resizeRect(box, 5000, 0, { x: -1, y: 0 }, band)).toEqual({ ...box, x: right - PANEL_MIN.width, width: PANEL_MIN.width });
    // The bottom edge alone.
    expect(resizeRect(box, 999, 40, { x: 0, y: 1 }, band)).toEqual({ ...box, height: 540 });
  });

  it('grows from the keyboard, the other way once an edge of the band is reached, so every size stays reachable', () => {
    expect(growRect(box, PANEL_STEP, -PANEL_STEP, band)).toEqual({ ...box, width: 416, height: 484 });
    const atRight = { ...box, x: band.width - box.width };
    expect(growRect(atRight, PANEL_STEP, 0, band)).toEqual({ ...atRight, x: atRight.x - PANEL_STEP, width: 416 });
    const atBottom = { ...box, y: band.height - box.height };
    expect(growRect(atBottom, 0, PANEL_STEP_LARGE, band)).toEqual({ ...atBottom, y: atBottom.y - PANEL_STEP_LARGE, height: 564 });
    expect(growRect(box, 99_999, 99_999, band)).toEqual({ x: 0, y: 0, ...band });
  });

  it('reads the arrow keys, with Shift for larger steps, and nothing else', () => {
    const key = (name: string, shift = false, more: Partial<KeyboardEvent> = {}) =>
      arrowStep({ key: name, shiftKey: shift, altKey: false, ctrlKey: false, metaKey: false, ...more });
    expect(key('ArrowLeft')).toEqual({ dx: -PANEL_STEP, dy: 0 });
    expect(key('ArrowRight', true)).toEqual({ dx: PANEL_STEP_LARGE, dy: 0 });
    expect(key('ArrowUp')).toEqual({ dx: 0, dy: -PANEL_STEP });
    expect(key('ArrowDown', true)).toEqual({ dx: 0, dy: PANEL_STEP_LARGE });
    expect(key('Enter')).toBeNull();
    expect(key('ArrowLeft', false, { altKey: true })).toBeNull();
    expect(key('ArrowLeft', false, { ctrlKey: true })).toBeNull();
    expect(key('ArrowLeft', false, { metaKey: true })).toBeNull();
  });

  it('starts docked, and a holder keeps whatever place it is given', () => {
    const holder = new PanelPlacementHolder();
    expect(holder.placement).toBe(DOCKED);
    expect(Object.isFrozen(DOCKED)).toBe(true);
    holder.placement = { docked: false, rect: box };
    expect(holder.placement).toEqual({ docked: false, rect: box });
  });
});
