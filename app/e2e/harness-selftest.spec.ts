import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { expect, test } from './fixtures.ts';
import { advanceExamClock, dispatchKeyByCode, expectInside, expectNoHorizontalOverflow, pressCode, requirementHelpers } from './harness.ts';
import { outDir } from './support/paths.ts';
import { decodePng } from './support/png.ts';

// Synthetic requirements only: nothing here reads the UI specs.
const fixtures = requirementHelpers({ dir: () => resolve(import.meta.dirname, 'fixtures'), scope: 'self-test' });

test.describe('requirement helpers', () => {
  test('expectBox passes inside the tolerance and names the requirement outside it', async ({ page }) => {
    await page.setContent('<div id="near" style="width: 100.5px; height: 10px"></div><div id="far" style="width: 25px; height: 10px"></div>');
    await fixtures.expectBox(page.locator('#near'), 'FIXTURE-BOX');
    const failure = await fixtures.expectBox(page.locator('#far'), 'FIXTURE-BOX').then(() => undefined, (error: Error) => error);
    expect(failure?.message).toMatch(/FIXTURE-BOX/);
    expect(failure?.message).toMatch(/width is 25, expected 100 ± 1/);
  });

  test('expectBox honours the requirement\'s property', async ({ page }) => {
    await page.setContent('<div id="tall" style="width: 7px; height: 40px"></div>');
    await fixtures.expectBox(page.locator('#tall'), 'FIXTURE-HEIGHT');
  });

  test('a record without a value never borrows the next record\'s value', async ({ page }) => {
    await page.setContent('<div id="box" style="width: 999px"></div>');
    await expect(fixtures.expectBox(page.locator('#box'), 'FIXTURE-NO-VALUE')).rejects.toThrow(/FIXTURE-NO-VALUE.*no numeric or string "value"/);
  });

  test('string requirements compare exactly and a non-numeric style is an error, never NaN', async ({ page }) => {
    await page.setContent('<p id="p" style="color: rgb(10, 20, 30); font-family: serif">x</p>');
    await fixtures.expectStyle(page.locator('#p'), 'color', 'FIXTURE-COLOR');
    await expect(fixtures.expectStyle(page.locator('#p'), 'color', 'FIXTURE-COLOR-WRONG')).rejects.toThrow(/FIXTURE-COLOR-WRONG.*expected "rgb\(0, 0, 0\)"/);
    await expect(fixtures.expectStyle(page.locator('#p'), 'font-family', 'FIXTURE-WIDTH-STYLE')).rejects.toThrow(/FIXTURE-WIDTH-STYLE.*not a number/);
    await expect(fixtures.expectBox(page.locator('#p'), 'FIXTURE-COLOR')).rejects.toThrow(/FIXTURE-COLOR.*numeric value and tolerance/);
  });

  test('a px-wh record checks width and height, and a property option measures another side', async ({ page }) => {
    await page.setContent('<div id="pill" style="width: 80.5px; height: 40px"></div><div id="flat" style="width: 80px; height: 30px"></div>');
    await fixtures.expectBox(page.locator('#pill'), 'FIXTURE-WH');
    await expect(fixtures.expectBox(page.locator('#flat'), 'FIXTURE-WH')).rejects.toThrow(/FIXTURE-WH.*height is 30, expected 40 ± 1/);
    await fixtures.expectBox(page.locator('#flat'), 'FIXTURE-BOX', { property: 'height', box: box => ({ ...box, height: box.height + 70 }) });
  });

  test('hex-rgb records compare computed colours and rendered pixels per channel', async ({ page }) => {
    await page.setContent('<style>body{margin:0}</style><div id="near" style="width:20px;height:20px;background:rgb(52, 101, 154)"></div><div id="far" style="width:20px;height:20px;background:rgb(60, 102, 153)"></div>');
    await fixtures.expectStyle(page.locator('#near'), 'background-color', 'FIXTURE-HEX');
    await expect(fixtures.expectStyle(page.locator('#far'), 'background-color', 'FIXTURE-HEX')).rejects.toThrow(/FIXTURE-HEX.*rgb\(60, 102, 153\), expected #336699 ± 2/);
    await fixtures.expectPixel(page, { x: 10, y: 10 }, 'FIXTURE-HEX');
    await expect(fixtures.expectPixel(page, { x: 10, y: 30 }, 'FIXTURE-HEX')).rejects.toThrow(/FIXTURE-HEX.*pixel at \(10, 30\)/);
    await expect(fixtures.expectPixel(page, { x: 10, y: 10 }, 'FIXTURE-BOX')).rejects.toThrow(/needs a hex-rgb value/);
  });

  test('checkRequirement accepts requirement, decision and ruling ids and refuses unknown ones', async () => {
    let ran = 0;
    for (const id of ['FIXTURE-BOX', 'DEC-90', 'R90']) await fixtures.checkRequirement(id, () => { ran += 1; });
    expect(ran).toBe(3);
    await expect(fixtures.checkRequirement('DEC-91', () => { ran += 1; })).rejects.toThrow(/DEC-91 is not defined/);
    expect(ran).toBe(3);
  });

  test('assertions are recorded in this worker\'s coverage shard', async ({ page }) => {
    await page.setContent('<div id="box" style="width: 100px"></div>');
    await fixtures.expectBox(page.locator('#box'), 'FIXTURE-BOX');
    const directory = join(outDir(), 'coverage');
    expect(existsSync(directory)).toBe(true);
    const entries = readdirSync(directory).flatMap(name => readFileSync(join(directory, name), 'utf8').split('\n').filter(Boolean).map(line => JSON.parse(line) as { scope: string; id: string; runId: string }));
    expect(entries.some(entry => entry.scope === 'self-test' && entry.id === 'FIXTURE-BOX' && entry.runId === process.env.APCY_E2E_RUN_ID)).toBe(true);
  });
});

test('clock helper advances a fixture countdown by 80 minutes in under a second', async ({ page }) => {
  await page.clock.install();
  await page.setContent('<output id="remaining">4800000</output><script>const deadline=Date.now()+4800000;setInterval(() => { document.querySelector("#remaining").textContent=String(Math.max(0, deadline-Date.now())); }, 1000)</script>');
  const started = performance.now();
  await advanceExamClock(page);
  expect(await page.locator('#remaining').textContent()).toBe('0');
  expect(performance.now() - started).toBeLessThan(1000);
});

test('key helpers deliver the physical code', async ({ page }) => {
  await page.setContent('<input id="field"><script>window.events=[];document.addEventListener("keydown",e=>window.events.push({code:e.code,key:e.key,shift:e.shiftKey,ctrl:e.ctrlKey}),true)</script>');
  await page.locator('#field').focus();
  await pressCode(page, 'Tab', ['Shift']);
  await pressCode(page, 'Digit1', ['Control', 'Alt']);
  await dispatchKeyByCode(page.locator('#field'), 'Tab', { modifiers: ['Shift'] });
  const events = await page.evaluate(() => (window as unknown as { events: { code: string; key: string; shift: boolean; ctrl: boolean }[] }).events);
  const codes = events.map(event => event.code);
  expect(codes).toContain('Tab');
  expect(codes).toContain('Digit1');
  expect(events[events.length - 1]).toMatchObject({ code: 'Tab', key: 'Unidentified', shift: true });
  expect(events.find(event => event.code === 'Digit1')).toMatchObject({ ctrl: true });
});

test('geometry helpers detect overflow and containment', async ({ page }) => {
  await page.setContent('<div id="outer" style="width:100px;height:100px"><div id="in" style="width:50px;height:50px"></div><div id="out" style="width:150px;height:10px"></div></div>');
  await expectInside(page.locator('#in'), page.locator('#outer'));
  await expect(expectInside(page.locator('#out'), page.locator('#outer'))).rejects.toThrow(/not inside/);
  await expectNoHorizontalOverflow(page);
  await page.setContent('<div style="width:5000px;height:10px"></div>');
  await expect(expectNoHorizontalOverflow(page)).rejects.toThrow(/overflows horizontally/);
});

test('shot writes a stable per-project file and refuses a name collision', async ({ page, shot }, testInfo) => {
  const viewport = { width: 640, height: 480 };
  await page.setViewportSize(viewport);
  await page.setContent('<h1>shot</h1>');
  const path = await shot('selftest');
  expect(existsSync(path)).toBe(true);
  expect(path).toContain(join('screenshots', testInfo.project.name));
  expect(path.endsWith('harness-selftest--selftest.png')).toBe(true);
  expect(await page.evaluate(() => window.devicePixelRatio)).toBe(1);
  expect(decodePng(readFileSync(path))).toMatchObject(viewport);
  await expect(shot('selftest')).rejects.toThrow(/name collision/);
});
