import type { Page } from '@playwright/test';
import { test, expect } from './fixtures.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord } from './support/sitting.ts';
import { inspect, scopes } from './sweep/layout.ts';
import { targets } from './sweep/plan.ts';

// Negative controls in the ordinary fixture suite only. Corrupt just this page after a good reading.
async function open(page: Page, url: string, number: number) {
  const pack = questionPackage();
  await seedSitting(page, sittingRecord({ pack, index: number - 1 }));
  await page.goto(url);
  await resumeFromHome(page);
  await expect(page.locator('.QuestionPane')).toHaveAttribute('data-question', String(number));
  const expected = scopes(pack, targets(pack)[number - 1]);
  const read = () => page.evaluate(inspect, { expected, question: true });
  expect(await read()).toEqual([]);
  return read;
}

test('sweep catches a content swap with intact badges, overlap, hidden and missing choices', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 1);
  await page.locator('.Choice').evaluateAll(choices => {
    const [a, b, c, d] = choices as HTMLElement[];
    a.querySelector('.Blocks')!.replaceChildren(...b.querySelector('.Blocks')!.cloneNode(true).childNodes);
    b.style.transform = 'translateY(-30px)';
    c.style.visibility = 'hidden';
    d.remove();
  });
  const errors = (await read()).join('\n');
  expect(errors).toContain('[data-option="A"] .Blocks text/order');
  expect(errors).toContain('choice B overlap');
  expect(errors).toContain('choice C hidden');
  expect(errors).toContain('expected four radios');
});

test('sweep catches missing, incorrect and unpainted row numbers and a block outside its pane', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 5);
  await page.locator('.Log').evaluate(log => {
    const rows = log.querySelectorAll<HTMLElement>('[data-n]');
    rows[0].dataset.n = '123';
    rows[1].remove();
    document.styleSheets[0].insertRule('.Log__n::before { content: none }');
    log.style.transform = 'translateX(-1500px)';
  });
  const errors = (await read()).join('\n');
  expect(errors).toContain('row numbers');
  expect(errors).toContain('row number not painted');
  expect(errors).toContain('outside pane horizontally');
});

test('sweep catches an empty stem and a removed image even with its caption intact', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 25);
  await page.locator('.QuestionPane__stem [data-apcy-block]').evaluate(node => node.replaceChildren());
  await page.locator('.Figure__image').evaluate(img => img.remove());
  const errors = (await read()).join('\n');
  expect(errors).toContain('empty block');
  expect(errors).toContain('figure missing or wrong');
});
