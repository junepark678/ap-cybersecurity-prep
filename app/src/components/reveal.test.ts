import { describe, expect, it } from 'vitest';
import { inflate, revealIn, revealShift, ringExtent } from './reveal';

describe('bringing a box into a scrolled view (DEC-02 floor, DEC-10, DEC-53)', () => {
  it('scrolls only as far as it takes, and shows the start of a box longer than the view', () => {
    expect(revealShift(820, 56, 0, 853), 'Annotate half past the right edge of an 853 px window').toBe(23);
    expect(revealShift(-320, 472, 0, 640), 'a pane scrolled off to the left').toBe(-320);
    expect(revealShift(100, 50, 0, 640), 'already inside').toBe(0);
    expect(revealShift(600, 900, 0, 640), 'longer than the view: its start').toBe(600);
  });

  it('moves the container alone, by the shift on each axis', () => {
    const container = {
      clientLeft: 0, clientTop: 0, clientWidth: 853, clientHeight: 512, scrollLeft: 0, scrollTop: 40,
      getBoundingClientRect: () => ({ left: 0, top: 0 }),
    } as unknown as HTMLElement;
    revealIn(container, { left: 820, top: 56, width: 56, height: 51 });
    expect([container.scrollLeft, container.scrollTop]).toEqual([23, 40]);
    revealIn(container, { left: 10, top: 480, width: 300, height: 60 });
    expect([container.scrollLeft, container.scrollTop]).toEqual([23, 68]);
    revealIn(container, { left: 900, top: 600, width: 20, height: 20 }, { x: false, y: true });
    expect([container.scrollLeft, container.scrollTop], 'an axis left out does not move').toEqual([23, 176]);
    // A ring 2.67 px wide at 150%, or a box at a fractional x: the shift is rounded out to whole px, as WebKit keeps them.
    revealIn(container, { left: 851.98, top: -2.67, width: 3, height: 30 });
    expect([container.scrollLeft, container.scrollTop], 'whole px, away from zero').toEqual([25, 173]);
  });

  it('keeps the start of an oversized ring visible from either direction at a fractional offset', () => {
    const container = {
      clientLeft: 1, clientTop: 0, clientWidth: 200, clientHeight: 80, scrollLeft: 0, scrollTop: 0,
      getBoundingClientRect: () => ({ left: 32, top: 0 }),
    } as unknown as HTMLElement;
    const box = { left: 33 + 51.08, top: 10, width: 250, height: 22 };
    const reveal = () => revealIn(container, { ...box, left: box.left - container.scrollLeft });
    reveal();
    expect(container.scrollLeft, 'rounding up would hide 0.92 px of the ring').toBe(51);
    reveal();
    expect(container.scrollLeft, 'already at the first visible pixel').toBe(51);
    container.scrollLeft = 120;
    reveal();
    expect(container.scrollLeft, 'back from the far end').toBe(51);
  });

  it('measures the outward reach of the focus ring and grows the box by it (DEC-10)', () => {
    expect(ringExtent({ outlineStyle: 'solid', outlineWidth: '3px', outlineOffset: '0px' }), 'the 3 px ring').toBe(3);
    expect(ringExtent({ outlineStyle: 'solid', outlineWidth: '3px', outlineOffset: '2px' })).toBe(5);
    expect(ringExtent({ outlineStyle: 'solid', outlineWidth: '3px', outlineOffset: '-3px' }), 'drawn inside a scroll region').toBe(0);
    expect(ringExtent({ outlineStyle: 'none', outlineWidth: '3px', outlineOffset: '0px' })).toBe(0);
    expect(inflate({ left: 521, top: 346, width: 76, height: 38 }, 3)).toEqual({ left: 518, top: 343, width: 82, height: 44 });
    // Next flush with the bottom of a 384 px window: its ring's lower 3 px need a 3 px scroll.
    expect(revealShift(343, 44, 0, 384)).toBe(3);
  });
});
