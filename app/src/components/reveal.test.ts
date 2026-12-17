import { describe, expect, it } from 'vitest';
import { revealIn, revealShift } from './reveal';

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
  });
});
