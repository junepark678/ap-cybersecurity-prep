import { describe, expect, it } from 'vitest';
import { padOf, type PadPage } from './pad-keys';

const PAGES: readonly PadPage[] = ['numbers', 'functions', 'letters'];
const ids = (wide: boolean, page: PadPage) => padOf(page, wide).flat().map(key => key.id);

describe('the keypad\'s keys (#717)', () => {
  it('has the derivative and the integral on the page that is seen first, where the keys have a desktop\'s room', () => {
    expect(ids(true, 'numbers')).toEqual(expect.arrayContaining(['derivative', 'integral', 'greater', 'abs']));
    expect(padOf('numbers', true).flat().find(key => key.id === 'derivative')?.press).toBe('derivative');
    expect(padOf('numbers', true).flat().find(key => key.id === 'integral')?.press).toBe('integral');
    // Nothing of the page as it was goes for them, and they stay on the page of the functions.
    expect(ids(true, 'numbers')).toEqual(expect.arrayContaining(ids(false, 'numbers')));
    expect(ids(true, 'functions')).toEqual(expect.arrayContaining(['derivative', 'integral']));
    expect(ids(false, 'numbers')).not.toContain('derivative');
  });

  it('has rows of one length on every page, four of them, and no key twice on a page', () => {
    for (const wide of [false, true]) for (const page of PAGES) {
      const rows = padOf(page, wide);
      expect(rows).toHaveLength(4);
      expect(new Set(rows.map(row => row.length)).size, `${page} ${wide}`).toBe(1);
      expect(new Set(ids(wide, page)).size, `${page} ${wide}`).toBe(ids(wide, page).length);
    }
    expect(padOf('numbers', true)[0]).toHaveLength(9);
    expect(padOf('numbers', false)[0]).toHaveLength(8);
  });

  it('has a short sign for the relative that stands beside a key: the inverse is the raised −1', () => {
    const sin = padOf('functions', true).flat().find(key => key.id === 'sin')!;
    expect(sin.held).toMatchObject({ face: 'sin^−1', mark: '^−1', press: 'asin' });
    expect(padOf('functions', true).flat().find(key => key.id === 'exp')!.held).toMatchObject({ face: '10^x' });
  });
});
