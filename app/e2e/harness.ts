import { test, type Locator, type Page } from '@playwright/test';
import { recordAssertion, type AssertionScope } from './support/coverage.ts';
import { requirementsDir } from './support/paths.ts';
import { decodePng } from './support/png.ts';
import { citableIds, readRequirement, type Requirement } from './support/requirements.ts';

const BOX_PROPERTIES = ['x', 'y', 'width', 'height'] as const;
type BoxProperty = (typeof BOX_PROPERTIES)[number];

export type BoxOptions = {
  /** Measure this property instead of the record's own (records without a property default to width). */
  property?: BoxProperty;
  /** A box derived from the element (an outline drawn outside it, for example) instead of its border box. */
  box?: (box: Box) => Box;
};

export type RequirementHelpers = {
  /** A box property, or for a px-wh record ([width, height]) both, within the record's tolerance. */
  expectBox(locator: Locator, requirementId: string, options?: BoxOptions): Promise<void>;
  /** A computed style: numbers within tolerance, hex-rgb colours per channel within tolerance, other strings exactly. */
  expectStyle(locator: Locator, property: string, requirementId: string): Promise<void>;
  /** The rendered colour at a page point (CSS px), per channel within the record's tolerance (a hex-rgb record). */
  expectPixel(page: Page, point: { x: number; y: number }, requirementId: string): Promise<void>;
  /**
   * A check of a requirement, decision or ruling that has no single measurable value (UI-SEP-02, DEC-10, R2): the id
   * must exist in the requirements directory, the check runs, and the id is recorded in the coverage report.
   */
  checkRequirement(requirementId: string, check: () => unknown): Promise<void>;
};

const HEX = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i;
const parseHex = (value: string) => { const match = HEX.exec(value); return match ? [1, 2, 3].map(index => Number.parseInt(match[index], 16)) : undefined; };
/** rgb() and rgba() as getComputedStyle reports them; a colour with alpha must be opaque to compare. */
function parseComputedColour(value: string): number[] | undefined {
  const match = /^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)$/.exec(value.trim());
  if (!match || (match[4] !== undefined && Number(match[4]) !== 1)) return undefined;
  return [1, 2, 3].map(index => Math.round(Number(match[index])));
}
function compareColour(id: string, actual: number[], requirement: Requirement, what: string): void {
  const expected = parseHex(String(requirement.value))!;
  const tolerance = requirement.tolerance ?? 0;
  if (actual.some((channel, index) => Math.abs(channel - expected[index]) > tolerance))
    throw new Error(`Requirement ${id}: ${what} is rgb(${actual.join(', ')}), expected ${requirement.value} ± ${tolerance} per channel (${requirement.source})`);
}

/**
 * The requirement helpers over one requirements directory. Each takes the value and the tolerance from the
 * `requirements-*.yaml` record with that id (or its decisions.md override), fails with the id in the message when the
 * page disagrees, and records the id in the coverage report under `scope`. The exported set below reads `specs/ui`
 * (or `APCY_REQUIREMENTS_DIR`); the self-tests build their own over synthetic fixtures.
 */
export function requirementHelpers(options: { dir: () => string | undefined; scope: AssertionScope }): RequirementHelpers {
  const lookup = (id: string) => {
    const dir = options.dir();
    if (!dir) throw new Error(`Requirement ${id}: no requirements directory is configured.`);
    return readRequirement(dir, id);
  };
  const record = (id: string) => {
    const info = test.info();
    recordAssertion(options.scope, id, info.project.name, info.titlePath.join(' > '));
  };
  return {
    async expectBox(locator, id, options = {}) {
      const requirement = lookup(id);
      const pair = Array.isArray(requirement.value) && requirement.unit === 'px-wh' && requirement.value.length === 2;
      if ((typeof requirement.value !== 'number' && !pair) || requirement.tolerance === undefined)
        throw new Error(`Requirement ${id} (${requirement.source}): expectBox needs a numeric value and tolerance, found ${JSON.stringify(requirement.value)}`);
      const property = options.property ?? requirement.property;
      if (!pair && !(BOX_PROPERTIES as readonly string[]).includes(property))
        throw new Error(`Requirement ${id} (${requirement.source}): box property ${property} is not one of ${BOX_PROPERTIES.join(', ')}`);
      const measured = await locator.boundingBox();
      if (!measured) throw new Error(`Requirement ${id}: the element has no measurable box`);
      const box = options.box ? options.box(measured) : measured;
      record(id);
      const checks: [BoxProperty, number][] = pair ? [['width', (requirement.value as number[])[0]], ['height', (requirement.value as number[])[1]]] : [[property as BoxProperty, requirement.value as number]];
      for (const [name, expected] of checks)
        if (Math.abs(box[name] - expected) > requirement.tolerance)
          throw new Error(`Requirement ${id}: ${name} is ${box[name]}, expected ${expected} ± ${requirement.tolerance} (${requirement.source})`);
    },
    async expectStyle(locator, property, id) {
      const requirement = lookup(id);
      const actual = await locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);
      record(id);
      if (requirement.unit === 'hex-rgb' && typeof requirement.value === 'string' && parseHex(requirement.value)) {
        const colour = parseComputedColour(actual);
        if (!colour) throw new Error(`Requirement ${id}: ${property} is "${actual}", which is not an opaque colour (${requirement.source})`);
        compareColour(id, colour, requirement, property);
      } else if (Array.isArray(requirement.value)) {
        throw new Error(`Requirement ${id} (${requirement.source}): expectStyle cannot compare a list value`);
      } else if (typeof requirement.value === 'number') {
        const numeric = Number.parseFloat(actual);
        if (Number.isNaN(numeric)) throw new Error(`Requirement ${id}: ${property} is "${actual}", which is not a number (${requirement.source})`);
        if (requirement.tolerance === undefined || Math.abs(numeric - requirement.value) > requirement.tolerance)
          throw new Error(`Requirement ${id}: ${property} is ${actual}, expected ${requirement.value} ± ${requirement.tolerance} (${requirement.source})`);
      } else if (actual !== requirement.value)
        throw new Error(`Requirement ${id}: ${property} is "${actual}", expected "${requirement.value}" (${requirement.source})`);
    },
    async expectPixel(page, point, id) {
      const requirement = lookup(id);
      if (requirement.unit !== 'hex-rgb' || typeof requirement.value !== 'string' || !parseHex(requirement.value))
        throw new Error(`Requirement ${id} (${requirement.source}): expectPixel needs a hex-rgb value, found ${JSON.stringify(requirement.value)}`);
      const image = decodePng(await page.screenshot({ clip: { x: point.x, y: point.y, width: 1, height: 1 }, animations: 'disabled', caret: 'hide' }));
      record(id);
      const [r, g, b] = image.pixel(0, 0);
      compareColour(id, [r, g, b], requirement, `the pixel at (${point.x}, ${point.y})`);
    },
    async checkRequirement(id, check) {
      const dir = options.dir();
      if (!dir) throw new Error(`Requirement ${id}: no requirements directory is configured.`);
      if (!citableIds(dir).has(id)) throw new Error(`Requirement ${id} is not defined in ${dir} (requirements-*.yaml or decisions.md)`);
      record(id);
      await check();
    },
  };
}

export const { expectBox, expectStyle, expectPixel, checkRequirement } = requirementHelpers({ dir: requirementsDir, scope: 'app' });

/** Advances the page's installed fake clock (call `page.clock.install()` first); the default is an 80 minute section. */
export async function advanceExamClock(page: Page, milliseconds = 80 * 60_000): Promise<void> {
  await page.clock.fastForward(milliseconds);
}

export type Modifier = 'Shift' | 'Control' | 'Alt' | 'Meta';

/**
 * Presses a key by its physical `code` (`KeyA`, `Digit1`, `Tab`, `F6`), holding the modifiers around it. The page
 * sees `event.code` as given; `event.key` is whatever the engine derives and may differ per layout.
 */
export async function pressCode(page: Page, code: string, modifiers: Modifier[] = []): Promise<void> {
  for (const modifier of modifiers) await page.keyboard.down(modifier);
  try { await page.keyboard.press(code); }
  finally { for (const modifier of [...modifiers].reverse()) await page.keyboard.up(modifier); }
}

/**
 * Dispatches a `keydown` with an exact `code` and `key` to a locator, for cases an engine will not produce itself
 * (ADR 0002 section 5: WebKitGTK reported Shift+Tab with the key `Unidentified`).
 */
export async function dispatchKeyByCode(locator: Locator, code: string, init: { key?: string; modifiers?: Modifier[]; type?: 'keydown' | 'keyup' } = {}): Promise<void> {
  const modifiers = init.modifiers ?? [];
  await locator.dispatchEvent(init.type ?? 'keydown', {
    code, key: init.key ?? 'Unidentified', bubbles: true, cancelable: true,
    shiftKey: modifiers.includes('Shift'), ctrlKey: modifiers.includes('Control'),
    altKey: modifiers.includes('Alt'), metaKey: modifiers.includes('Meta'),
  });
}

export type Box = { x: number; y: number; width: number; height: number };

export async function measure(locator: Locator): Promise<Box> {
  const box = await locator.boundingBox();
  if (!box) throw new Error('The element has no measurable box');
  return box;
}

/** The page must not scroll sideways: the document is no wider than the viewport. */
export async function expectNoHorizontalOverflow(page: Page): Promise<void> {
  const { scrollWidth, clientWidth } = await page.evaluate(() => ({ scrollWidth: document.documentElement.scrollWidth, clientWidth: document.documentElement.clientWidth }));
  if (scrollWidth > clientWidth) throw new Error(`The page overflows horizontally: scrollWidth ${scrollWidth} > clientWidth ${clientWidth}`);
}

/** `inner` lies inside `outer`, allowing `slack` pixels for sub-pixel rounding. */
export async function expectInside(inner: Locator, outer: Locator, slack = 0.5): Promise<void> {
  const [a, b] = [await measure(inner), await measure(outer)];
  const inside = a.x >= b.x - slack && a.y >= b.y - slack && a.x + a.width <= b.x + b.width + slack && a.y + a.height <= b.y + b.height + slack;
  if (!inside) throw new Error(`Box ${JSON.stringify(a)} is not inside ${JSON.stringify(b)}`);
}
