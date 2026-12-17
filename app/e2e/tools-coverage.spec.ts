import type { Page } from '@playwright/test';
import { text } from '../src/text/catalogue.ts';
import { expect, test } from './fixtures.ts';
import { checkRequirement, measure, pressCode } from './harness.ts';
import {
  PARTS, boxText, dragAcross, endEarly, openHome, plain, reviewByMenu, setUp, startSectionI, ui, useStandardKeys,
} from './support/flow.ts';
import { decodePng } from './support/png.ts';
import { EPOCH, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { REQUIRED_VIEWPORTS, VIEWPORTS } from './viewports.ts';

test.use({ viewport: REQUIRED_VIEWPORTS[0], deviceScaleFactor: 1 });

async function open(page: Page, appUrl: string, options: SittingOptions = {}) {
  await seedSitting(page, sittingRecord(options));
  const u = await openHome(page, appUrl);
  await resumeFromHome(page, options.id);
  await expect(options.section === 'II' ? u.workspace : u.pane).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  return u;
}

test('the three highlight colours and the single reversible underline survive Save', {
  tag: '@UI-ANN-15',
}, async ({ page, appUrl }) => {
  const u = await open(page, appUrl);
  const stem = page.locator('[data-apcy-scope="q1-stem"]');
  const words = await dragAcross(page, stem, 0, 11);
  await u.annotate.click();
  const swatch = u.sheet.locator('.AnnotationSheet__swatch');
  const palette = u.sheet.getByRole('menu', { name: text.highlightColours });
  const underline = u.sheet.getByRole('button', { name: text.underline });
  const mark = stem.locator('mark');
  // DEC-48 and DEC-49 specify the resting fills and the edge that the underline replaces.
  await checkRequirement('UI-ANN-15', async () => {
    await expect(swatch).toHaveAccessibleName('Highlight colour: Yellow');
    await expect(underline).toHaveAttribute('aria-pressed', 'false');
    for (const [colour, fill, underlined, previous] of [
      ['Yellow', 'rgb(250, 230, 152)', false, 'Yellow'],
      ['Blue', 'rgb(194, 226, 249)', true, 'Yellow'],
      ['Pink', 'rgb(248, 201, 220)', false, 'Blue'],
    ] as const) {
      if (colour !== 'Yellow') {
        await mark.click();
        await expect(underline).toHaveAttribute('aria-pressed', String(!underlined));
        await underline.click();
      }
      await swatch.click();
      await expect(palette.getByRole('menuitemradio')).toHaveCount(3);
      await expect(palette.getByRole('menuitemradio', { checked: true })).toHaveAccessibleName(previous);
      await palette.getByRole('menuitemradio', { name: colour, exact: true }).click();
      await expect(palette).toHaveCount(0);
      await expect(swatch).toHaveCSS('background-color', fill);
      await expect(underline).toHaveAttribute('aria-pressed', String(underlined));
      await u.saveNote.click();
      await expect(u.sheet).toHaveCount(0);
      await expect(mark).toHaveText(words);
      await expect(mark).toHaveCSS('background-color', fill);
      await expect(mark).toHaveCSS('box-shadow', underlined ? /-2px/ : /-1px/);
      if (underlined) await expect(mark).toHaveCSS('box-shadow', /rgb\(28, 28, 28\)/);
    }
  });
});

async function exitToHome(page: Page) {
  const u = ui(page);
  await u.more.click();
  await expect(u.menu.getByRole('menuitem')).toHaveText([
    'Help', 'Shortcuts', 'Assistive Technology', 'Unscheduled Break', 'Exit the Exam',
  ]);
  await u.row('Exit the Exam').click();
  await expect(u.dialog).toHaveAccessibleName('Leave this attempt?');
  await u.dialog.getByRole('checkbox').check();
  await u.dialog.getByRole('button', { name: 'Exit the Exam' }).click();
  await expect(u.home).toBeVisible();
  await expect(page.getByRole('button', { name: /^Resume, / })).toBeVisible();
}

test('elimination mode and individual marks survive exit and resume within Section I', {
  tag: ['@UI-ELM-06', '@UI-MRK-05'],
}, async ({ page, appUrl }) => {
  const u = await open(page, appUrl);
  await u.mark.click();
  await expect(u.mark).toHaveAttribute('aria-pressed', 'true');
  await checkRequirement('UI-ELM-06', async () => {
    await expect(u.eliminator).toHaveAttribute('aria-pressed', 'false');
    await u.eliminator.click();
    await u.next.click();
    await expect(u.pane).toHaveAttribute('data-question', '2');
    await expect(u.eliminator).toHaveAttribute('aria-pressed', 'true');
    await u.strike('B').click();
    await expect(u.choice('B')).toHaveClass(/Choice--eliminated/);
  });
  await checkRequirement('UI-MRK-05', async () => {
    await expect(u.mark).toHaveAttribute('aria-pressed', 'false');
    await u.pill.click();
    await expect(u.cell(0).locator('.QuestionCell__mark')).toBeVisible();
    await expect(u.cell(1)).toHaveAccessibleName(/Question 2/);
    await expect(u.cell(1).locator('.QuestionCell__mark')).toHaveCount(0);
    await u.goToReview.click();
    await expect(u.reviewCells.first()).toHaveAccessibleName(/Question 1, .*marked for review/);
    await exitToHome(page);
    await resumeFromHome(page);
    // DEC-29 resumes the last question after an explicit exit from review.
    await expect(u.pane).toHaveAttribute('data-question', '2');
    await reviewByMenu(page);
    await expect(u.reviewCells.first().locator('.QuestionCell__mark')).toBeVisible();
    await u.reviewCells.first().click();
    await expect(u.pane).toHaveAttribute('data-question', '1');
    await expect(u.mark).toHaveAttribute('aria-pressed', 'true');
  });
  await checkRequirement('UI-ELM-06', async () => {
    await expect(u.eliminator).toHaveAttribute('aria-pressed', 'true');
    await expect(u.strike('B')).toBeVisible();
    await reviewByMenu(page);
    await endEarly(page, 'I');
    await u.skip.click();
    await expect(u.workspace).toBeVisible();
    await expect.poll(async () => (await storedRecord(page))?.attempt?.prefs.eliminatorMode).toBe(false);
  });
  // DEC-37 retains the historical Section I flag for Results. No part inherits it.
  await checkRequirement('UI-MRK-05', async () => {
    await u.pill.click();
    await expect(u.navigator.locator('.QuestionCell')).toHaveText([...PARTS]);
    await expect(u.navigator.locator('.QuestionCell__mark')).toHaveCount(0);
    await u.goToReview.click();
    await expect(u.reviewCells).toHaveText([...PARTS]);
    await expect(u.review.locator('.QuestionCell__mark')).toHaveCount(0);
    expect((await storedRecord(page))?.attempt?.questions[1].marked).toBe(true);
  });
});

// DEC-15 disables the conditional reference panel (UI-MORE-10). Its measured opening
// geometry has no applicable state here. Check the exposed controls and key list instead.
for (const section of ['I', 'II'] as const) {
  const toolsId = section === 'I' ? 'UI-MORE-09' : 'UI-FRQ-18';
  test(`Section ${section} keeps its title and omits reference and calculator tools through review`, {
    tag: ['@UI-UNK-01', `@${toolsId}`],
  }, async ({ page, appUrl }) => {
    const u = await open(page, appUrl, { section });
    for (const review of [false, true]) {
      if (review) await reviewByMenu(page);
      await checkRequirement('UI-UNK-01', async () => {
        await expect(u.title).toBeVisible();
        await expect(u.title).toHaveText(`Section ${section}`);
      });
      await checkRequirement(toolsId, async () => {
        const tools = page.locator('.ExamFrame__header .ExamFrame__zone--right');
        await expect(tools.getByRole('button')).toHaveText(['Annotate', 'More']);
        await expect(page.getByRole('button', { name: /reference|calculator/i })).toHaveCount(0);
        await u.annotate.focus();
        await page.keyboard.press('Tab');
        await expect(u.more).toBeFocused();
        await page.keyboard.press('Enter');
        await expect(u.menu).toBeVisible();
        await expect(u.menu).not.toContainText(/reference|calculator/i);
        await u.row('Shortcuts').click();
        const shortcuts = u.dialog.getByRole('table');
        await expect(shortcuts).toContainText(text.shortcutAnnotate);
        await expect(shortcuts).not.toContainText(/reference|calculator/i);
        await page.keyboard.press('Escape');
        await expect(u.more).toBeFocused();
      });
    }
  });
}

for (const practice of [true, false]) {
  test(`Practice mode ${practice ? 'on' : 'off'} keeps the operating labels and Exit the Exam returns home`, {
    tag: '@UI-UNK-02',
  }, async ({ page, appUrl }) => {
    await page.clock.setFixedTime(EPOCH);
    const u = await openHome(page, appUrl);
    await checkRequirement('UI-UNK-02', async () => {
      await setUp(page, { name: 'Robin', practice });
      await startSectionI(page);
      await expect(u.frame).not.toContainText(/practice mode/i);
      await exitToHome(page);
    });
  });
}

test('the Section I mark shortcut is inactive on the Section II question and review', {
  tag: '@UI-MRK-04',
}, async ({ page, appUrl }) => {
  await useStandardKeys(page);
  const u = await open(page, appUrl);
  // Observe actual delivery after the shell's capture listener, including the positive control in Section I.
  const handled = await page.evaluateHandle(() => {
    const keys: boolean[] = [];
    window.addEventListener('keydown', event => {
      if (event.code === 'KeyV') keys.push(event.defaultPrevented);
    }, true);
    return keys;
  });
  const markKey = async () => {
    await u.directionsButton.focus();
    await pressCode(page, 'KeyV', ['Control', 'Alt']);
  };
  await markKey();
  await expect(u.mark).toHaveAttribute('aria-pressed', 'true');
  await reviewByMenu(page);
  await endEarly(page, 'I');
  await u.skip.click();
  await expect(u.workspace).toBeVisible();
  await checkRequirement('UI-MRK-04', async () => {
    const mark = page.getByRole('button', { name: /Mark for Review/i });
    await expect(mark).toHaveCount(0);
    await markKey();
    await u.pill.click();
    await expect(u.navigator.locator('.Legend__caption')).toHaveText(['Open now', 'No answer']);
    await expect(u.navigator.locator('[aria-current="location"]')).toHaveText('A');
    await u.goToReview.click();
    await expect(u.review.locator('.Legend__caption')).toHaveText(['No answer']);
    await expect(mark).toHaveCount(0);
    await markKey();
    expect(await handled.jsonValue()).toEqual([true, false, false]);
    await expect(u.review.locator('.QuestionCell__mark')).toHaveCount(0);
  });
});

test('Assistive Technology turns on a clear reading band that follows the chosen log row', {
  tag: ['@UI-MORE-08', '@UI-LNR-02'],
}, async ({ page, appUrl }) => {
  const u = await open(page, appUrl, { index: 4 });
  const rows = u.pane.locator('.Log__text');
  await expect(rows).toHaveCount(5);
  const band = page.locator('.LineReader__band');
  await checkRequirement('UI-MORE-08', async () => {
    await u.more.click();
    const entries = u.menu.getByRole('menuitem');
    await expect(entries).toHaveCount(5);
    await expect(entries.nth(2)).toHaveText('Assistive Technology');
    await entries.nth(2).click();
    await expect(u.dialog).toHaveAccessibleName('Assistive Technology');
    await expect(u.dialog.getByText(text.assistiveUnavailable)).toBeVisible();
    await expect(u.dialog.getByText(text.assistiveZoom)).toBeVisible();
    const reader = u.dialog.getByRole('checkbox', { name: 'Line Reader' });
    await expect(reader).not.toBeChecked();
    await reader.check();
    await page.keyboard.press('Escape');
    await expect(u.more).toBeFocused();
    await expect(band).toBeVisible();
  });
  // DEC-53. Sample the text padding on the same two lines as each moves into and out of the clear band.
  await checkRequirement('UI-LNR-02', async () => {
    for (const viewport of VIEWPORTS) {
      await page.setViewportSize(viewport);
      const lines = await Promise.all([rows.first(), rows.last()].map(measure));
      for (const active of [0, 1]) {
        const line = lines[active];
        await page.mouse.move(line.x + 50, line.y + line.height / 2);
        await expect.poll(async () => {
          const slot = await measure(band);
          return slot.y <= line.y && slot.y + slot.height >= line.y + line.height;
        }).toBe(true);
        expect((await measure(band)).height).toBe(66);
        const image = decodePng(await page.screenshot());
        for (const [i, row] of lines.entries()) {
          const rgb = image.pixel(Math.round(row.x + 2), Math.round(row.y + row.height / 2)).slice(0, 3);
          const expected = i === active ? 255 : 255 * 0.7;
          for (const channel of rgb) expect(Math.abs(channel - expected), `row ${i} at ${viewport.width}×${viewport.height}`).toBeLessThanOrEqual(2);
        }
      }
    }
  });
});

test('one synthetic device question exposes all four kinds of evidence together and separately', {
  tag: '@UI-FRQ-02',
}, async ({ page, appUrl, shot }) => {
  // The stock fixtures have placeholders. Supply a coherent question in this page's local
  // script response only. This exercises the loader and workspace, not released form content.
  const prompt = 'Use the firewall rules, log, file permissions and policy to identify which lab-7 event followed policy.';
  const sources = [
    { id: 'S1', title: 'Firewall rules', kind: 'table', blocks: [
      { type: 'table', columns: ['Device', 'Service', 'Action'], rows: [['lab-7', 'Printing', 'Deny']] },
    ] },
    { id: 'S2', title: 'Event log', kind: 'log', blocks: [
      { type: 'log', rows: [{ n: 1, text: '09:00 lab-7 printing denied' }, { n: 2, text: '09:02 lab-7 guest read notes.txt' }] },
    ] },
    { id: 'S3', title: 'File permissions', kind: 'table', blocks: [
      { type: 'table', columns: ['Device', 'File', 'Guest access'], rows: [['lab-7', 'notes.txt', 'Read only'], ['lab-7', 'plan.txt', 'None']] },
    ] },
    { id: 'S4', title: 'Device policy', kind: 'excerpt', blocks: [
      { type: 'excerpt', title: 'Lab use', body: [{ type: 'paragraph', text: 'On lab-7, block printing and keep all files private.' }] },
    ] },
  ];
  await page.route(new URL('exams/fx-full.questions.js', appUrl).href, async route => {
    const response = await route.fetch();
    await route.fulfill({ response, body: `${await response.text()}
      {
        const section = self.APCY_DATA['fx-full/questions'].payload.section2;
        section.sources = ${JSON.stringify(sources)};
        section.parts[0].prompt = ${JSON.stringify([{ type: 'paragraph', text: prompt }])};
      }` });
  });
  const u = await open(page, appUrl, { section: 'II' });
  const evidence = [
    ['td', ['lab-7', 'Printing', 'Deny']],
    ['.Log__text', ['09:00 lab-7 printing denied', '09:02 lab-7 guest read notes.txt']],
    ['td', ['lab-7', 'notes.txt', 'Read only', 'lab-7', 'plan.txt', 'None']],
    ['.Excerpt__body', ['On lab-7, block printing and keep all files private.']],
  ] as const;
  await checkRequirement('UI-FRQ-02', async () => {
    await expect(u.tab('All Sources')).toHaveAttribute('aria-selected', 'true');
    const blocks = u.workspace.locator('.SourceBlock');
    await expect(blocks).toHaveCount(4);
    await expect(blocks.nth(0).getByRole('columnheader')).toHaveText(['Device', 'Service', 'Action']);
    await expect(blocks.nth(2).getByRole('columnheader')).toHaveText(['Device', 'File', 'Guest access']);
    for (const [i, [selector, values]] of evidence.entries()) {
      await expect(blocks.nth(i).locator(selector)).toHaveText([...values]);
    }
    await shot('synthetic-device-sources', 'viewport');
    for (const [i, [selector, values]] of evidence.entries()) {
      await u.tab(`Source ${i + 1}: ${sources[i].title}`).click();
      await expect(blocks).toHaveCount(1);
      await expect(blocks.locator(selector)).toHaveText([...values]);
      await expect(blocks.locator(selector).last()).toBeInViewport();
      await expect(u.workspace.locator('[data-part-section="A"] .PartSection__blocks')).toHaveText(prompt);
      await expect(u.box('A')).toBeEditable();
    }
  });
});

test('inline commands retain punctuation and spacing in the reading face without a code toggle', {
  tag: '@UI-FRQ-20',
}, async ({ page, appUrl }) => {
  const u = await open(page, appUrl, { section: 'II' });
  const command = 'printf  "%s"   "Wi  Wi"';
  await checkRequirement('UI-FRQ-20', async () => {
    const toolbars = u.workspace.getByRole('toolbar');
    await expect(toolbars).toHaveCount(PARTS.length);
    for (const toolbar of await toolbars.all()) {
      const labels = await toolbar.getByRole('button').evaluateAll(buttons => buttons.map(b => b.getAttribute('aria-label')));
      expect(labels).toEqual(['Bold', 'Italic', 'Underline', 'Special characters', 'Cut', 'Copy', 'Paste',
        'Undo', 'Redo', 'Superscript', 'Subscript', 'Indent']);
    }
    await u.box('A').click();
    await page.keyboard.type(command);
    // Playwright text matchers collapse repeated spaces. Compare the actual text and saved runs.
    expect(await boxText(page, 'A')).toBe(command);
    const paragraph = u.box('A').locator('p');
    await expect(paragraph).toHaveCSS('white-space', /^(pre-wrap|break-spaces)$/);
    await expect(paragraph).toHaveCSS('font-family', /^["']?Noto Serif["']?,/);
    await u.next.click();
    await expect(u.box('B')).toBeFocused();
    await expect.poll(async () => plain((await storedRecord(page))?.attempt?.responses.A)).toBe(command);
    await u.back.click();
    await expect(u.box('A')).toBeFocused();
    expect(await boxText(page, 'A')).toBe(command);
  });
});

test('the Section II footer navigates by editor and letter and reaches review before early end', {
  tag: '@UI-FRQ-21',
}, async ({ page, appUrl }) => {
  const u = await open(page, appUrl, { section: 'II', name: 'Mina' });
  const footer = page.getByRole('contentinfo');
  const end = page.getByRole('button', { name: 'End Section', exact: true });
  await checkRequirement('UI-FRQ-21', async () => {
    await expect(footer.getByText('Mina', { exact: true })).toBeVisible();
    await expect(footer.getByRole('button')).toHaveText(['Part A of E', 'Next']);
    await expect(end).toHaveCount(0);
    const reading = page.getByRole('region', { name: text.partsArea });
    await reading.press('End');
    await expect(u.pill).toHaveText('Part E of E');
    await reading.press('Home');
    await expect(u.pill).toHaveText('Part A of E');
    await u.next.click();
    await expect(u.box('B')).toBeFocused();
    await expect(footer.getByRole('button')).toHaveText(['Part B of E', 'Back', 'Next']);
    await u.back.click();
    await expect(u.box('A')).toBeFocused();
    await u.box('C').click();
    await expect(u.pill).toHaveText('Part C of E');
    await u.pill.click();
    await expect(u.navigator.locator('.QuestionCell')).toHaveText([...PARTS]);
    await u.navigator.locator('[data-part="D"]').click();
    await expect(u.box('D')).toBeFocused();
    await expect(u.pill).toHaveText('Part D of E');
    await u.next.click();
    await expect(u.box('E')).toBeFocused();
    await expect(footer.getByRole('button')).toHaveText(['Part E of E', 'Back', 'Next']);
    await expect(end).toHaveCount(0);
    await u.next.click();
    await expect(u.reviewCells).toHaveText([...PARTS]);
    await expect(u.dialog).toHaveCount(0);
    await u.reviewCells.first().click();
    await expect(u.box('A')).toBeFocused();
    await reviewByMenu(page);
    await u.next.click();
    await expect(u.earlyEnd('Section II')).toBeVisible();
    await expect(end).toBeDisabled();
  });
});
