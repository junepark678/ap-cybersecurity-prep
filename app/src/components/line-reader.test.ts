import { describe, expect, it } from 'vitest';
import { TOKENS } from '../styles/tokens';
import { ARROW_ROLES, centredTop, clampTop, pointerTop, stepBand } from './line-reader';

const token = (name: string) => Number.parseFloat(TOKENS.find(entry => entry.name === name)!.value);
const BAND = token('--line-reader-band');
const STEP = token('--line-reader-step');
const pane = (paneHeight: number) => ({ paneHeight, band: BAND });

describe('the line reader geometry (DEC-53)', () => {
  it('reads a 66 px band and a 22 px step from the tokens', () => {
    expect([BAND, STEP]).toEqual([66, 22]);
  });

  it('starts with the band centred in the pane', () => {
    expect(centredTop(pane(792))).toBe((792 - 66) / 2);
    expect(centredTop(pane(40)), 'a pane shorter than the band pins it to the top').toBe(0);
  });

  it('keeps the band wholly inside the pane', () => {
    expect(clampTop(-5, pane(500))).toBe(0);
    expect(clampTop(600, pane(500))).toBe(434);
    expect(clampTop(100, pane(500))).toBe(100);
  });

  it('centres the band on the pointer and stops at the pane edges', () => {
    expect(pointerTop(300, pane(500))).toBe(267);
    expect(pointerTop(10, pane(500))).toBe(0);
    expect(pointerTop(499, pane(500))).toBe(434);
  });

  it('moves one 22 px step per arrow inside the pane without scrolling', () => {
    const scroll = { scrollTop: 100, scrollMax: 1000 };
    expect(stepBand(200, 1, STEP, pane(500), scroll)).toEqual({ top: 222, scrollBy: 0 });
    expect(stepBand(200, -1, STEP, pane(500), scroll)).toEqual({ top: 178, scrollBy: 0 });
  });

  it('scrolls the pane by what is left of the step at an edge, as far as the pane can scroll', () => {
    expect(stepBand(424, 1, STEP, pane(500), { scrollTop: 100, scrollMax: 1000 })).toEqual({ top: 434, scrollBy: 12 });
    expect(stepBand(434, 1, STEP, pane(500), { scrollTop: 990, scrollMax: 1000 })).toEqual({ top: 434, scrollBy: 10 });
    expect(stepBand(434, 1, STEP, pane(500), { scrollTop: 1000, scrollMax: 1000 })).toEqual({ top: 434, scrollBy: 0 });
    expect(stepBand(5, -1, STEP, pane(500), { scrollTop: 100, scrollMax: 1000 })).toEqual({ top: 0, scrollBy: -17 });
    expect(stepBand(0, -1, STEP, pane(500), { scrollTop: 8, scrollMax: 1000 })).toEqual({ top: 0, scrollBy: -8 });
    expect(stepBand(0, -1, STEP, pane(500), { scrollTop: 0, scrollMax: 1000 })).toEqual({ top: 0, scrollBy: 0 });
  });

  it('leaves the arrow keys to radio groups, tabs, dividers, menus and typing roles', () => {
    for (const role of ['radio', 'radiogroup', 'tab', 'separator', 'slider', 'menuitem', 'textbox', 'listbox']) expect(ARROW_ROLES.has(role), role).toBe(true);
    for (const role of ['button', 'region', 'list', 'listitem', 'figure', 'group']) expect(ARROW_ROLES.has(role), role).toBe(false);
  });
});
