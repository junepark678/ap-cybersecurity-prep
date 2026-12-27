import { describe, expect, it } from 'vitest';
import { hiddenSides, isProse } from './finish';

describe('what the phone marks in a drawn question', () => {
  it('names the sides at which a box goes on', () => {
    expect(hiddenSides({ scrollLeft: 0, clientWidth: 380, scrollWidth: 380 })).toBe('');
    expect(hiddenSides({ scrollLeft: 0, clientWidth: 380, scrollWidth: 381 })).toBe('');
    expect(hiddenSides({ scrollLeft: 0, clientWidth: 380, scrollWidth: 520 })).toBe('end');
    expect(hiddenSides({ scrollLeft: 60, clientWidth: 380, scrollWidth: 520 })).toBe('start end');
    expect(hiddenSides({ scrollLeft: 140, clientWidth: 380, scrollWidth: 520 })).toBe('start');
  });

  it('lets words go on in the next line of a cell, and keeps a value whole', () => {
    for (const words of ['Network intrusion detection system (NIDS)', 'Familiar positions (% solved)', 'Replaying games', 'Warned staff of a flood', 'No lesson (% returned)', 'Air (°C) outside'])
      expect(isProse(words), words).toBe(true);
    for (const value of ['991-998', '10.63.139.0 - 10.63.139.255', '-5.001998', '−1.497999', 'Outbound', 'Jun 14 07:10:16', '2026-06-14 07:10 UTC', 'Port 443', '25%', 'f(x)', 'Air (°C)', ''])
      expect(isProse(value), value).toBe(false);
  });
});
