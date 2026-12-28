import { describe, expect, it } from 'vitest';
import { ease, SpeedMeter, THROW, throwLength, throwOf, throwShare, throwTime } from './motion';

describe('the speed of a drag', () => {
  it('is the slope of the last tenth of a second', () => {
    const meter = new SpeedMeter();
    // 3 px right and 1.5 px down every 10 ms: 300 and 150 px a second.
    for (let step = 0; step <= 20; step += 1) meter.add(1000 + step * 10, step * 3, step * 1.5);
    const speed = meter.at(1200);
    expect(speed.vx).toBeCloseTo(300, 6);
    expect(speed.vy).toBeCloseTo(150, 6);
  });

  it('is not decided by one late event', () => {
    const meter = new SpeedMeter();
    for (let step = 0; step <= 8; step += 1) meter.add(step * 10, step * 5, 0);
    meter.add(81, 40.5, 0);
    expect(meter.at(82).vx).toBeGreaterThan(450);
    expect(meter.at(82).vx).toBeLessThan(550);
  });

  it('is nothing after a rest, with one position only, or after a reset', () => {
    const meter = new SpeedMeter();
    for (let step = 0; step <= 5; step += 1) meter.add(step * 10, step * 20, 0);
    expect(meter.at(50 + 41)).toEqual({ vx: 0, vy: 0 });
    expect(meter.at(50 + 39).vx).toBeGreaterThan(1000);
    meter.reset();
    meter.add(0, 4, 4);
    expect(meter.at(1)).toEqual({ vx: 0, vy: 0 });
  });
});

describe('a throw', () => {
  it('goes as far and as long as the platform says for a speed', () => {
    // By hand: friction 0.015 times 9.80665 * 39.37 * 160 * 0.84 is 778.35; for 1000 px/s the log is ln(350 / 778.35) =
    // -0.7992, the rate ln 0.78 / ln 0.9 = 2.3582. Time 1000 e^(-0.7992 / 1.3582) = 555 ms, way 778.35 e^(-0.7992 * 2.3582 / 1.3582) = 194 px.
    expect(throwTime(1000)).toBeGreaterThan(553);
    expect(throwTime(1000)).toBeLessThan(557);
    expect(throwLength(1000)).toBeGreaterThan(193);
    expect(throwLength(1000)).toBeLessThan(196);
    // Faster goes farther, more than in proportion.
    expect(throwLength(4000) / throwLength(1000)).toBeGreaterThan(8);
  });

  it('starts at the speed of the finger and ends flat', () => {
    const thrown = throwOf({ vx: 1200, vy: 0 })!;
    const early = thrown.at(8).dx / 0.008;
    expect(early).toBeGreaterThan(1200 * 0.8);
    expect(early).toBeLessThan(1200 * 1.25);
    const late = (thrown.at(thrown.time).dx - thrown.at(thrown.time - 16).dx) / 0.016;
    expect(late).toBeLessThan(1200 * 0.05);
    expect(thrown.at(thrown.time).dx).toBeCloseTo(throwLength(1200), 6);
    expect(thrown.at(thrown.time).done).toBe(true);
    expect(thrown.at(thrown.time / 2).done).toBe(false);
  });

  it('only ever goes on', () => {
    let last = 0;
    for (let step = 1; step <= 200; step += 1) {
      const share = throwShare(step / 200);
      expect(share).toBeGreaterThanOrEqual(last);
      last = share;
    }
    expect(throwShare(0)).toBe(0);
    expect(throwShare(1)).toBe(1);
    expect(throwShare(2)).toBe(1);
  });

  it('keeps the direction of the drag', () => {
    const thrown = throwOf({ vx: -600, vy: 800 })!;
    const end = thrown.at(thrown.time);
    expect(end.dx / end.dy).toBeCloseTo(-0.75, 9);
    expect(Math.hypot(end.dx, end.dy)).toBeCloseTo(throwLength(1000), 6);
  });

  it('is none for a slow drag and is held to the greatest speed', () => {
    expect(throwOf({ vx: THROW.least - 1, vy: 0 })).toBeNull();
    expect(throwOf({ vx: 0, vy: 0 })).toBeNull();
    expect(throwOf({ vx: Number.NaN, vy: 0 })).toBeNull();
    const most = throwOf({ vx: 50000, vy: 0 })!;
    expect(most.at(most.time).dx).toBeCloseTo(throwLength(THROW.most), 6);
  });
});

describe('the ease of a short move', () => {
  it('starts and ends at rest and is half way at half time', () => {
    expect(ease(0)).toBe(0);
    expect(ease(1)).toBe(1);
    expect(ease(0.5)).toBe(0.5);
    expect(ease(-1)).toBe(0);
    expect(ease(3)).toBe(1);
    expect(ease(0.01)).toBeLessThan(0.001);
  });
});
