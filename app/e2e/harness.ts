import { test, type Locator, type Page } from '@playwright/test';
import { recordAssertion, type AssertionScope } from './support/coverage.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';

const BOX_PROPERTIES = ['x', 'y', 'width', 'height'] as const;
type BoxProperty = (typeof BOX_PROPERTIES)[number];

export type RequirementHelpers = {
  expectBox(locator: Locator, requirementId: string): Promise<void>;
  expectStyle(locator: Locator, property: string, requirementId: string): Promise<void>;
};

/**
 * `expectBox` and `expectStyle` over one requirements directory. Both take the value and the tolerance from the
 * `requirements-*.yaml` record with that id, fail with the id in the message when the page disagrees, and record the
 * id in the coverage report under `scope`. The exported pair below reads the directory named by
 * `APCY_REQUIREMENTS_DIR`; the self-tests build their own over synthetic fixtures.
 */
export function requirementHelpers(options: { dir: () => string | undefined; scope: AssertionScope }): RequirementHelpers {
  const lookup = (id: string) => {
    const dir = options.dir();
    if (!dir) throw new Error(`Requirement ${id}: no requirements directory is configured. Set APCY_REQUIREMENTS_DIR; specs/ui is not wired in until the UI specs are certified.`);
    return readRequirement(dir, id);
  };
  const record = (id: string) => {
    const info = test.info();
    recordAssertion(options.scope, id, info.project.name, info.titlePath.join(' > '));
  };
  return {
    async expectBox(locator, id) {
      const requirement = lookup(id);
      if (typeof requirement.value !== 'number' || requirement.tolerance === undefined)
        throw new Error(`Requirement ${id} (${requirement.source}): expectBox needs a numeric value and tolerance, found ${JSON.stringify(requirement.value)}`);
      if (!(BOX_PROPERTIES as readonly string[]).includes(requirement.property))
        throw new Error(`Requirement ${id} (${requirement.source}): box property ${requirement.property} is not one of ${BOX_PROPERTIES.join(', ')}`);
      const box = await locator.boundingBox();
      if (!box) throw new Error(`Requirement ${id}: the element has no measurable box`);
      record(id);
      const actual = box[requirement.property as BoxProperty];
      if (Math.abs(actual - requirement.value) > requirement.tolerance)
        throw new Error(`Requirement ${id}: ${requirement.property} is ${actual}, expected ${requirement.value} ± ${requirement.tolerance} (${requirement.source})`);
    },
    async expectStyle(locator, property, id) {
      const requirement = lookup(id);
      const actual = await locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);
      record(id);
      if (typeof requirement.value === 'number') {
        const numeric = Number.parseFloat(actual);
        if (Number.isNaN(numeric)) throw new Error(`Requirement ${id}: ${property} is "${actual}", which is not a number (${requirement.source})`);
        if (requirement.tolerance === undefined || Math.abs(numeric - requirement.value) > requirement.tolerance)
          throw new Error(`Requirement ${id}: ${property} is ${actual}, expected ${requirement.value} ± ${requirement.tolerance} (${requirement.source})`);
      } else if (actual !== requirement.value)
        throw new Error(`Requirement ${id}: ${property} is "${actual}", expected "${requirement.value}" (${requirement.source})`);
    },
  };
}

export const { expectBox, expectStyle } = requirementHelpers({ dir: requirementsDir, scope: 'app' });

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
