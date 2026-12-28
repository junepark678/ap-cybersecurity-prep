import { describe, expect, it } from 'vitest';
import { axisTicks, short, written } from './ticks';

const labels = (ticks: ReturnType<typeof axisTicks>): string[] => ticks.ticks.map(tick => tick.label);

describe('a number as it is written', () => {
  it('has a real minus and powers of ten', () => {
    expect(written('-2.5')).toBe('−2.5');
    expect(written('2e6')).toBe('2×10⁶');
    expect(written('-5e-7')).toBe('−5×10⁻⁷');
    expect(written('1e12')).toBe('10¹²');
    expect(written('-1e-3')).toBe('−10⁻³');
    expect(written('0')).toBe('0');
  });
});

describe('the lines of an axis', () => {
  it('are 1, 2 or 5 times a power of ten apart', () => {
    // 20 units over 800 px, lines about 80 px apart: a step of 2.
    const two = axisTicks(-10, 10, 800, 80);
    expect(two.step).toBe(2);
    expect(labels(two)).toEqual(['−10', '−8', '−6', '−4', '−2', '0', '2', '4', '6', '8', '10']);
    expect(axisTicks(-10, 10, 400, 80).step).toBe(5);
    expect(axisTicks(-0.5, 0.5, 800, 80).step).toBe(0.1);
    expect(axisTicks(0, 3000, 600, 80).step).toBe(500);
  });

  it('have lighter lines between them: halves of a unit for a step of 2, fifths otherwise', () => {
    const two = axisTicks(0, 4, 160, 80);
    expect(two.step).toBe(2);
    expect(two.minor).toEqual([0.5, 1, 1.5, 2.5, 3, 3.5]);
    const five = axisTicks(0, 10, 200, 80);
    expect(five.step).toBe(5);
    expect(five.minor).toEqual([1, 2, 3, 4, 6, 7, 8, 9]);
  });

  it('show the digits that the step needs, far from zero too', () => {
    expect(labels(axisTicks(3.1196, 3.1204, 800, 100))).toEqual(['3.1196', '3.1197', '3.1198', '3.1199', '3.12', '3.1201', '3.1202', '3.1203', '3.1204']);
    expect(labels(axisTicks(-2e6, 2e6, 400, 100))).toEqual(['−2×10⁶', '−10⁶', '0', '10⁶', '2×10⁶']);
  });

  it('are multiples of pi for rows in radians', () => {
    // 4π over 800 px with lines about 80 px apart: a step of π/2.
    const ticks = axisTicks(-2 * Math.PI, 2 * Math.PI, 800, 80, 'pi');
    expect(ticks.step).toBeCloseTo(Math.PI / 2, 12);
    expect(labels(ticks)).toEqual(['−2π', '−3π/2', '−π', '−π/2', '0', 'π/2', 'π', '3π/2', '2π']);
    expect(labels(axisTicks(0, 1.1, 800, 100, 'pi'))).toEqual(['0', 'π/12', 'π/6', 'π/4', 'π/3']);
    expect(labels(axisTicks(0, 13, 300, 100, 'pi'))).toEqual(['0', '2π', '4π']);
  });

  it('are decimal again where no step of pi fits', () => {
    expect(axisTicks(0, 0.01, 800, 80, 'pi').step).toBe(0.001);
    expect(axisTicks(-5000, 5000, 400, 80, 'pi').step).toBe(2000);
  });

  it('are quarter turns for rows in degrees', () => {
    const ticks = axisTicks(-360, 360, 720, 80, 'degrees');
    expect(ticks.step).toBe(90);
    expect(labels(ticks)).toEqual(['−360', '−270', '−180', '−90', '0', '90', '180', '270', '360']);
    expect(ticks.minor).toContain(45);
    expect(axisTicks(-10, 10, 800, 80, 'degrees').step).toBe(2);
  });

  it('never run away on a huge span', () => {
    const ticks = axisTicks(-1e9, 1e9, 4000, 2);
    expect(ticks.ticks.length).toBeLessThanOrEqual(200);
    expect(ticks.minor.length).toBeLessThanOrEqual(1000);
  });
});

describe('a coordinate as people read it (#720)', () => {
  it('has five significant digits and never fewer than three decimals', () => {
    expect(short(18.780234)).toBe('18.780');
    expect(short(123.456789)).toBe('123.457');
    expect(short(1.7320508075688772)).toBe('1.7321');
    expect(short(4.068965517241379)).toBe('4.0690');
    expect(short(0.0123456)).toBe('0.012346');
    expect(short(-2999.99987)).toBe('−3000.000');
    expect(short(12345.6789)).toBe('12345.679');
  });

  it('leaves whole and short numbers as they are', () => {
    expect(short(3)).toBe('3');
    expect(short(2.5)).toBe('2.5');
    expect(short(-0.125)).toBe('−0.125');
    expect(short(3000)).toBe('3000');
    expect(short(0)).toBe('0');
  });

  it('shows no digit that the engine does not know', () => {
    expect(short(1.0471975511965976, '1.05')).toBe('1.05');
    expect(short(2, '2')).toBe('2');
    expect(short(1.0471975511965976, '1.0471975512')).toBe('1.0472');
    expect(short(2.5e-9, '2.5e-9')).toBe('2.5×10⁻⁹');
  });

  it('gives a number written with a power of ten five digits too', () => {
    expect(short(-7.34788079488e-16)).toBe('−7.3479×10⁻¹⁶');
    expect(short(1.79971173919423e-31, '1.79971173919423e-31')).toBe('1.7997×10⁻³¹');
    expect(short(6.02214076e23)).toBe('6.0221×10²³');
    expect(short(1e-9, '1e-9')).toBe('10⁻⁹');
  });

  it('reads what is less than a thousandth of a pixel as 0', () => {
    // The pole of r = 3 sin(theta) at theta = 2 pi, in a view where a pixel is a 36th.
    expect(short(-7.34788079488e-16, undefined, 1 / 36)).toBe('0');
    expect(short(1.79971173919423e-31, undefined, 1 / 36)).toBe('0');
    expect(short(-0.00002, undefined, 1 / 36)).toBe('0');
    // What a zoom tells apart stays.
    expect(short(0.00002, undefined, 1 / 36000)).toBe('0.00002');
    expect(short(0.00012345678, undefined, 1 / 36)).toBe('0.00012346');
    expect(short(2.5, '2.5', 1 / 36)).toBe('2.5');
  });
});
