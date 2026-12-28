import { describe, expect, it } from 'vitest';
import { wt } from '../../text/calculator-workspace';
import { padOf, type PadPage } from './pad-keys';

const PAGES: readonly PadPage[] = ['numbers', 'functions', 'letters'];
const ids = (wide: boolean, page: PadPage) => padOf(page, wide).flat().map(key => key.id);

describe('the keypad\'s keys (#717)', () => {
  it('has keys for what the engine knows of a list, for percent and for the prime (#720)', () => {
    const keys = padOf('functions', false).flat();
    const press = (id: string) => keys.find(key => key.id === id)?.press;
    expect([press('mean'), press('median'), press('stdev'), press('percent'), press('prime')]).toEqual(['mean', 'median', 'stdev', '%', '\'']);
    expect(keys.find(key => key.id === 'stdev')!.held).toMatchObject({ press: 'stdevp' });
    // The comparisons that are also so give theirs to a long press.
    expect(keys.find(key => key.id === 'less')!.held).toMatchObject({ press: '<=' });
    expect(keys.find(key => key.id === 'greater')!.held).toMatchObject({ press: '>=' });
  });

  it('gives ∞ on a long press of the integral, whose bound it is, wherever that key stands (#720)', () => {
    for (const [page, wide] of [['functions', false], ['functions', true], ['numbers', true]] as const) {
      expect(padOf(page, wide).flat().find(key => key.id === 'integral')!.held, `${page} ${wide}`).toMatchObject({ face: '∞', press: 'infinity', name: 'keyInfinity' });
    }
  });

  it('has the derivative and the integral on the page that is seen first, where the keys have a desktop\'s room', () => {
    expect(ids(true, 'numbers')).toEqual(expect.arrayContaining(['derivative', 'integral', 'greater', 'abs']));
    expect(padOf('numbers', true).flat().find(key => key.id === 'derivative')?.press).toBe('derivative');
    expect(padOf('numbers', true).flat().find(key => key.id === 'integral')?.press).toBe('integral');
    // Nothing of the page as it was goes for them, and they stay on the page of the functions.
    expect(ids(true, 'numbers')).toEqual(expect.arrayContaining(ids(false, 'numbers')));
    expect(ids(true, 'functions')).toEqual(expect.arrayContaining(['derivative', 'integral']));
    expect(ids(false, 'numbers')).not.toContain('derivative');
    // Beside the functions it has the brackets and the comma of a list, which a phone has among its numbers.
    expect(ids(true, 'functions').filter(id => !ids(false, 'functions').includes(id))).toEqual(['open', 'close', 'comma', 'e']);
    expect(ids(false, 'numbers')).toEqual(expect.arrayContaining(['open', 'close', 'comma']));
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
    expect(padOf('functions', true)[0]).toHaveLength(9);
    expect(padOf('functions', false)[0]).toHaveLength(8);
    expect(padOf('letters', false)[0]).toHaveLength(10);
  });

  it('has a spoken name for every key and for what a long press gives, with nothing left to fill in', () => {
    for (const wide of [false, true]) for (const page of PAGES) for (const key of padOf(page, wide).flat()) {
      for (const named of [key, ...(key.held ? [key.held] : [])]) expect(wt(named.name, named.nameValues), key.id).not.toMatch(/\{\w+\}/);
    }
    expect(wt('keyLetter', padOf('numbers', false)[0]![0]!.nameValues)).toBe('x');
  });

  it('has a short sign for the relative that stands beside a key: the inverse is the raised −1', () => {
    const sin = padOf('functions', true).flat().find(key => key.id === 'sin')!;
    expect(sin.held).toMatchObject({ face: 'sin^−1', mark: '^−1', press: 'asin' });
    expect(padOf('functions', true).flat().find(key => key.id === 'exp')!.held).toMatchObject({ face: '10^x' });
  });
});
