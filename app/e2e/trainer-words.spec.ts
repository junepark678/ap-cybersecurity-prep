import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { button, go, heading, openHarness } from './support/trainer-skills-page.ts';
import { fill, trainerText } from '../src/text/trainer.ts';
import { numbersText } from '../src/text/trainer-progress.ts';
import { setText } from '../src/text/trainer-set.ts';

/** How little the Trainer's pages say, how big their buttons are, and that none of them stays while the page scrolls (#712). */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });
const YEAR = 'answers=5000&days=365&home';
const SIZES = [[1440, 900], [960, 540]] as const;
const open = async (page: Page, place: 'start' | 'skills' | 'sheets' | 'progress' | 'settings') => {
  await go(page, place);
  await expect(heading(page, place === 'start' ? trainerText.area : trainerText[place])).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
};

/** What there is to see of the page's own words: not what its lists and tables hold, and not the names of programs and units. */
const said = (page: Page) => page.evaluate(() => {
  const found: string[] = [], walker = document.createTreeWalker(document.querySelector('.TrainerPage')!, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const element = walker.currentNode.parentElement!, text = walker.currentNode.nodeValue!.trim();
    if (!text || !element.checkVisibility() || element.getBoundingClientRect().width < 2) continue;
    if (element.closest('li:not(.BandCounts li), table, .Level__words:not(.Quiet), .ProgramFilter__option, .SkillGroup, .SheetsPage__program')) continue;
    found.push(text);
  }
  return found;
});
/** Words, and not numbers with their units, signs, days and months. */
const counted = (texts: string[]) => texts.join(' ').split(/\s+/).filter(word => /[a-z]/i.test(word) && !/^\d/.test(word) && !/^(?:min|s|Mon|Tue|Wed|Thu|Fri|Sat|Sun|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)$/.test(word));

for (const place of ['start', 'skills', 'sheets', 'progress'] as const) test(`${trainerText[place]} says at most 25 words besides names, and no sentence`, async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await openHarness(page, appUrl, YEAR);
  await open(page, place);
  // The mistakes are looked up in the packs.
  await expect(page.getByText(numbersText.mistakesLooking)).toHaveCount(0);
  const texts = await said(page), words = counted(texts);
  expect(words.length, 'something was read').toBeGreaterThan(3);
  expect(words.length, words.join(' ')).toBeLessThanOrEqual(25);
  expect(texts.filter(text => /[.!?…]$/.test(text))).toEqual([]);
});

/** Whatever keeps its place as the page scrolls, or lies over it. */
const stuck = (page: Page) => page.evaluate(() => [...document.querySelectorAll('.Trainer *')].filter(element => ['sticky', 'fixed'].includes(getComputedStyle(element).position)
  && element.checkVisibility()).map(element => element.getAttribute('class') ?? element.tagName));
/** The buttons with words of their own that are not one size, or as wide as the page. */
const odd = (page: Page) => page.evaluate(() => [...document.querySelectorAll('.TrainerPage .TrainerButton')].filter(element => element.checkVisibility()).map(element => {
  const { width, height } = element.getBoundingClientRect();
  return { words: element.textContent, width, height };
}).filter(({ width, height }) => height !== 40 || width > 260));

for (const [width, height] of SIZES) test(`buttons are of one size, and nothing stays while the page scrolls but a passage: ${width}x${height}`, async ({ page, appUrl }) => {
  await page.setViewportSize({ width, height });
  await openHarness(page, appUrl, YEAR);
  for (const place of ['start', 'skills', 'sheets', 'progress', 'settings'] as const) {
    await open(page, place);
    expect(await stuck(page), place).toEqual([]);
    expect(await odd(page), place).toEqual([]);
  }
  await open(page, 'start');
  await page.getByRole('button', { name: /^Start \d+ minutes/ }).click();
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();
  await expect(page.locator('.TrainerChoiceRow, .TrainerEntry').first()).toBeVisible();
  // A passage stays beside its question.
  expect((await stuck(page)).filter(name => name !== 'TrainerPassage')).toEqual([]);
  expect(await odd(page)).toEqual([]);
  await page.waitForTimeout(400);
  await button(page, setText.dontKnow).click();
  await expect(button(page, setText.next)).toBeVisible();
  expect((await stuck(page)).filter(name => name !== 'TrainerPassage')).toEqual([]);
  expect(await odd(page)).toEqual([]);
});
