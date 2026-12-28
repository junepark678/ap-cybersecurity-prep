import type { Place, Step } from './edit';

/** Where a row of the field stands, in px from the top left of the sheet: its gaps, and the height of a caret in it. */
export interface RowPlace { readonly path: readonly Step[]; readonly gaps: readonly number[]; readonly top: number; readonly bottom: number }
export interface Area { readonly left: number; readonly right: number; readonly top: number; readonly bottom: number }
export interface Places { readonly rows: ReadonlyMap<string, RowPlace>; readonly atoms: ReadonlyMap<string, Area> }

const pathOf = (key: string): Step[] => (key ? key.split('/').map(step => { const [at, slot] = step.split('.'); return { at: Number(at), slot: Number(slot) }; }) : []);

/**
 * Chromium leaves room after a root for the widest form of its sign. It is taken back, so that what follows stands as
 * close as it does after anything else.
 */
export function tighten(sheet: Element): void {
  const roots = [...sheet.querySelectorAll<HTMLElement>('msqrt, mroot')];
  const spare = roots.map(root => {
    const under = root.querySelector(':scope > [data-row]')!.getBoundingClientRect();
    return Math.max(0, root.getBoundingClientRect().right - under.right - 1);
  });
  roots.forEach((root, index) => { root.style.marginRight = spare[index]! > 0.5 ? `${-spare[index]!}px` : ''; });
}

/** Reads the places of all gaps from the drawing. */
export function measure(sheet: Element): Places {
  const origin = sheet.getBoundingClientRect();
  const atoms = new Map<string, Area>();
  const counts = new Map<string, number>();
  for (const element of sheet.querySelectorAll('[data-atom]')) {
    const name = element.getAttribute('data-atom')!;
    const box = element.getBoundingClientRect();
    const spare = /^m(?:sqrt|root)$/.test(element.localName) ? parseFloat((element as HTMLElement).style.marginRight) || 0 : 0;
    atoms.set(name, { left: box.left - origin.left, right: box.right + spare - origin.left, top: box.top - origin.top, bottom: box.bottom - origin.top });
    const [key, at] = name.split(':') as [string, string];
    counts.set(key, Math.max(counts.get(key) ?? 0, Number(at) + 1));
  }
  const rows = new Map<string, RowPlace>();
  for (const element of sheet.querySelectorAll('[data-row]')) {
    const key = element.getAttribute('data-row')!;
    const count = counts.get(key) ?? 0;
    const size = parseFloat(getComputedStyle(element).fontSize);
    const strut = element.querySelector('[data-strut]')!.getBoundingClientRect();
    const box = element.getBoundingClientRect();
    const baseline = strut.bottom - origin.top;
    const gaps = Array.from({ length: count + 1 }, (_, at) => {
      const left = atoms.get(`${key}:${at - 1}`)?.right;
      const right = atoms.get(`${key}:${at}`)?.left;
      // An empty row has its caret in the middle of the box that is drawn for it.
      if (!count) return (box.left + box.right) / 2 - origin.left;
      return left === undefined ? right! : right === undefined ? left : (left + right) / 2;
    });
    rows.set(key, { path: pathOf(key), gaps, top: baseline - size * 0.86, bottom: baseline + size * 0.24 });
  }
  return { rows, atoms };
}

/** The gap of a row nearest to `x`. */
export const nearestGap = (row: RowPlace, x: number): Place => ({
  path: row.path, at: row.gaps.reduce((best, gap, at) => (Math.abs(gap - x) < Math.abs(row.gaps[best]! - x) ? at : best), 0)
});

/** The gap nearest to a point. Beside the whole formula it is one of its two ends. */
export function nearestPlace({ rows }: Places, x: number, y: number): Place {
  const whole = rows.get('')!;
  const last = whole.gaps.length - 1;
  if (x <= whole.gaps[0]!) return { path: [], at: 0 };
  if (x >= whole.gaps[last]!) return { path: [], at: last };
  let best: Place = { path: [], at: 0 };
  let least = Infinity;
  for (const row of rows.values()) {
    const above = y < row.top ? row.top - y : y > row.bottom ? y - row.bottom : 0;
    const place = nearestGap(row, x);
    const distance = Math.hypot(row.gaps[place.at]! - x, above * 1.5);
    if (distance < least) { least = distance; best = place; }
  }
  return best;
}
