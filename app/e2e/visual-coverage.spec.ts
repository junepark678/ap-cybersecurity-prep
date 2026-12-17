import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectInside, expectNoHorizontalOverflow, expectPixel, expectStyle, measure, pressCode, type Modifier } from './harness.ts';
import { pagePlatform } from './support/keys.ts';
import { decodePng } from './support/png.ts';
import { resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { LAYOUT_VIEWPORTS, REQUIRED_VIEWPORTS } from './viewports.ts';

const SHELL = { width: 1909, height: 951 };
const FLOW = REQUIRED_VIEWPORTS[0];
test.use({ viewport: SHELL, deviceScaleFactor: 1 });

async function openExam(page: Page, appUrl: string, sitting: SittingOptions = {}) {
  await seedSitting(page, sittingRecord(sitting));
  await page.goto(appUrl);
  await resumeFromHome(page);
  await expect(page.locator('.ExamFrame')).toHaveAttribute('data-section', sitting.section ?? 'I');
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

const button = (root: Page | Locator, name: string) => root.getByRole('button', { name, exact: true });

// Observe the requested physical key at the end of the bubble path, after the app's handlers.
async function expectPassThrough(page: Page, code: string, modifiers: Modifier[]) {
  const seen = await page.evaluateHandle(code => {
    const keys: KeyboardEvent[] = [];
    const listen = (event: KeyboardEvent) => {
      if (event.code !== code) return;
      keys.push(event);
      window.removeEventListener('keydown', listen);
    };
    window.addEventListener('keydown', listen);
    return keys;
  }, code);
  await pressCode(page, code, modifiers);
  const received = await seen.evaluate(keys => keys.map(event => ({
    prevented: event.defaultPrevented, ctrl: event.ctrlKey, alt: event.altKey, shift: event.shiftKey, meta: event.metaKey,
  })));
  await seen.dispose();
  expect(received, `${modifiers.join('+')}+${code}`).toEqual([{
    prevented: false, ctrl: modifiers.includes('Control'), alt: modifiers.includes('Alt'),
    shift: modifiers.includes('Shift'), meta: modifiers.includes('Meta'),
  }]);
}

// DEC-02, ADR 0002 §§3, 5, 7. Playwright can check delivery and the rendered result at effective
// zoom sizes. The desktop smoke must still prove that the host actually changes scale on each key.
for (const zoom of [1.25, 0.8, 1]) {
  test.describe(`effective page zoom ${zoom * 100}%`, () => {
    test.use({ viewport: { width: FLOW.width / zoom, height: FLOW.height / zoom }, deviceScaleFactor: zoom });
    test('the page leaves zoom and reset to the host and all three bands scale together', {
      tag: ['@UI-FRAME-08', '@DEC-02'],
    }, async ({ page, appUrl }) => {
      await openExam(page, appUrl);
      const modifier = await pagePlatform(page) === 'mac' ? 'Meta' : 'Control';
      const answer = page.getByRole('radio').first();
      await answer.click();
      await checkRequirement('UI-FRAME-08', async () => {
        await expectPassThrough(page, 'Equal', [modifier, 'Shift']);
        for (const code of ['Equal', 'Minus', 'Digit0']) await expectPassThrough(page, code, [modifier]);
        await expect(answer).toBeChecked();
        // Measure actual device pixels. Allow for raster rounding at each edge.
        for (const [control, axis, cssSize] of [
          [page.locator('.ExamFrame__head'), 'height', 84],
          [answer, 'width', 664],
          [page.locator('.ExamFrame__footer'), 'height', 75],
        ] as const) {
          const image = decodePng(await control.screenshot({ scale: 'device' }));
          expect(Math.abs(image[axis] - cssSize * zoom), `${control} ${axis} at ${zoom}×`).toBeLessThanOrEqual(2);
        }
      });
    });
  });
}

for (const section of ['I', 'II'] as const) {
  test(`Section ${section} has only Annotate and More in the tools area and no Reference command`, {
    tag: ['@UI-HEAD-08', '@UI-HEAD-12', '@UI-HEAD-13', '@DEC-09', '@DEC-15'],
  }, async ({ page, appUrl }) => {
    await openExam(page, appUrl, { section });
    const header = page.locator('.ExamFrame__head');
    const annotate = button(header, 'Annotate');
    const more = button(header, 'More');
    await checkRequirement('UI-HEAD-12', async () => {
      await expect(annotate).toBeVisible();
      await expect(annotate.locator('.ToolButton__label')).toHaveText('Annotate');
    });
    await checkRequirement('UI-HEAD-13', async () => {
      await expect(header.getByRole('button')).toHaveText(['Directions', 'Hide', 'Annotate', 'More']);
      for (const [tool, inset] of [[annotate, 112], [more, 56]] as const) {
        const box = await measure(tool);
        expect(SHELL.width - box.x - box.width / 2).toBeCloseTo(inset, 0);
      }
      await button(header, 'Hide').focus();
      for (const tool of [annotate, more]) {
        await page.keyboard.press('Tab');
        await expect(tool).toBeFocused();
      }
      await page.keyboard.press('Tab');
      await expect(page.locator('main :focus, main:focus')).toHaveCount(1);
    });
    // DEC-15 omits the conditional control, its panel and its binding in both sections.
    await checkRequirement('UI-HEAD-08', async () => {
      await expect(page.getByRole('button', { name: /Reference/i })).toHaveCount(0);
      await more.focus();
      await expectPassThrough(page, 'KeyR', await pagePlatform(page) === 'mac' ? ['Meta', 'Alt'] : ['Control', 'Alt']);
      await expect(more).toBeFocused();
      await expect(page.getByRole('dialog')).toHaveCount(0);
      await expect(header.locator('[aria-expanded="true"]')).toHaveCount(0);
      await more.click();
      await page.getByRole('menuitem', { name: 'Shortcuts', exact: true }).click();
      const table = page.getByRole('dialog').getByRole('table');
      await expect(table).toContainText('Annotate');
      await expect(table).not.toContainText(/Reference|Calculator/i);
    });
  });
}

test('the four openers toggle their panels and switching panels closes the previous one', {
  tag: ['@UI-HEAD-11', '@DEC-14', '@DEC-52'],
}, async ({ page, appUrl }) => {
  await openExam(page, appUrl);
  const directions = button(page, 'Directions');
  const annotate = button(page, 'Annotate');
  const more = button(page, 'More');
  const navigator = page.locator('.ExamFrame__foot .Pill--question');
  const panels = page.locator('.DirectionsPanel, .AnnotationSheet, .Navigator, .Menu');
  const onlyOpen = async (opener: Locator, panel: Locator) => {
    await expect(panel).toBeVisible();
    await expect(panels).toHaveCount(1);
    await expect(opener).toHaveAttribute('aria-expanded', 'true');
    await expect(page.locator('.ExamFrame [aria-expanded="true"]')).toHaveCount(1);
  };
  const toggleClosed = async (opener: Locator) => {
    await opener.click();
    await expect(panels).toHaveCount(0);
    await expect(opener).toHaveAttribute('aria-expanded', 'false');
  };
  await checkRequirement('UI-HEAD-11', async () => {
    const select = () => page.locator('.QuestionPane__stem .Blocks__paragraph').selectText();
    await select();
    await annotate.click();
    await onlyOpen(annotate, page.locator('.AnnotationSheet'));
    await toggleClosed(annotate);
    await select();
    await annotate.click();
    await page.locator('.AnnotationSheet__notes').fill('Uncommitted note');
    await more.click();
    await onlyOpen(more, page.getByRole('menu'));
    await expect(annotate).toHaveAttribute('aria-expanded', 'false');
    await toggleClosed(more);
    await navigator.click();
    await onlyOpen(navigator, page.locator('.Navigator'));
    await toggleClosed(navigator);
    await navigator.click();
    await expect(page.locator('.Navigator')).toBeVisible();
    // The navigator consumes an outside press. Use the Directions shortcut to switch directly.
    await pressCode(page, 'Comma', ['Control']);
    await pressCode(page, 'KeyD');
    await onlyOpen(directions, page.locator('.DirectionsPanel'));
    await toggleClosed(directions);
    await directions.click();
    await expect(page.locator('.DirectionsPanel')).toBeVisible();
    await more.click();
    await onlyOpen(more, page.getByRole('menu'));
    await toggleClosed(more);
    await select();
    await annotate.click();
    await expect(page.locator('.AnnotationSheet__notes')).toHaveValue('');
  });
});

test('the question shrinks with its pane and keeps the whole Undo control in the gutter', {
  tag: ['@UI-QCOL-07', '@DEC-32'],
}, async ({ page, appUrl }) => {
  // The frame stops shrinking at 960px. A real split question can cross the 664px threshold.
  await openExam(page, appUrl, { index: 9 });
  const pane = page.locator('.SplitPanes__scroll--right');
  const column = pane.locator('.QuestionColumn');
  const choice = pane.getByRole('radio').first();
  const wide = await measure(choice);
  expect(wide.width).toBe(664);
  await button(pane, 'Option Eliminator').click();
  await button(pane, 'Eliminate choice A').click();
  const undo = button(pane, 'Undo: restore choice A');
  await expect(undo).toBeVisible();
  await checkRequirement('UI-QCOL-07', async () => {
    // DEC-32 reserves room beyond the ordinary 32px gutter for Undo (64px per side, app README).
    for (const size of LAYOUT_VIEWPORTS) {
      await page.setViewportSize(size);
      const { left, width, overflow } = await pane.evaluate(el => ({
        left: el.getBoundingClientRect().left, width: el.clientWidth, overflow: el.scrollWidth - el.clientWidth,
      }));
      expect(width).toBeLessThan(664);
      expect(overflow).toBe(0);
      await expectNoHorizontalOverflow(page);
      for (const item of [column, pane.locator('.QuestionBar'), pane.locator('.QuestionPane > .Separator'), pane.locator('.QuestionPane__stem'), choice]) {
        const box = await measure(item);
        expect(Math.abs(box.x - left - 64), `${item} left gutter`).toBeLessThanOrEqual(1);
        expect(Math.abs(box.width - (width - 128)), `${item} width`).toBeLessThanOrEqual(1);
      }
      const control = await measure(undo);
      const answer = await measure(choice);
      expect(control.x).toBeGreaterThan(answer.x + answer.width);
      expect(control.x + control.width + 3).toBeLessThanOrEqual(left + width);
    }
    // Narrow the pane further using the actual divider. The text wraps and grows vertically.
    await page.getByRole('separator').press('End');
    await expect(page.getByRole('separator')).toHaveAttribute('aria-valuenow', '70');
    expect((await measure(choice)).height).toBeGreaterThan(wide.height);
    await expectInside(choice.locator('.Blocks__paragraph'), choice);
    expect(await choice.evaluate(el => el.scrollHeight <= el.clientHeight && el.scrollWidth <= el.clientWidth)).toBe(true);
    expect(await pane.evaluate(el => el.scrollWidth - el.clientWidth)).toBe(0);
    await undo.click();
    await expect(button(pane, 'Eliminate choice A')).toBeVisible();
  });
});

test('A–D share one answer across click, keyboard and shortcut, including a saved blank', {
  tag: ['@UI-CHOICE-11', '@DEC-33'],
}, async ({ page, appUrl }) => {
  await openExam(page, appUrl);
  const group = page.getByRole('radiogroup', { name: 'Answer choices' });
  const radios = group.getByRole('radio');
  const shortcut: Modifier[] = await pagePlatform(page) === 'mac' ? ['Meta', 'Control'] : ['Control', 'Shift'];
  const selected = async (letter: string | null) => {
    await expect(group.getByRole('radio', { checked: true }).locator('.Choice__badge')).toHaveText(letter ? [letter] : []);
    await expect.poll(async () => (await storedRecord(page))?.attempt?.questions[1]?.selected).toBe(letter);
  };
  await checkRequirement('UI-CHOICE-11', async () => {
    await expect(page.getByRole('radiogroup')).toHaveCount(1);
    await expect(radios.locator('.Choice__badge')).toHaveText(['A', 'B', 'C', 'D']);
    await expect(group.getByRole('radio', { checked: false })).toHaveCount(4);
    await expect(group.getByRole('checkbox')).toHaveCount(0);
    await radios.nth(0).click();
    await selected('A');
    await radios.nth(1).press('Enter');
    await selected('B');
    await radios.nth(2).press('Space');
    await selected('C');
    await pressCode(page, 'Digit4', shortcut);
    await selected('D');
    await pressCode(page, 'Digit5', shortcut);
    await selected('D');
    await pressCode(page, 'Digit4', shortcut);
    await selected(null);
    await page.reload();
    await resumeFromHome(page);
    await expect(group.getByRole('radio', { checked: false })).toHaveCount(4);
  });
});

test('prose and inline code in the same answer use distinct reading and code faces', {
  tag: ['@UI-CHOICE-12', '@DEC-05', '@DEC-06'],
}, async ({ page, appUrl }) => {
  // Both fixture forms have prose-only options. Supply a mixed run in this one response,
  // as in eliminator.spec.ts, so it passes through the normal question and choice renderer.
  await page.route(new URL('exams/fx-full.questions.js', appUrl).href, async route => {
    const response = await route.fetch();
    await route.fulfill({ response, body: `${await response.text()}
      self.APCY_DATA['fx-full/questions'].payload.section1.questions[0].options.A =
        [{type: 'paragraph', text: ['Read the value ', {code: '01010101'}, ' in the log.']}];` });
  });
  await openExam(page, appUrl);
  const answer = page.getByRole('radio').first();
  const code = answer.locator('code');
  const prose = answer.locator('.Blocks__text');
  await checkRequirement('UI-CHOICE-12', async () => {
    await expect(answer).toContainText('Read the value 01010101 in the log.');
    await expect(prose).toHaveText(['Read the value', 'in the log.']);
    for (const run of [prose.first(), prose.last()]) await expect(run).toHaveCSS('font-family', /^"?Noto Serif"?,/);
    await expect(code).toHaveText('01010101');
    await expect(code).toHaveCSS('font-family', /^"?Roboto Mono"?,/);
    for (const edge of ['top', 'right', 'bottom', 'left']) await expect(code).toHaveCSS(`border-${edge}-width`, '0px');
    await expectInside(code, answer);
  });
  await expectStyle(code, 'background-color', 'UI-CHOICE-12');
});

async function expectRing(target: Locator) {
  await expect(target).toBeFocused();
  await expect(target).toHaveCSS('outline-style', 'solid');
  await expect(target).toHaveCSS('outline-width', '3px');
  await expectStyle(target, 'outline-color', 'UI-FOCUS-01');
}

test('pointer activation leaves a button unringed, but typing fields and Directions retain the ring', {
  tag: ['@UI-FOCUS-04', '@DEC-10', '@DEC-21'],
}, async ({ page, appUrl }) => {
  await openExam(page, appUrl);
  const mark = button(page, 'Mark for Review');
  const content = page.locator('main');
  await checkRequirement('UI-FOCUS-04', async () => {
    await mark.click();
    await expect(mark).toHaveAttribute('aria-pressed', 'true');
    await expect(mark).toHaveCSS('outline-style', 'none');
    await button(page, 'More').focus();
    await page.keyboard.press('Tab');
    await expectRing(content);
    await page.keyboard.press('Tab');
    await expectRing(mark);
    await page.keyboard.press('Shift+Tab');
    await expectRing(content);

    // DEC-21 moves focus above the scrim. At the old ring's position we should now see
    // dimmed white. There is no focused control under Directions to sample for UI-FOCUS-02.
    const edge = { x: Math.floor(SHELL.width * 0.75), y: (await measure(content)).y + 1 };
    await expectPixel(page, edge, 'UI-FOCUS-01');
    await button(page, 'Directions').click();
    const area = page.locator('.DirectionsPanel__text');
    await expectRing(area);
    await expect(content).toHaveAttribute('inert', '');
    await expectPixel(page, edge, 'UI-DIR-02');
    const box = await measure(area);
    await expectPixel(page, { x: box.x + 1, y: box.y + 40 }, 'UI-FOCUS-01');
    await page.keyboard.press('Escape');

    await page.locator('.QuestionPane__stem .Blocks__paragraph').selectText();
    await button(page, 'Annotate').click();
    const notes = page.locator('.AnnotationSheet__notes');
    await expect(notes).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(notes).not.toBeFocused();
    await notes.click();
    await expectRing(notes);
  });
});

// DEC-11 pointer states, shared by the shell and confirmation dialogs (DEC-13).
const fills = {
  plain: ['#eeeeee', '#e0e0e0'],
  outlined: ['#f5f5f5', '#eeeeee'],
  primary: ['#005da6', '#005190'],
  dark: ['#333333', '#464646'],
  yellow: ['#e0be2c', '#c2a426'],
} as const;
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(i => Number.parseInt(hex.slice(i, i + 2), 16)).join(', ')})`;

async function pointerStates(target: Locator, kind: keyof typeof fills, underline?: Locator) {
  const page = target.page();
  const [hover, pressed] = fills[kind];
  await page.mouse.move(2, 2);
  const idle = await target.evaluate(el => getComputedStyle(el).backgroundColor);
  expect(idle).not.toBe(rgb(hover));
  await target.hover();
  await expect(target).toHaveCSS('background-color', rgb(hover));
  if (underline) await expect(underline).toHaveCSS('text-decoration-line', 'underline');
  await page.mouse.down();
  try {
    await expect(target).toHaveCSS('background-color', rgb(pressed));
    if (underline) await expect(underline).toHaveCSS('text-decoration-line', 'underline');
  } finally {
    // Release away from the target to avoid navigating or confirming.
    await page.mouse.move(2, 2);
    await page.mouse.up();
  }
  await expect(target).toHaveCSS('background-color', idle);
}

// The active toggle uses a translucent layer. Its computed background colour alone cannot prove the tint.
async function activeToggleStates(toggle: Locator) {
  const page = toggle.page();
  const expectTint = async (black: number) => {
    // Inside the border and left of the icon, allowing one level of rounding per channel.
    const pixel = decodePng(await toggle.screenshot()).pixel(3, 13);
    for (const [index, base] of [0x43, 0x56, 0xa6].entries()) {
      expect(Math.abs(pixel[index] - Math.round(base * (1 - black)))).toBeLessThanOrEqual(1);
    }
  };
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-pressed', 'true');
  await page.mouse.move(2, 2);
  await expectTint(0);
  await toggle.hover();
  await expectTint(0.08);
  await page.mouse.down();
  try { await expectTint(0.16); }
  finally { await page.mouse.up(); }
  await expect(toggle).toHaveAttribute('aria-pressed', 'false');
}

test('hover and press distinguish the header, bar, footer, cells and panel actions', {
  tag: ['@UI-FOCUS-05', '@DEC-11'],
}, async ({ page, appUrl }) => {
  await openExam(page, appUrl);
  const directions = button(page, 'Directions');
  const mark = button(page, 'Mark for Review');
  const more = button(page, 'More');
  const navigator = page.locator('.ExamFrame__foot .Pill--question');
  await checkRequirement('UI-FOCUS-05', async () => {
    await pointerStates(directions, 'plain', directions);
    await pointerStates(button(page, 'Hide'), 'outlined');
    await pointerStates(button(page, 'Annotate'), 'plain');
    await pointerStates(more, 'plain');
    await pointerStates(mark, 'plain', mark);
    await pointerStates(button(page, 'Option Eliminator'), 'outlined');
    await activeToggleStates(button(page, 'Option Eliminator'));
    await pointerStates(navigator, 'dark');
    await pointerStates(button(page, 'Next'), 'primary');
    await directions.click();
    await pointerStates(button(page.getByRole('dialog'), 'Close'), 'yellow');
    await page.keyboard.press('Escape');
    await more.click();
    const row = page.getByRole('menuitem', { name: 'Help', exact: true });
    await pointerStates(row, 'plain', row.locator('.Menu__label'));
    await page.keyboard.press('Escape');
    await page.getByRole('radio').first().click();
    await navigator.click();
    const cells = page.getByRole('gridcell').getByRole('button');
    await pointerStates(cells.nth(0), 'primary');
    await pointerStates(cells.nth(1), 'outlined');
    await pointerStates(page.locator('.Navigator__foot .Pill'), 'outlined');
  });
});

for (const variant of [
  { opener: 'Unscheduled Break', secondary: 'Cancel', primary: 'Take Unscheduled Break' },
  { opener: 'Exit the Exam', secondary: 'Cancel', primary: 'Exit the Exam' },
  // R10 and DEC-25 use UI-DLG-14 instead of the extended-time move-on dialog's Next (UI-DLG-13).
  { opener: 'Next', secondary: 'Return to section', primary: 'End Section' },
]) {
  test(`${variant.primary} confirmation places its acknowledgment and buttons and responds to focus and press`, {
    tag: ['@UI-DLG-01', '@UI-DLG-10', '@DEC-13'],
  }, async ({ page, appUrl }) => {
    await page.setViewportSize(FLOW);
    const earlyEnd = variant.opener === 'Next';
    const breakDialog = variant.opener === 'Unscheduled Break';
    await openExam(page, appUrl, { review: earlyEnd });
    if (earlyEnd) await button(page, 'Next').click();
    else {
      await button(page, 'More').click();
      await page.getByRole('menuitem', { name: variant.opener, exact: true }).click();
    }
    const panel = page.getByRole('dialog');
    const close = button(panel, 'Close');
    const check = panel.getByRole('checkbox');
    const secondary = button(panel, variant.secondary);
    const primary = button(panel, variant.primary);
    await expect(panel).toBeVisible();
    if (earlyEnd) await checkRequirement('DEC-25', async () => {
      await expect(primary).toBeVisible();
      await expect(button(panel, 'Next')).toHaveCount(0);
    });
    await checkRequirement('UI-DLG-01', async () => {
      await expect(panel).toHaveCSS('background-color', rgb('#ffffff'));
      await expectPixel(page, { x: 10, y: FLOW.height / 2 }, 'UI-DLG-05');
      const frame = await measure(panel);
      await expectBox(panel, 'UI-DLG-04', { property: 'y', box: box => ({ ...box, y: box.y / FLOW.height * 100 }) });
      expect(Math.abs(2 * frame.x + frame.width - FLOW.width)).toBeLessThanOrEqual(10);
      const title = panel.getByRole('heading');
      const paragraphs = panel.locator('.Dialog__body > p');
      const label = panel.locator('label').filter({ has: page.getByRole('checkbox') });
      await expect(paragraphs).toHaveCount(breakDialog ? 1 : 2);
      const body = breakDialog ? [label, paragraphs.first()] : [paragraphs.first(), paragraphs.last(), label];
      const [heading, closeBox, left, right] = await Promise.all([title, close, secondary, primary].map(measure));
      expect(closeBox.x).toBeGreaterThanOrEqual(heading.x + heading.width);
      expect(Math.abs(closeBox.y + closeBox.height / 2 - heading.y - heading.height / 2)).toBeLessThanOrEqual(1);
      let bottom = Math.max(heading.y + heading.height, closeBox.y + closeBox.height);
      for (const item of body) {
        await expect(item).toBeVisible();
        const box = await measure(item);
        expect(box.y).toBeGreaterThanOrEqual(bottom);
        bottom = box.y + box.height;
      }
      expect(Math.min(left.y, right.y)).toBeGreaterThanOrEqual(bottom);
      expect(Math.abs(left.y + left.height / 2 - right.y - right.height / 2)).toBeLessThanOrEqual(1);
      expect(left.x + left.width).toBeLessThan(right.x);
      // Both rows end at the same right inset. The controls occupy the right half of the panel.
      expect(left.x).toBeGreaterThan(frame.x + frame.width / 2);
      expect(right.x + right.width).toBeCloseTo(closeBox.x + closeBox.width, 0);
      for (const item of [title, close, ...body, secondary, primary]) await expectInside(item, panel);
    });

    await checkRequirement('UI-DLG-10', async () => {
      const disabled = async () => {
        await expect(primary).toBeDisabled();
        await expect(primary).toHaveCSS('background-color', rgb('#e6e6e6'));
        await expect(primary).toHaveCSS('color', rgb('#767676'));
      };
      await expect(check).not.toBeChecked();
      await disabled();
      await primary.hover();
      await disabled();
      await page.mouse.down();
      await disabled();
      await page.mouse.up();
      await expect(panel).toBeVisible();
      await primary.press('Enter');
      await disabled();

      await check.press('Space');
      await expect(check).toBeChecked();
      await expect(primary).toBeEnabled();
      await page.mouse.move(2, 2);
      await expect(primary).toHaveCSS('background-color', rgb('#006abd'));
      for (const item of [secondary, primary, close]) {
        await page.keyboard.press('Tab');
        await expectRing(item);
      }
      await pointerStates(close, 'plain');
      if (earlyEnd) await pointerStates(secondary, 'plain', secondary);
      else await pointerStates(secondary, 'outlined');
      await pointerStates(primary, 'primary');
      await secondary.click();
      await expect(panel).toHaveCount(0);
      await expect(button(page, earlyEnd ? 'Next' : 'More')).toBeFocused();
    });
  });
}
