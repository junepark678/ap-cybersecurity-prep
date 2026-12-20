import type { Page } from '@playwright/test';
import { test, expect } from './fixtures.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord } from './support/sitting.ts';
import { inspect, scopes } from './sweep/layout.ts';
import { targets, VIEWS } from './sweep/plan.ts';

test.use({ viewport: VIEWS[1] });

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

test('sweep catches a clipped radio even when its centre is hittable', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 1);
  await page.locator('.Choices').evaluate(group => {
    group.style.maxHeight = (group.getBoundingClientRect().height - 15) + 'px';
    group.style.overflow = 'clip';
  });
  await expect(page.locator('[data-option=D]')).not.toBeInViewport({ ratio: 1 });
  expect(await read()).toContain('choice D clipped or obscured');
});

test('sweep catches a covered edge even with full viewport intersection', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 1);
  const choice = page.locator('[data-option=B]');
  await choice.evaluate(node => {
    const cover = document.createElement('div');
    Object.assign(cover.style, { position: 'absolute', inset: '0 0 auto', height: '10px', background: 'white' });
    node.after(cover);
  });
  await expect(choice).toBeInViewport({ ratio: 1 });
  expect(await read()).toContain('choice B clipped or obscured');
});

test('sweep leaves focus clearance for choice D below a tall stem with a figure', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 25);
  const frame = page.locator('.ExamFrame__content');
  await expect(frame.locator('.QuestionPane__stimulus img')).toBeVisible();
  await expect(frame.getByRole('radio')).toHaveCount(4);
  const gap = () => frame.evaluate(node => {
    const bandBottom = node.getBoundingClientRect().top + node.clientTop + node.clientHeight;
    return bandBottom - node.querySelector('[data-option=D]')!.getBoundingClientRect().bottom;
  });

  await frame.evaluate(node => { node.scrollTop = 0; });
  // Put D just past a whole-pixel scroll offset, as in the release questions.
  const extraHeight = (await gap()) + 64.25;
  await frame.locator('.QuestionPane__stem').evaluate((stem, extra) => {
    stem.style.minHeight = `${stem.getBoundingClientRect().height + extra}px`;
  }, extraHeight);
  expect(await gap()).toBeCloseTo(-64.25, 1);

  expect(await read()).toEqual([]);
  const clearance = await gap();
  expect(clearance).toBeGreaterThanOrEqual(3);
  expect(clearance).toBeLessThan(4);
});

test('sweep checks each radio after scrolling a tall stack', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 35);
  const first = page.locator('[data-option=A]');
  await expect(first).not.toBeInViewport({ ratio: 1 });
  await expect(page.locator('[data-option=D]')).toBeInViewport({ ratio: 1 });
  await first.evaluate(choice => { choice.parentElement!.style.clipPath = 'inset(0 0 10px)'; });
  expect(await read()).toContain('choice A clipped or obscured');
});

test('sweep catches a displaced or transparent badge', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 1);
  await page.locator('.Choice__badge').evaluateAll(([a, b]) => {
    const dy = b.getBoundingClientRect().top - a.getBoundingClientRect().top;
    (a as HTMLElement).style.transform = `translateY(${dy}px)`;
  });
  expect(await read()).toContain('choice A badge outside radio');
  await page.locator('.Choice__badge').first().evaluate(badge => {
    badge.style.transform = '';
    badge.style.color = 'transparent';
  });
  expect(await read()).toContain('choice A badge not painted');
});

test('sweep catches an intermediate wrapper clipping the stem on either axis', async ({ page, appUrl }) => {
  const read = await open(page, appUrl, 1);
  const stem = page.locator('.QuestionPane__stem');
  await stem.evaluate(node => {
    const wrapper = document.createElement('div');
    node.style.width = node.getBoundingClientRect().width + 'px';
    node.before(wrapper);
    wrapper.append(node);
    wrapper.style.overflow = 'hidden';
    wrapper.style.maxHeight = '5px';
  });
  expect((await read()).join('\n')).toContain('.QuestionPane__stem vertically clipped');
  await stem.evaluate(node => {
    node.parentElement!.style.maxHeight = '';
    node.parentElement!.style.maxWidth = '100px';
  });
  expect((await read()).join('\n')).toContain('.QuestionPane__stem horizontally clipped');
});

for (const [number, selector] of [[10, '.Log__rows'], [20, '.Table__scroll'], [30, 'pre.Code']] as const) {
  test(`sweep allows horizontal scrolling inside ${selector} only`, async ({ page, appUrl }) => {
    const read = await open(page, appUrl, number);
    const scroller = page.locator(selector).first();
    expect(await scroller.evaluate(node => {
      node.style.maxWidth = '150px';
      node.scrollLeft = node.scrollWidth;
      return node.scrollLeft;
    })).toBeGreaterThan(0);
    expect(await read()).toEqual([]);
    await scroller.evaluate(node => { node.style.overflowX = 'hidden'; });
    expect((await read()).join('\n')).toContain('horizontal overflow');
  });
}

for (const [number, selector] of [[5, '.Log__n'], [15, 'tbody .Table__n']] as const) {
  test(`sweep catches transparent ${selector} numbers with intact content`, async ({ page, appUrl }) => {
    const read = await open(page, appUrl, number);
    for (const property of ['color', '-webkit-text-fill-color']) {
      await page.evaluate(rule => document.styleSheets[0].insertRule(rule),
        `${selector}::before { ${property}: transparent !important }`);
      expect((await read()).join('\n'), property).toContain('row number not painted');
      await page.evaluate(() => document.styleSheets[0].deleteRule(0));
    }
  });
}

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
