import { describe, expect, it } from 'vitest';
import { roomOf } from './room';

describe('the room of the page on the phone', () => {
  it('has the question beside the paper on a phone on its side, and not on one held upright or on half a screen', () => {
    expect(roomOf(915, 412)).toEqual({ height: 412, short: true, beside: true });
    expect(roomOf(412, 915)).toEqual({ height: 915, short: false, beside: false });
    expect(roomOf(412, 430)).toEqual({ height: 430, short: true, beside: false });
    // A wide view that is taller than wide, as a tablet held upright.
    expect(roomOf(800, 1200).beside).toBe(false);
  });
});
