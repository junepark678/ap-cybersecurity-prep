import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectPixel, expectStyle, measure } from './harness.ts';
import { REQUIRED_VIEWPORTS, VIEWPORTS } from './viewports.ts';
import { SEPARATOR } from '../src/styles/tokens.ts';
import { galleryText } from '../src/text/gallery.ts';

/**
 * The primitive gallery of #73 (dist/gallery.html, development builds only), over HTTP in both browsers. Measurable
 * values come from the certified specs in specs/ui through the requirement helpers, so every assertion carries its
 * requirement, decision or ruling id; the same ids are the tests' tags.
 */
const SHELL = { width: 1909, height: 951 };
const FLOW = REQUIRED_VIEWPORTS[0];
test.use({ deviceScaleFactor: 1 });
const PERIOD = SEPARATOR.rhythm.reduce((sum, length) => sum + length, 0);

async function openGallery(page: Page, appUrl: string, viewport: { width: number; height: number } = SHELL) {
  await page.setViewportSize(viewport);
  expect(await page.evaluate(() => window.devicePixelRatio)).toBe(1);
  await page.goto(new URL('gallery.html', appUrl).href);
  await expect(page.getByRole('heading', { level: 1, name: galleryText.title })).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
const css = (locator: Locator, property: string, pseudo?: string) =>
  locator.evaluate((element, [name, after]) => getComputedStyle(element, after || null).getPropertyValue(name), [property, pseudo ?? ''] as const);
const cell = (page: Page, matrix: string, row: string, column: string, control: string) => page.locator(`#${matrix}-${row}-${column} ${control}`);
const activeDescription = (page: Page) => page.evaluate(() => {
  const active = document.activeElement as HTMLElement | null;
  return active ? `${active.tagName.toLowerCase()}:${active.getAttribute('aria-label') ?? active.textContent?.trim() ?? ''}` : 'none';
});
const focusVisible = (locator: Locator) => locator.evaluate(element => element.matches(':focus-visible'));

/** Dash rectangles of one separator: their widths and offsets as shares of the separator's own drawn width. */
async function dashShares(separator: Locator) {
  return separator.evaluate(element => {
    const whole = element.getBoundingClientRect();
    return {
      width: whole.width, height: whole.height,
      dashes: Array.from(element.querySelectorAll('rect'), rect => {
        const box = rect.getBoundingClientRect();
        return { height: box.height, share: box.width / whole.width, offset: (box.left - whole.left) / whole.width, fill: getComputedStyle(rect).fill };
      }),
    };
  });
}
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;

/** Checks every dash of a separator against the R2 rhythm: n periods, each the same share of the width. */
async function expectRhythm(separator: Locator, periods: number) {
  const { width, height, dashes } = await dashShares(separator);
  await expectBox(separator.locator('.Separator__svg'), 'UI-SEP-01', { property: 'height' });
  const colours = SEPARATOR.colours.length;
  expect(dashes).toHaveLength(periods * colours);
  const span = PERIOD * periods;
  let offset = 0;
  for (const [index, dash] of dashes.entries()) {
    expect(dash.height, `dash ${index} thickness`).toBeCloseTo(height, 2);
    const step = index % colours;
    // Within half a CSS pixel of the proportional position and length at this width.
    expect(Math.abs(dash.share - SEPARATOR.rhythm[step * 2] / span) * width, `dash ${index} length`).toBeLessThanOrEqual(0.5);
    expect(Math.abs(dash.offset - offset / span) * width, `dash ${index} position`).toBeLessThanOrEqual(0.5);
    expect(dash.fill, `dash ${index} colour`).toBe(rgb(SEPARATOR.colours[step]));
    offset += SEPARATOR.rhythm[step * 2] + SEPARATOR.rhythm[step * 2 + 1];
  }
  return { width, firstShare: dashes[0].share };
}

test.describe('primitive gallery', () => {
  for (const viewport of VIEWPORTS) {
    test(`fits ${viewport.width}×${viewport.height} and draws in the vendored faces`, { tag: ['@UI-FRAME-02', '@UI-TYPE-05'] }, async ({ page, appUrl, shot }) => {
      await openGallery(page, appUrl, viewport);
      await expectNoHorizontalOverflow(page);
      await expectStyle(page.locator('body'), 'background-color', 'UI-FRAME-02');
      await expectStyle(page.locator('body'), 'color', 'UI-TYPE-05');
      for (const [selector, family] of [['#type-ui p', 'Roboto'], ['#type-reading p', 'Noto Serif'], ['#type-code code', 'Roboto Mono']] as const) {
        expect(await css(page.locator(selector).first(), 'font-family')).toMatch(new RegExp(`^"?${family}"?,`));
        expect(await page.evaluate(name => document.fonts.check(`16px "${name}"`), family), `${family} is loaded`).toBe(true);
      }
      // Symbols the three families lack come from the vendored symbol face, which the samples have loaded.
      expect(await page.evaluate(() => document.fonts.check('16px "Noto Sans Math"', '≤∧⊕')), 'Noto Sans Math is loaded').toBe(true);
      await shot(`gallery-${viewport.width}x${viewport.height}`);
    });
  }

  test('shows every primitive in each of its states', async ({ page, appUrl, shot }) => {
    await openGallery(page, appUrl);
    const states = ['default', 'hover', 'focus', 'pressed', 'disabled'];
    const matrices: [string, string[], string][] = [
      ['pills', ['primary', 'secondary', 'outlined', 'dark', 'attention'], '.Pill'], ['pills-dark', ['on-dark'], '.Pill'],
      ['text', ['plain', 'toggle', 'underlined', 'link', 'danger'], '.TextButton'], ['tool', ['annotate', 'more'], '.ToolButton'],
      ['iconbutton', ['plain', 'off', 'on', 'choice'], '.IconButton'], ['checkbox', ['unchecked', 'checked'], '.Checkbox'],
    ];
    for (const [matrix, rows, control] of matrices) for (const row of rows) for (const state of states) {
      const target = cell(page, matrix, row, state, control);
      await expect(target, `${matrix} ${row} ${state}`).toHaveCount(1);
      if (state === 'disabled') await expect(control === '.Checkbox' ? target.locator('input') : target).toHaveAttribute(control === '.Checkbox' ? 'disabled' : 'aria-disabled', /.*/);
      else if (state !== 'default') await expect(target).toHaveClass(new RegExp(`is-${state}`));
    }
    const menuRows = page.locator('#menu-static .Menu__item');
    await expect(menuRows).toHaveCount(5);
    await expect(menuRows.nth(1)).toHaveClass(/is-hover/);
    await expect(menuRows.nth(2)).toHaveClass(/is-focus/);
    await expect(menuRows.nth(3)).toHaveClass(/is-pressed/);
    await expect(menuRows.nth(4)).toHaveAttribute('aria-disabled', 'true');
    for (const id of ['popover-above', 'popover-below', 'dialog-static-unchecked', 'dialog-static-checked', 'scrim-panel', 'scrim-dialog', 'separator-band', 'separator-bar', 'separator-frame', 'focus-samples'])
      await expect(page.locator(`#${id}`), id).toBeVisible();
    for (const [selector, size] of [['.Menu__icon', 18], ['.Dialog__icon', 22], ['.ToolButton__icon', 11]] as const) {
      const icon = page.locator(selector).first();
      await expect(icon).toHaveCSS('width', size + 'px');
      await expect(icon).toHaveCSS('height', size + 'px');
    }
    const icons = page.locator('#icons .Gallery__icon');
    expect(await icons.count()).toBeGreaterThanOrEqual(30);
    for (const id of await page.locator('section.Gallery__section').evaluateAll(sections => sections.map(section => section.id)))
      await shot(`section-${id}`, page.locator(`#${id}`));
  });

  test('the modal fits a 1280×768 window at 200% zoom', async ({ page, appUrl }) => {
    await openGallery(page, appUrl, { width: 640, height: 384 });
    await page.locator('#live-dialog .Pill').click();
    const panel = page.locator('.Dialog:not(.Dialog--inline) .Dialog__panel');
    await expect(panel).toBeVisible();
    const box = await measure(panel);
    expect(box.y).toBeGreaterThanOrEqual(0);
    expect(box.y + box.height).toBeLessThanOrEqual(384);
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
  });

  for (const viewport of [SHELL, ...REQUIRED_VIEWPORTS]) {
    test(`separator rhythm scales with its container at ${viewport.width}×${viewport.height}`, { tag: ['@UI-SEP-01', '@UI-SEP-02', '@R2'] }, async ({ page, appUrl, shot }) => {
      await openGallery(page, appUrl, viewport);
      // The rule under the masthead spans the window; the bar rule spans the 664 px column (or less on a narrow window).
      const band = page.locator('.Gallery > .Separator');
      const bar = page.locator('#separator-bar .Separator');
      await expectBox(band, 'UI-SEP-01', { property: 'height' });
      await expectBox(bar, 'UI-SEP-01', { property: 'height' });
      await checkRequirement('UI-SEP-02', async () => {
        const wide = await expectRhythm(band, SEPARATOR.periods.band);
        expect(Math.abs(wide.width - viewport.width), 'the band rule spans the window').toBeLessThanOrEqual(20);
        const narrow = await expectRhythm(bar, SEPARATOR.periods.bar);
        // Same ruling, same proportions: the first dash is 28/1920 of a band rule and 28/672 of a bar rule at any width.
        expect(wide.firstShare).toBeCloseTo(SEPARATOR.rhythm[0] / (PERIOD * SEPARATOR.periods.band), 4);
        expect(narrow.firstShare).toBeCloseTo(SEPARATOR.rhythm[0] / (PERIOD * SEPARATOR.periods.bar), 4);
      });
      await checkRequirement('R2', async () => {
        for (const separator of await page.locator('#separator-frame .Separator').all())
          await expectRhythm(separator, (await separator.getAttribute('class'))!.includes('--bar') ? SEPARATOR.periods.bar : SEPARATOR.periods.band);
        expect(await page.locator('.Separator').evaluateAll(all => all.every(element => element.getAttribute('aria-hidden') === 'true')), 'decorative only').toBe(true);
      });
      await shot(`separator-${viewport.width}x${viewport.height}`, page.locator('#separator'));
    });
  }

});

// Some primitives serve both the shell and Section II. Check each at both certified sizes.
for (const reference of [SHELL, FLOW]) {
  test.describe(`primitive gallery at ${reference.width}×${reference.height}`, () => measureControls(reference));
}

function measureControls(reference: { width: number; height: number }) {
  const prefix = reference === SHELL ? 'shell-' : 'flow-';
  test('pill sizes, fills and radii', { tag: ['@UI-FOOT-03', '@UI-FOOT-04', '@UI-FOOT-05', '@UI-FOOT-06', '@UI-HEAD-06', '@UI-NAV-10', '@UI-DIR-04', '@UI-ANN-09', '@UI-ANN-10', '@UI-UBK-08', '@UI-UBK-12', '@UI-TYPE-05'] }, async ({ page, appUrl }) => {
    await openGallery(page, appUrl, reference);
    const sized = (key: string, index: number) => page.locator(`#pill-size-${key}-${index} .Pill`);
    await expectBox(sized('nav', 0), 'UI-FOOT-04');
    await expectBox(sized('nav', 1), 'UI-FOOT-04');
    await checkRequirement('UI-FOOT-06', async () => {
      const [next, back] = [await measure(sized('nav', 0)), await measure(sized('nav', 1))];
      expect([back.width, back.height], 'Back is a pill identical in size to Next').toEqual([next.width, next.height]);
      expect(await css(sized('nav', 1), 'background-color')).toBe(await css(sized('nav', 0), 'background-color'));
    });
    await expectStyle(sized('nav', 0), 'background-color', 'UI-FOOT-05');
    await expectBox(sized('question', 2), 'UI-FOOT-03');
    await expectStyle(sized('question', 2), 'background-color', 'UI-TYPE-05');
    await checkRequirement('UI-FOOT-03', async () => expect(await css(sized('question', 2), 'border-top-left-radius')).toBe('6px'));
    await expectBox(sized('hide', 3), 'UI-HEAD-06');
    await expectBox(sized('review', 4), 'UI-NAV-10');
    await expectBox(sized('close', 5), 'UI-DIR-04');
    await expectBox(sized('save', 6), 'UI-ANN-09');
    await expectStyle(sized('save', 6), 'background-color', 'UI-ANN-10');
    await expectBox(sized('resume', 7), 'UI-UBK-08');
    await expectStyle(sized('resume', 7), 'background-color', 'UI-UBK-12');
    for (const [key, index, id] of [['nav', 0, 'UI-FOOT-04'], ['hide', 3, 'UI-HEAD-06'], ['review', 4, 'UI-NAV-10']] as const)
      await checkRequirement(id, async () => {
        const box = await measure(sized(key, index));
        expect(Number.parseFloat(await css(sized(key, index), 'border-top-left-radius')), 'fully rounded ends').toBeGreaterThanOrEqual(box.height / 2);
      });
    // Labels fit inside their pills (no clipped text at the measured sizes).
    for (const pill of await page.locator('#pill-sizes .Pill').all())
      expect(await pill.evaluate(element => element.scrollWidth <= element.clientWidth), await pill.innerText()).toBe(true);
  });

  test('tool, mark and eliminator controls', { tag: ['@UI-NAV-04', '@UI-HEAD-09', '@UI-HEAD-10', '@UI-ANN-18', '@UI-QBAR-04', '@UI-QBAR-05', '@UI-QBAR-06', '@DEC-11'] }, async ({ page, appUrl, shot }) => {
    await openGallery(page, appUrl, reference);
    await expectBox(cell(page, 'iconbutton', 'plain', 'default', '.IconButton__icon path'), 'UI-NAV-04', { property: 'width' });
    const focused = cell(page, 'tool', 'more', 'focus', '.ToolButton');
    await expectBox(focused, 'UI-HEAD-10');
    const ring = await measure(focused);
    const label = await measure(focused.locator('.ToolButton__label'));
    const inset = Number.parseFloat(await css(focused, 'outline-width'));
    expect(label.x - ring.x).toBeGreaterThan(inset);
    expect(ring.x + ring.width - label.x - label.width).toBeGreaterThan(inset);
    await expectBox(cell(page, 'tool', 'annotate', 'default', '.ToolButton__label'), 'UI-HEAD-09');
    await expectStyle(cell(page, 'tool', 'annotate', 'muted', '.ToolButton'), 'color', 'UI-ANN-18');
    await checkRequirement('UI-ANN-18', async () => expect(await css(cell(page, 'tool', 'annotate', 'muted', '.ToolButton__label'), 'background-color', '::after')).toBe('rgba(0, 0, 0, 0)'));
    await checkRequirement('UI-HEAD-10', async () => {
      const underline = cell(page, 'tool', 'more', 'open', '.ToolButton__label');
      expect(await css(underline, 'height', '::after'), 'the open underline is 2 px').toBe('2px');
      expect(await css(underline, 'background-color', '::after')).toBe(rgb('#1c1c1c'));
    });
    await expectBox(page.locator('#mark-unmarked .Icon'), 'UI-QBAR-04');
    await expectBox(cell(page, 'iconbutton', 'off', 'default', '.IconButton'), 'UI-QBAR-06');
    await expectBox(cell(page, 'iconbutton', 'on', 'default', '.IconButton'), 'UI-QBAR-06');
    await checkRequirement('UI-QBAR-06', async () => expect(await css(cell(page, 'iconbutton', 'on', 'default', '.IconButton'), 'background-color')).toBe(rgb('#4356a6')));

    // Live: marking turns the bookmark red and the label bold; the eliminator toggles on and off.
    const mark = page.locator('#live-mark .TextButton');
    await expect(mark).toHaveAttribute('aria-pressed', 'false');
    await mark.click();
    await expect(mark).toHaveAttribute('aria-pressed', 'true');
    await expectStyle(mark.locator('.Icon'), 'color', 'UI-QBAR-05');
    await expectBox(mark.locator('.Icon'), 'UI-QBAR-04');
    expect(await css(mark.locator('.TextButton__label'), 'font-weight')).toBe('700');
    const eliminator = page.locator('#live-eliminator .IconButton');
    await eliminator.click();
    await expect(eliminator).toHaveAttribute('aria-pressed', 'true');
    await page.mouse.move(0, 0);
    await checkRequirement('UI-QBAR-06', async () => expect(await css(eliminator, 'background-color')).toBe(rgb('#4356a6')));
    await shot(prefix + 'live-marked', page.locator('#live'));
    await eliminator.click();
    await expect(eliminator).toHaveAttribute('aria-pressed', 'false');
  });

  test('real hover, press and keyboard focus look like the forced-state samples', { tag: ['@DEC-10', '@DEC-11', '@UI-FOCUS-01', '@UI-DIR-05'] }, async ({ page, appUrl, shot }) => {
    await openGallery(page, appUrl, reference);
    const pairs: [string, string, string, string][] = [
      ['pills', 'primary', '.Pill', 'background-color'], ['pills', 'secondary', '.Pill', 'background-color'],
      ['pills', 'outlined', '.Pill', 'background-color'], ['pills', 'dark', '.Pill', 'background-color'],
      ['pills', 'attention', '.Pill', 'background-color'], ['text', 'plain', '.TextButton', 'background-color'],
      ['tool', 'more', '.ToolButton', 'background-color'], ['iconbutton', 'plain', '.IconButton', 'background-color'],
      ['iconbutton', 'off', '.IconButton', 'background-color'], ['iconbutton', 'on', '.IconButton', 'background-image'],
    ];
    await checkRequirement('DEC-11', async () => {
      // DEC-11 values are independent of both the generated tokens and the forced-state samples.
      for (const [row, hover, pressed] of [
        ['primary', '#005da6', '#005190'], ['attention', '#e0be2c', '#c2a426'],
        ['dark', '#333333', '#464646'], ['secondary', '#f5f5f5', '#eeeeee'],
        ['outlined', '#f5f5f5', '#eeeeee'],
      ]) {
        for (const [state, fill] of [['hover', hover], ['pressed', pressed], ['disabled', '#e6e6e6']])
          await expect(cell(page, 'pills', row, state, '.Pill')).toHaveCSS('background-color', rgb(fill));
        await expect(cell(page, 'pills', row, 'disabled', '.Pill')).toHaveCSS('color', rgb('#767676'));
      }
      for (const [matrix, row, control] of [['text', 'plain', '.TextButton'], ['tool', 'more', '.ToolButton'], ['iconbutton', 'plain', '.IconButton']]) {
        await expect(cell(page, matrix, row, 'hover', control)).toHaveCSS('background-color', rgb('#eeeeee'));
        await expect(cell(page, matrix, row, 'pressed', control)).toHaveCSS('background-color', rgb('#e0e0e0'));
      }
      for (const [matrix, row, control, property] of pairs) {
        const live = cell(page, matrix, row, 'default', control);
        const rest = await css(live, property);
        await live.hover();
        expect(await css(live, property), `${matrix} ${row} hover`).toBe(await css(cell(page, matrix, row, 'hover', control), property));
        if (row === 'primary') { await shot(prefix + 'real-hover-primary', page.locator('#pills')); await live.hover(); }
        await page.mouse.down();
        expect(await css(live, property), `${matrix} ${row} pressed`).toBe(await css(cell(page, matrix, row, 'pressed', control), property));
        await page.mouse.move(0, 0);
        await page.mouse.up();
        expect(await css(live, property), `${matrix} ${row} at rest`).toBe(rest);
      }
      // A disabled control does not react to the pointer.
      const disabled = cell(page, 'pills', 'primary', 'disabled', '.Pill');
      const before = await css(disabled, 'background-color');
      await disabled.hover();
      expect(await css(disabled, 'background-color')).toBe(before);
      await page.mouse.move(0, 0);
    });

    // DEC-10: a pointer press on a button draws no ring.
    await checkRequirement('DEC-10', async () => {
      const pill = cell(page, 'pills', 'secondary', 'default', '.Pill');
      await pill.click();
      expect(await focusVisible(pill)).toBe(false);
      expect(await css(pill, 'outline-style')).toBe('none');
    });

    // The keyboard ring: Tab from the field into the live samples' neighbours shows the same ring as the forced sample.
    const field = page.locator('#live-field input');
    await field.click();
    await expectStyle(field, 'outline-color', 'UI-FOCUS-01');
    await page.keyboard.press('Shift+Tab');
    const focused = page.locator(':focus');
    expect(await focusVisible(focused), `keyboard focus on ${await activeDescription(page)} is visible`).toBe(true);
    await expectStyle(focused, 'outline-color', 'UI-FOCUS-01');
    await expectStyle(focused, 'outline-width', 'UI-DIR-05');
    await shot(prefix + 'real-keyboard-focus', page.locator('#live'));
    for (const sample of await page.locator('#focus-samples > *').all()) {
      const ringed = (await sample.evaluate(element => element.classList.contains('is-focus'))) ? sample : sample.locator('.is-focus');
      await expectStyle(ringed, 'outline-color', 'UI-FOCUS-01');
      await expectStyle(ringed, 'outline-width', 'UI-DIR-05');
    }
    await expectStyle(cell(page, 'checkbox', 'checked', 'focus', '.Checkbox__box'), 'outline-color', 'UI-FOCUS-01');
  });

  test('scrims dim a white page to the measured colours', { tag: ['@UI-DIR-02', '@UI-DLG-05'] }, async ({ page, appUrl }) => {
    await openGallery(page, appUrl, reference);
    for (const [id, requirement] of [['scrim-panel', 'UI-DIR-02'], ['scrim-dialog', 'UI-DLG-05']] as const) {
      const stage = page.locator(`#${id}`);
      await stage.scrollIntoViewIfNeeded();
      const box = await measure(stage);
      await expectPixel(page, { x: Math.round(box.x + box.width - 12), y: Math.round(box.y + 12) }, requirement);
    }
  });

  test('dialog traps focus, closes on Escape and returns focus to its opener', { tag: ['@UI-DLG-02', '@UI-DLG-03', '@UI-DLG-04', '@UI-DLG-05', '@UI-DLG-06', '@UI-DLG-08', '@UI-DLG-11'] }, async ({ page, appUrl, shot }) => {
    await openGallery(page, appUrl, reference);
    const opener = page.locator('#live-dialog .Pill');
    const dialog = page.locator('#live').getByRole('dialog', { name: galleryText.sampleDialogTitle });
    const panel = page.locator('.Dialog:not(.Dialog--inline) .Dialog__panel');
    const checkbox = panel.locator('.Checkbox__input');
    const confirm = panel.locator('.Dialog__actions .Pill');
    const openDialog = async () => {
      await opener.focus();
      await page.keyboard.press('Enter');
      await expect(dialog).toBeVisible();
      await expect(dialog).toHaveAttribute('aria-modal', 'true');
    };

    await openDialog();
    // Focus moves in, to the first control of the body.
    await expect(checkbox).toBeFocused();
    await page.mouse.click(50, 50);
    await expect(checkbox).toBeFocused();
    await page.keyboard.press('Space');
    await expect(checkbox).toBeChecked();
    await page.keyboard.press('Space');
    await expect(checkbox).not.toBeChecked();
    await expectBox(panel, 'UI-DLG-02');
    await expectBox(panel, 'UI-DLG-03', { property: 'height' });
    await expectBox(panel, 'UI-DLG-04', { property: 'y', box: box => ({ ...box, y: box.y / reference.height * 100 }) });
    await checkRequirement('UI-DLG-11', async () => {
      const box = await measure(panel);
      expect(Math.abs(box.x - (reference.width - box.x - box.width))).toBeLessThanOrEqual(10);
    });
    await expectPixel(page, { x: 6, y: Math.round(reference.height / 2) }, 'UI-DLG-05');
    await shot(prefix + 'dialog-open', 'viewport');

    // Tab and Shift+Tab cycle inside the panel: Close, checkbox, return link, confirm.
    const seen: string[] = [];
    for (let step = 0; step < 5; step += 1) {
      await page.keyboard.press('Tab');
      expect(await page.evaluate(() => Boolean(document.activeElement?.closest('.Dialog__panel'))), 'Tab stays in the dialog').toBe(true);
      seen.push(await activeDescription(page));
    }
    expect(seen.slice(0, 4)).toEqual([`button:${galleryText.returnToSection}`, `button:${galleryText.endSection}`, `button:${galleryText.close}`, 'input:']);
    expect(seen[4]).toBe(seen[0]);
    for (let step = 0; step < 4; step += 1) {
      await page.keyboard.press('Shift+Tab');
      expect(await page.evaluate(() => Boolean(document.activeElement?.closest('.Dialog__panel'))), 'Shift+Tab stays in the dialog').toBe(true);
    }
    await expect(page.locator(':focus')).toHaveText(galleryText.returnToSection);
    // Focus sent outside (a script, a click through) comes back in.
    await page.evaluate(() => (document.querySelector('#live-field input') as HTMLElement).focus());
    expect(await page.evaluate(() => Boolean(document.activeElement?.closest('.Dialog__panel')))).toBe(true);

    // The confirm pill stays disabled until the box is checked (UI-DLG-06).
    await checkRequirement('UI-DLG-06', async () => {
      await expect(confirm).toHaveAttribute('aria-disabled', 'true');
      await confirm.click({ force: true }); // aria-disabled keeps it focusable, so Playwright would wait for it to enable
      await confirm.focus();
      await page.keyboard.press('Enter');
      await expect(dialog).toBeVisible();
      await checkbox.check();
      await expect(checkbox).toBeChecked();
      await expect(confirm).not.toHaveAttribute('aria-disabled', /.*/);
    });
    await shot(prefix + 'dialog-checked', 'viewport');

    await checkRequirement('UI-DLG-08', async () => {
      await page.keyboard.press('Escape');
      await expect(dialog).toHaveCount(0);
      await expect(opener).toBeFocused();
      // The close control and the return link close it too, and each returns focus to the opener.
      for (const control of [panel.getByRole('button', { name: galleryText.close }), panel.getByRole('button', { name: galleryText.returnToSection })]) {
        await openDialog();
        await control.click();
        await expect(dialog).toHaveCount(0);
        await expect(opener).toBeFocused();
      }
      await openDialog();
      await checkbox.check();
      await confirm.click();
      await expect(dialog).toHaveCount(0);
      await expect(opener).toBeFocused();
    });
  });

  test('menu: rows, hover, keys, alignment and focus return', { tag: ['@UI-MORE-03', '@UI-MORE-04', '@UI-MORE-05', '@UI-HEAD-10'] }, async ({ page, appUrl, shot }) => {
    await openGallery(page, appUrl, reference);
    await expectStyle(page.locator('#menu-static .Menu__item.is-hover'), 'background-color', 'UI-MORE-05');
    await expectBox(page.locator('#menu-static .Menu__item').first(), 'UI-MORE-04', { property: 'height' });

    const more = page.locator('#live-more .ToolButton');
    await more.focus();
    await page.keyboard.press('Enter');
    const menu = page.locator('#live-more').getByRole('menu', { name: galleryText.menuLabel });
    await expect(menu).toBeVisible();
    await expect(more).toHaveAttribute('aria-expanded', 'true');
    const rows = menu.getByRole('menuitem');
    await expect(rows).toHaveCount(5);
    await expect(rows.nth(0)).toBeFocused();
    for (let index = 0; index < 5; index += 1) await expectBox(rows.nth(index), 'UI-MORE-04', { property: 'height' });
    await checkRequirement('UI-MORE-03', async () => {
      const [list, label] = [await measure(menu), await measure(more.locator('.ToolButton__label'))];
      expect(Math.abs(list.x + list.width - (label.x + label.width)), 'menu right edge level with the underline').toBeLessThanOrEqual(2);
      expect(list.y, 'the menu opens below the control').toBeGreaterThan(label.y + label.height);
      expect(await css(more.locator('.ToolButton__label'), 'height', '::after')).toBe('2px');
    });
    await page.keyboard.press('ArrowDown');
    await expect(rows.nth(1)).toBeFocused();
    await page.keyboard.press('End');
    await expect(rows.nth(4)).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(rows.nth(0)).toBeFocused();
    await page.keyboard.press('ArrowUp');
    await expect(rows.nth(4)).toBeFocused();
    await page.keyboard.press('Home');
    await expect(rows.nth(0)).toBeFocused();
    await rows.nth(2).hover();
    await expectStyle(rows.nth(2), 'background-color', 'UI-MORE-05');
    expect(await css(rows.nth(2).locator('.Menu__label'), 'text-decoration-line')).toBe('underline');
    await shot(prefix + 'menu-open', page.locator('#live'));
    await page.keyboard.press('Escape');
    await expect(menu).toHaveCount(0);
    await expect(more).toBeFocused();
    await expect(more).toHaveAttribute('aria-expanded', 'false');
  });

  test('popover opens with a pointer and closes on Escape', { tag: ['@UI-NAV-02'] }, async ({ page, appUrl, shot }) => {
    await openGallery(page, appUrl, reference);
    await checkRequirement('UI-NAV-02', async () => {
      for (const popover of await page.locator('#popover .Popover').all()) {
        expect(await css(popover, 'border-top-left-radius')).toBe('8px');
        expect(await css(popover, 'box-shadow')).not.toBe('none');
      }
    });
    const pill = page.locator('#live-popover .Pill--question');
    await pill.click();
    const popover = page.locator('#live-popover .Popover');
    await expect(popover).toBeVisible();
    await expect(pill).toHaveAttribute('aria-expanded', 'true');
    // Our pointer (its size is ours): the popup opens above its opener with the caret centred on it.
    const [above, opener] = [await measure(popover), await measure(pill)];
    const caret = await measure(popover.locator('.Popover__caret'));
    expect(above.y + above.height, 'the popup sits above its opener').toBeLessThan(opener.y);
    expect(Math.abs(caret.x + caret.width / 2 - (opener.x + opener.width / 2)), 'the caret points at the opener').toBeLessThanOrEqual(1);
    await shot(prefix + 'popover-open', page.locator('#live'));
    await expect(popover.getByRole('button').first()).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(popover).toHaveCount(0);
    await expect(pill).toBeFocused();
  });
}

test('the line reader dims only the active one of two panes and follows the pointer in it (DEC-53)', { tag: ['@DEC-53', '@UI-LNR-03', '@UI-LNR-04'] }, async ({ page, appUrl, shot }) => {
  await openGallery(page, appUrl);
  const [left, right] = [page.locator('#line-reader-left'), page.locator('#line-reader-right')];
  await left.scrollIntoViewIfNeeded();
  await expect(left.locator('.LineReader')).toHaveCount(1);
  await expect(right.locator('.LineReader')).toHaveCount(0);
  await expectBox(left.locator('.LineReader__band'), 'UI-LNR-03');
  await checkRequirement('UI-LNR-04', async () => {
    const pane = await measure(right);
    await page.mouse.move(pane.x + pane.width / 2, pane.y + 10);
    await page.mouse.move(pane.x + pane.width / 2, pane.y + 120);
    await expect(right.locator('.LineReader')).toHaveCount(1);
    await expect(left.locator('.LineReader'), 'one mask at a time').toHaveCount(0);
    await expect.poll(async () => { const band = await measure(right.locator('.LineReader__band')); return band.y + band.height / 2 - pane.y; }).toBeCloseTo(120, 0);
  });
  await checkRequirement('DEC-53', async () => {
    await left.locator('.Gallery__readerPane').focus();
    await expect(left.locator('.LineReader')).toHaveCount(1);
    const start = (await measure(left.locator('.LineReader__band'))).y;
    await page.keyboard.press('ArrowDown');
    await expect.poll(async () => (await measure(left.locator('.LineReader__band'))).y - start).toBeCloseTo(22, 0);
  });
  await shot('line-reader-two-panes', page.locator('#line-reader'));
});
