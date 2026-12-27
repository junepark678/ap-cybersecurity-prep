import { describe, expect, it } from 'vitest';
import { echoes, hiddenSides, isProse, wordsOf } from './finish';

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

  it('reads a sentence as its words, each in one form', () => {
    expect(wordsOf('The graphs of f (solid) and g (dashed).')).toEqual(['graph', 'f', 'solid', 'g', 'dashed']);
    expect(wordsOf("The graph of f', the derivative of f, on [−3, 6].")).toEqual(['graph', 'f′', 'derivative', 'f', '3', '6']);
    // As a formula is read from the page: its parts stand apart.
    expect(wordsOf('The graph of  f ′ , the derivative of a function  f , is shown for  − 3 ≤ x ≤ 6 .')).toEqual(['graph', 'f′', 'derivative', 'function', 'f', 'shown', '3', 'x', '6']);
    expect(wordsOf('A slope field.')).toEqual(['slope', 'field']);
    expect(wordsOf('A on one bank, P opposite it, and B downstream.')).toEqual(['one', 'bank', 'P', 'opposite', 'B', 'downstream']);
    expect(wordsOf('F and f')).toEqual(['F', 'f']);
  });

  it('finds a caption that says nothing new, and keeps one that does', () => {
    expect(echoes('The graph of f.', ['The graph of  f  is shown. As it leaves the picture it keeps nearing the same height.'])).toBe(true);
    expect(echoes('A slope field.', ['Which differential equation has the slope field shown?'])).toBe(true);
    expect(echoes('The graph of f′.', ['The graph of  f  is shown.'])).toBe(false);
    expect(echoes('The graph of g.', ['The graph of  f  is shown.'])).toBe(false);
    expect(echoes('Depth, in meters.', ['The graphs show the depth of two ponds after  t  days.'])).toBe(false);
    expect(echoes('Depth, in meters.', ['The graphs show the depth, in meters, of two ponds after  t  days.'])).toBe(true);
    expect(echoes('The graphs of f (solid) and g (dashed).', ['The graphs of  f  and  g  are shown.', 'What is the limit?'])).toBe(false);
    // The caption alone names the curve.
    expect(echoes('The graph of r = 3 cos 2θ.', ['The area of the shaded petal is found from an integral.', 'Which values of  θ  trace that petal exactly once?'])).toBe(false);
    expect(echoes('Not to scale. θ is the angle at L.', ['Not to scale. θ is the angle at L, as the figure shows.'])).toBe(false);
    expect(echoes('', ['Anything.'])).toBe(false);
  });
});
