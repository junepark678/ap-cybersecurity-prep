import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectNoHorizontalOverflow, measure } from './harness.ts';
import { holdShortcut } from './support/keys.ts';
import { LAYOUT_VIEWPORTS, REQUIRED_VIEWPORTS } from './viewports.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The typed-response editor of #93 (B3.5) on the response-editor lab (dist/gallery-editor.html, development builds):
 * the shipped editor bound to the real engine, `createLocalStorage` and `attachStorage`, in a Section II sitting of
 * fx-mini (parts A and B, 10 minutes). Over HTTP in Chromium and WebKit. Requirement ids are the tests' tags and are
 * recorded by the requirement helpers; the stored response is read back from the read-only view the lab draws from
 * the engine's state, and from the storage record itself.
 */
const FLOW = REQUIRED_VIEWPORTS[0];
test.use({ deviceScaleFactor: 1 });

const FUNCTIONS = ['bold', 'italic', 'underline', 'symbols', 'cut', 'copy', 'paste', 'undo', 'redo', 'superscript', 'subscript', 'indent'] as const;
const NAMES = [text.toolBold, text.toolItalic, text.toolUnderline, text.toolSymbols, text.toolCut, text.toolCopy, text.toolPaste,
  text.toolUndo, text.toolRedo, text.toolSuperscript, text.toolSubscript, text.toolIndent];

type Run = { text: string; marks: string[] };
type Paragraph = { indent: number; runs: Run[] };

async function openLab(page: Page, appUrl: string, viewport: { width: number; height: number } = FLOW) {
  await page.setViewportSize(viewport);
  await page.goto(new URL('gallery-editor.html', appUrl).href);
  await expect(page.locator('#part-A .ResponseEditor__text')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
const box = (page: Page, part = 'A') => page.locator(`#part-${part} .ResponseEditor__text`);
const tool = (page: Page, fn: string, part = 'A') => page.locator(`#part-${part} [data-function="${fn}"]`);
const caption = (page: Page, part = 'A') => page.locator(`#part-${part}-caption`);
const stored = (page: Page, part = 'A') => page.locator(`#stored-${part}`);

/** Paragraphs, runs and marks of a rendered response (the editor or the read-only view), merged like ResponseDoc. */
function readRuns(locator: Locator): Promise<Paragraph[]> {
  return locator.evaluate(root => {
    const tags: Record<string, string> = { STRONG: 'bold', EM: 'italic', U: 'underline', SUP: 'superscript', SUB: 'subscript' };
    const order = ['bold', 'italic', 'underline', 'superscript', 'subscript'];
    return Array.from(root.querySelectorAll('p'), p => {
      const runs: { text: string; marks: string[] }[] = [];
      const walker = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
      for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const marks = new Set<string>();
        for (let at = node.parentElement; at && at !== p; at = at.parentElement) if (tags[at.tagName]) marks.add(tags[at.tagName]);
        const list = order.filter(mark => marks.has(mark));
        const last = runs[runs.length - 1];
        if (last && last.marks.join() === list.join()) last.text += node.textContent ?? '';
        else if (node.textContent) runs.push({ text: node.textContent, marks: list });
      }
      return { indent: Number(p.getAttribute('data-indent') ?? 0), runs };
    });
  });
}
/** The attempt record the storage adapter last wrote. */
function storedRecord(page: Page): Promise<{ phase: { kind: string }; attempt: { responses: Record<string, { paragraphs: Paragraph[] }>; sections: { II: { timer: { deadline: number } } } } }> {
  return page.evaluate(() => {
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i)!;
      if (key.startsWith('apcy:v1:attempt:')) return JSON.parse(localStorage.getItem(key)!).snapshot;
    }
    throw new Error('no attempt record');
  });
}
const plain = (paragraphs: Paragraph[]) => paragraphs.map(p => p.runs.map(r => r.text).join('')).join('\n');
async function waitSaved(page: Page) { await expect(page.locator('#lab-save-status')).toHaveText('saved'); }

/** A paste event carrying a scripted clipboard: what another page would have put there. */
async function scriptedPaste(target: Locator, data: Record<string, string>) {
  return target.evaluate((element, entries) => {
    const transfer = new DataTransfer();
    for (const [type, value] of Object.entries(entries)) transfer.setData(type, value);
    const event = new ClipboardEvent('paste', { clipboardData: transfer, bubbles: true, cancelable: true });
    element.dispatchEvent(event);
    return event.defaultPrevented;
  }, data);
}

test.describe('response editor', () => {
  for (const viewport of REQUIRED_VIEWPORTS) {
    test(`toolbar order, caption position and box at ${viewport.width}×${viewport.height}`,
      { tag: ['@UI-FRQ-03', '@UI-FRQ-04', '@UI-FRQ-05', '@UI-FRQ-06', '@UI-FRQ-07', '@DEC-56', '@DEC-57', '@DEC-58', '@UI-FRQ-10', '@UI-FRQ-11'] },
      async ({ page, appUrl, shot }) => {
        await openLab(page, appUrl, viewport);
        const editor = page.locator('#part-A');
        const buttons = editor.locator('.EditorToolbar__button');
        const toolbar = editor.locator('[role="toolbar"]');
        await checkRequirement('UI-FRQ-04', async () => {
          await expect(buttons).toHaveCount(12);
          expect(await buttons.evaluateAll(list => list.map(b => b.getAttribute('aria-label')))).toEqual(NAMES);
          await expect(toolbar).toHaveAttribute('aria-label', 'Part A response formatting');
        });
        await checkRequirement('UI-FRQ-05', async () => {
          const boxes = await buttons.evaluateAll(list => list.map(b => { const r = b.getBoundingClientRect(); return { x: r.left, right: r.right, mid: r.top + r.height / 2, fn: b.getAttribute('data-function') }; }));
          expect(boxes.map(b => b.fn)).toEqual([...FUNCTIONS]);
          for (let i = 1; i < boxes.length; i++) {
            expect(boxes[i].x, `${boxes[i].fn} right of ${boxes[i - 1].fn}`).toBeGreaterThanOrEqual(boxes[i - 1].right);
            expect(Math.abs(boxes[i].mid - boxes[0].mid), `${boxes[i].fn} in the same row`).toBeLessThanOrEqual(0.5);
          }
        });
        const writing = box(page);
        const frame = editor.locator('.ResponseEditor__box');
        await checkRequirement('UI-FRQ-06', async () => {
          await expect(caption(page)).toHaveText(text.saveCaption);
          const [c, bar, outer] = [await measure(caption(page)), await measure(toolbar), await measure(frame)];
          expect(c.y + c.height, 'caption above the toolbar').toBeLessThanOrEqual(bar.y + 0.5);
          expect(Math.abs(c.x + c.width - (outer.x + outer.width)), 'caption right-aligned with the box').toBeLessThanOrEqual(1);
          expect(c.x, 'caption on the right half').toBeGreaterThan(outer.x + outer.width / 2);
          await expect(caption(page)).toHaveCSS('font-size', '12px');
          await expect(caption(page)).toHaveCSS('color', 'rgb(92, 92, 92)');
        });
        await checkRequirement('UI-FRQ-07', async () => {
          const [bar, outer] = [await measure(toolbar), await measure(frame)];
          expect(outer.y, 'box below the toolbar').toBeGreaterThanOrEqual(bar.y + bar.height - 3.5);
          expect(outer.y - (bar.y + bar.height), 'box immediately below').toBeLessThanOrEqual(12);
          await expect(frame).toHaveCSS('background-color', 'rgb(255, 255, 255)');
          await expect(frame).toHaveCSS('border-top-width', '1px');
          await expect(frame).toHaveCSS('border-top-style', 'solid');
        });
        await checkRequirement('DEC-56', async () => {
          await expect(editor.locator('.ResponseEditor__label')).toHaveText('Part A response');
          await expect(page.locator('#part-B .ResponseEditor__label')).toHaveText('Part B response');
          expect((await measure(writing)).height).toBeGreaterThanOrEqual(132);
          await expect(writing).toHaveCSS('min-height', '132px');
          await expect(writing).toHaveAttribute('aria-labelledby', 'part-A-label');
        });
        await checkRequirement('UI-FRQ-03', async () => {
          expect(plain(await readRuns(writing))).toBe('');
          expect(plain(await readRuns(stored(page)))).toBe('');
        });
        await checkRequirement('UI-FRQ-11', async () => {
          await expect(writing).toHaveAttribute('spellcheck', 'false');
          expect(await writing.evaluate(element => (element as HTMLElement).spellcheck)).toBe(false);
        });
        await checkRequirement('DEC-57', async () => {
          await expect(writing).toHaveAttribute('autocorrect', 'off');
          await expect(writing).toHaveAttribute('autocapitalize', 'off');
          await expect(writing).toHaveAttribute('autocomplete', 'off');
          await expect(writing).toHaveCSS('white-space', 'pre-wrap');
          expect(await writing.evaluate(element => getComputedStyle(element).fontFamily)).toMatch(/^"?Noto Serif"?,/);
        });
        await checkRequirement('UI-FRQ-10', async () => {
          await writing.click();
          await page.keyboard.type('three short words');
          const visible = await editor.evaluate(element => (element as HTMLElement).innerText);
          expect(visible).not.toMatch(/\b\d+\s*(words?|characters?)\b/i);
          expect(visible).not.toMatch(/\bword count\b/i);
        });
        await expectNoHorizontalOverflow(page);
        await shot(`toolbar-${viewport.width}x${viewport.height}`, toolbar);
        if (viewport === FLOW) await shot('editor-empty-and-typed', editor);
      });
  }

  for (const viewport of LAYOUT_VIEWPORTS) {
    test(`keeps one toolbar row at ${viewport.width}×${viewport.height}`, { tag: ['@UI-FRQ-05'] }, async ({ page, appUrl }) => {
      await openLab(page, appUrl, viewport);
      await expectNoHorizontalOverflow(page);
      await checkRequirement('UI-FRQ-05', async () => {
        const tops = await page.locator('#part-A .EditorToolbar__button').evaluateAll(list => list.map(b => Math.round(b.getBoundingClientRect().top)));
        expect(new Set(tops).size, 'one row').toBe(1);
        // A row wider than its pane scrolls sideways to the focused function instead of wrapping.
        await box(page).click();
        await page.keyboard.press('Alt+F10');
        await page.keyboard.press('End');
        await expect(tool(page, 'indent')).toBeFocused();
        await expect(tool(page, 'indent')).toBeInViewport();
      });
    });
  }

  test('each toolbar function works by click and by its shortcut', { tag: ['@UI-KEY-14', '@UI-KEY-15', '@UI-KEY-16', '@UI-KEY-17', '@UI-KEY-18', '@UI-KEY-21', '@DEC-62', '@DEC-63', '@UI-FRQ-04'] },
    async ({ page, appUrl, context, browserName }) => {
      if (browserName === 'chromium') await context.grantPermissions(['clipboard-read', 'clipboard-write']);
      await openLab(page, appUrl);
      const writing = box(page);
      const reset = async () => {
        await writing.click();
        await page.keyboard.press('Control+a');
        await page.keyboard.press('Delete');
        await expect.poll(async () => plain(await readRuns(stored(page)))).toBe('');
        // Edits less than 500 ms apart at one place are one undo step (ProseMirror history); keep the reset its own.
        await page.waitForTimeout(600);
      };
      // Each mark: switch it on, type, switch it off, type; then the run must carry exactly that mark.
      const marks: [string, string, string][] = [
        ['bold', 'Control+b', 'UI-KEY-14'], ['italic', 'Control+i', 'UI-KEY-14'], ['underline', 'Control+u', 'UI-KEY-14'],
        ['superscript', 'Control+Shift+Equal', 'UI-KEY-15'], ['subscript', 'Control+Shift+Minus', 'UI-KEY-15']
      ];
      for (const [fn, chord, id] of marks) for (const via of ['click', 'shortcut'] as const) {
        await checkRequirement(id, async () => {
          await reset();
          await page.keyboard.type('x');
          if (via === 'click') await tool(page, fn).click(); else await page.keyboard.press(chord);
          await expect(tool(page, fn)).toHaveAttribute('aria-pressed', 'true');
          await page.keyboard.type('y');
          if (via === 'click') await tool(page, fn).click(); else await page.keyboard.press(chord);
          await expect(tool(page, fn)).toHaveAttribute('aria-pressed', 'false');
          await page.keyboard.type('z');
          const expected = [{ indent: 0, runs: [{ text: 'x', marks: [] }, { text: 'y', marks: [fn] }, { text: 'z', marks: [] }] }];
          expect(await readRuns(writing), `${fn} by ${via}`).toEqual(expected);
          await expect.poll(() => readRuns(stored(page)), `${fn} by ${via} reaches the engine`).toEqual(expected);
        });
      }

      // Undo and redo (UI-KEY-16): Ctrl+Z, Ctrl+Y and Ctrl+Shift+Z, and both buttons.
      for (const [undoVia, redoVia] of [['Control+z', 'Control+y'], ['Control+z', 'Control+Shift+z'], ['click', 'click']] as const) {
        await checkRequirement('UI-KEY-16', async () => {
          await reset();
          await page.keyboard.type('undo me');
          if (undoVia === 'click') await tool(page, 'undo').click(); else await page.keyboard.press(undoVia);
          await expect.poll(async () => plain(await readRuns(stored(page))), `undo by ${undoVia}`).toBe('');
          if (redoVia === 'click') await tool(page, 'redo').click(); else await page.keyboard.press(redoVia);
          await expect.poll(async () => plain(await readRuns(stored(page))), `redo by ${redoVia}`).toBe('undo me');
        });
      }

      // Special characters (UI-KEY-17, DEC-62): the button and Ctrl+Shift+Slash open the picker; Escape closes it.
      for (const via of ['click', 'shortcut'] as const) {
        await checkRequirement('UI-KEY-17', async () => {
          await reset();
          if (via === 'click') await tool(page, 'symbols').click(); else await page.keyboard.press('Control+Shift+Slash');
          await expect(page.locator('.SymbolPicker [role="dialog"]')).toBeVisible();
          await expect(tool(page, 'symbols')).toHaveAttribute('aria-expanded', 'true');
          await page.keyboard.press('Escape');
          await expect(page.locator('.SymbolPicker')).toHaveCount(0);
          await expect(writing).toBeFocused();
        });
      }

      // Focus the toolbar (UI-KEY-18): Alt+F10 from the box; Escape returns. The toolbar is one Tab stop.
      await checkRequirement('UI-KEY-18', async () => {
        await writing.click();
        await page.keyboard.press('Alt+F10');
        await expect(tool(page, 'bold')).toBeFocused();
        await expect(page.locator('#part-A .EditorToolbar__button[tabindex="0"]')).toHaveCount(1);
        await page.keyboard.press('ArrowRight');
        await expect(tool(page, 'italic')).toBeFocused();
        await page.keyboard.press('ArrowLeft');
        await page.keyboard.press('ArrowLeft');
        await expect(tool(page, 'indent')).toBeFocused();
        await page.keyboard.press('Home');
        await expect(tool(page, 'bold')).toBeFocused();
        await page.keyboard.press('Escape');
        await expect(writing).toBeFocused();
      });

      // Indent has no chord in the spec table; by click, and from the keyboard through the toolbar.
      for (const via of ['click', 'toolbar keys'] as const) {
        await checkRequirement('UI-FRQ-04', async () => {
          await reset();
          await page.keyboard.type('nested');
          if (via === 'click') await tool(page, 'indent').click();
          else { await page.keyboard.press('Alt+F10'); await page.keyboard.press('End'); await page.keyboard.press('Enter'); }
          await expect.poll(() => readRuns(stored(page)), `indent by ${via}`).toEqual([{ indent: 1, runs: [{ text: 'nested', marks: [] }] }]);
        });
      }

      // Cut, copy and paste (DEC-63): the native chords act once; the buttons use the clipboard where the webview
      // allows it and otherwise say which chord to use. Native clipboard events are counted to prove "once".
      await page.evaluate(() => {
        const counts = { copy: 0, cut: 0, paste: 0 };
        (window as unknown as { __clipboardEvents: typeof counts }).__clipboardEvents = counts;
        for (const type of ['copy', 'cut', 'paste'] as const) document.addEventListener(type, () => { counts[type] += 1; }, true);
      });
      const clipboardEvents = () => page.evaluate(() => ({ ...(window as unknown as { __clipboardEvents: Record<string, number> }).__clipboardEvents }));
      const checkClipboard = (via: 'shortcut' | 'click') =>
        checkRequirement('DEC-63', async () => {
          await reset();
          await page.keyboard.type('alpha');
          await page.keyboard.press('Shift+Home');
          const before = await clipboardEvents();
          if (via === 'click') await tool(page, 'copy').click(); else await holdShortcut(page, 'KeyC');
          expect((await clipboardEvents()).copy - before.copy, `one copy event by ${via}`).toBe(1);
          await page.keyboard.press('End');
          const pasted = via === 'click' && browserName === 'chromium';
          if (via === 'shortcut' || pasted) {
            if (via === 'click') await tool(page, 'paste').click(); else await holdShortcut(page, 'KeyV');
            if (via === 'shortcut') expect((await clipboardEvents()).paste - before.paste).toBe(1);
            await expect.poll(async () => plain(await readRuns(stored(page))), `copy and paste by ${via}, exactly once`).toBe('alphaalpha');
            await page.keyboard.press('Shift+Home');
            const beforeCut = await clipboardEvents();
            if (via === 'click') await tool(page, 'cut').click(); else await holdShortcut(page, 'KeyX');
            await expect.poll(async () => plain(await readRuns(stored(page))), `cut by ${via}`).toBe('');
            expect((await clipboardEvents()).cut - beforeCut.cut, `one cut event by ${via}`).toBe(1);
            if (via === 'click') await tool(page, 'paste').click(); else await page.keyboard.press('Control+v');
            await expect.poll(async () => plain(await readRuns(stored(page))), `paste after cut by ${via}`).toBe('alphaalpha');
          } else {
            // WebKit refuses the asynchronous clipboard to a button: nothing is inserted and the chord is named.
            await tool(page, 'paste').click();
            await expect(page.locator('#part-A-notice')).toHaveText(t('clipboardBlocked', { name: text.toolPaste, chord: `${text.keyCtrl}+V` }));
            expect(plain(await readRuns(stored(page)))).toBe('alpha');
            await page.keyboard.press('Shift+Home');
            const beforeCut = await clipboardEvents();
            await tool(page, 'cut').click();
            await expect.poll(async () => plain(await readRuns(stored(page))), 'cut by click').toBe('');
            expect((await clipboardEvents()).cut - beforeCut.cut, 'one cut event by click').toBe(1);
          }
        });
      await checkRequirement('UI-KEY-21', () => checkClipboard('shortcut'));
      await checkClipboard('click');
    });

  test('the DEC-64 fallback sequences reach the same functions', { tag: ['@DEC-64'] }, async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const writing = box(page);
    await checkRequirement('DEC-64', async () => {
      await writing.click();
      for (const [key, fn] of [['KeyR', 'bold'], ['KeyI', 'italic'], ['KeyU', 'underline'], ['KeyP', 'superscript']] as const) {
        await page.keyboard.press('Control+Comma');
        await page.keyboard.press(key);
        await expect(tool(page, fn), `Ctrl+, then ${key}`).toHaveAttribute('aria-pressed', 'true');
        await page.keyboard.type(fn[0]);
        await page.keyboard.press('Control+Comma');
        await page.keyboard.press(key);
      }
      await expect.poll(() => readRuns(stored(page))).toEqual([{ indent: 0, runs: [
        { text: 'b', marks: ['bold'] }, { text: 'i', marks: ['italic'] }, { text: 'u', marks: ['underline'] }, { text: 's', marks: ['superscript'] }
      ] }]);
      // The four letters were typed within one history step.
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyZ');
      await expect.poll(async () => plain(await readRuns(stored(page)))).toBe('');
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyY');
      await expect.poll(async () => plain(await readRuns(stored(page)))).toBe('bius');
      // An unrecognized second key is consumed without typing; Escape cancels the prefix.
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyQ');
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('Escape');
      await expect(writing).toBeFocused();
      await expect.poll(async () => plain(await readRuns(stored(page)))).toBe('bius');
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyJ');
      await expect(page.locator('.SymbolPicker [role="dialog"]')).toBeVisible();
      await page.keyboard.press('Escape');
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyK');
      await expect(page.locator('#part-A .EditorToolbar__button[tabindex="0"]')).toBeFocused();
    });
  });

  test('undo and redo step through at least twenty edits', { tag: ['@UI-KEY-16'] }, async ({ page, appUrl }) => {
    await page.clock.install({ time: new Date('2026-12-17T09:00:00Z') });
    await openLab(page, appUrl);
    await page.clock.pauseAt(new Date('2026-12-17T09:00:05Z'));
    const writing = box(page);
    await writing.click();
    const letters = 'abcdefghijklmnopqrstuvwxy';
    await checkRequirement('UI-KEY-16', async () => {
      // One edit per second of page time: each is its own history step.
      for (const letter of letters) { await page.keyboard.type(letter); await page.clock.runFor(1000); }
      await expect.poll(async () => plain(await readRuns(stored(page)))).toBe(letters);
      for (let i = 1; i <= letters.length; i++) {
        await page.keyboard.press('Control+z');
        await expect.poll(async () => plain(await readRuns(stored(page))), `undo ${i}`).toBe(letters.slice(0, -i));
      }
      await expect(tool(page, 'undo')).toHaveAttribute('aria-disabled', 'true');
      for (let i = 1; i <= letters.length; i++) {
        await page.keyboard.press('Control+y');
        await expect.poll(async () => plain(await readRuns(stored(page))), `redo ${i}`).toBe(letters.slice(0, i));
      }
      await expect(tool(page, 'redo')).toHaveAttribute('aria-disabled', 'true');
    });
  });

  test('cutting and pasting a whole answer keeps the first indent, spaces and marks',
    { tag: ['@DEC-63', '@DEC-57', '@DEC-58'] }, async ({ page, appUrl, context, browserName }) => {
      if (browserName === 'chromium') await context.grantPermissions(['clipboard-read', 'clipboard-write']);
      await openLab(page, appUrl);
      const writing = box(page);
      await writing.click();
      await page.keyboard.type('A  B');
      await tool(page, 'indent').click();
      const expected: Paragraph[] = [{ indent: 1, runs: [{ text: 'A  B', marks: [] }] }];
      const empty = [{ indent: 0, runs: [] }];
      const roundTrip = async (via: 'keyboard' | 'toolbar') => {
        expect(await readRuns(writing)).toEqual(expected);
        await page.keyboard.press('Control+a');
        await page.keyboard.press('Control+x');
        await expect.poll(() => readRuns(stored(page))).toEqual(empty);
        if (via === 'toolbar') await tool(page, 'paste').click();
        else await page.keyboard.press('Control+v');
        await expect.poll(() => readRuns(stored(page))).toEqual(expected);
        // Even back-to-back, Cut and Paste must form separate history steps.
        for (const key of ['Control+z', 'Control+y']) {
          await page.keyboard.press(key);
          await expect.poll(() => readRuns(stored(page))).toEqual(empty);
          await page.keyboard.press(key);
          await expect.poll(() => readRuns(stored(page))).toEqual(expected);
        }
      };
      await checkRequirement('DEC-63', () => roundTrip('keyboard'));
      await page.keyboard.press('Enter');
      await tool(page, 'indent').click();
      await tool(page, 'bold').click();
      await page.keyboard.type('C   D');
      expected.push({ indent: 2, runs: [{ text: 'C   D', marks: ['bold'] }] });
      // Playwright WebKit refuses asynchronous clipboard access, as covered by the toolbar test.
      await checkRequirement('DEC-57', () => roundTrip(browserName === 'chromium' ? 'toolbar' : 'keyboard'));
      await checkRequirement('DEC-58', async () => {
        await expect.poll(async () => (await storedRecord(page)).attempt.responses.A.paragraphs).toEqual(expected);
        await page.reload();
        await expect(writing).toBeVisible();
        expect(await readRuns(writing)).toEqual(expected);
      });
    });

  test('pasting into a paragraph keeps the surrounding text and destination indent',
    { tag: ['@DEC-63'] }, async ({ page, appUrl }) => {
      await openLab(page, appUrl);
      const writing = box(page);
      await writing.click();
      await page.keyboard.type('AXZ');
      await tool(page, 'indent').click();
      await page.keyboard.press('ArrowLeft');
      await page.keyboard.press('Shift+ArrowLeft');
      await checkRequirement('DEC-63', async () => {
        await scriptedPaste(writing, { 'text/html': '<p data-indent="3" data-pm-slice="0 0 []"><b>B  C</b></p>' });
        await expect.poll(() => readRuns(stored(page))).toEqual([{ indent: 1, runs: [
          { text: 'A', marks: [] }, { text: 'B  C', marks: ['bold'] }, { text: 'Z', marks: [] }
        ] }]);
      });
    });

  test('pasting formatted content keeps only text, the allowed marks and paragraphs', { tag: ['@DEC-63', '@DEC-57'] }, async ({ page, appUrl, context, browserName }) => {
    // Formatting as another page puts it on the clipboard: headings, colours, fonts, links, an image, a list, a table.
    const foreign = '<meta charset="utf-8"><h2 style="color:#c00;font-family:Comic Sans MS">Incident <a href="https://example.invalid/">summary</a></h2>' +
      '<p style="background:yellow;font-size:30px">Port <b>22</b> is <span style="font-style:italic;color:blue">open</span> and ' +
      '<span style="text-decoration:underline">logged</span>; 2<sup>8</sup> hosts, CO<sub>2</sub>.<img src="tracker.png" alt="x"></p>' +
      '<ul><li><strong>first</strong> item</li><li>second<br>line</li></ul><table><tr><td>cell</td><td><code>rm -rf</code></td></tr></table>';
    const expected: Paragraph[] = [
      { indent: 0, runs: [{ text: 'Incident summary', marks: [] }] },
      { indent: 0, runs: [{ text: 'Port ', marks: [] }, { text: '22', marks: ['bold'] }, { text: ' is ', marks: [] }, { text: 'open', marks: ['italic'] },
        { text: ' and ', marks: [] }, { text: 'logged', marks: ['underline'] }, { text: '; 2', marks: [] }, { text: '8', marks: ['superscript'] },
        { text: ' hosts, CO', marks: [] }, { text: '2', marks: ['subscript'] }, { text: '.', marks: [] }] },
      { indent: 0, runs: [{ text: 'first', marks: ['bold'] }, { text: ' item', marks: [] }] },
      { indent: 0, runs: [{ text: 'second', marks: [] }] },
      { indent: 0, runs: [{ text: 'line', marks: [] }] },
      { indent: 0, runs: [{ text: 'cell', marks: [] }] },
      { indent: 0, runs: [{ text: 'rm -rf', marks: [] }] }
    ];
    await openLab(page, appUrl);
    const writing = box(page);
    await checkRequirement('DEC-63', async () => {
      await writing.click();
      expect(await scriptedPaste(writing, { 'text/html': foreign, 'text/plain': 'Incident summary' }), 'the editor handles the paste').toBe(true);
      await expect.poll(() => readRuns(stored(page))).toEqual(expected);
      expect(await readRuns(writing)).toEqual(expected);
      expect(await writing.evaluate(element => element.querySelectorAll('a, img, h2, ul, li, table, td, code, span, [style], [class]:not(.ProseMirror-trailingBreak)').length)).toBe(0);
      // The coalesced write (250 ms) carries the same reduced response.
      await expect.poll(async () => (await storedRecord(page)).attempt.responses.A.paragraphs).toEqual(expected);
    });
    if (browserName === 'chromium') {
      // The real clipboard: another page of the app writes rich HTML, then Ctrl+V in the box.
      await context.grantPermissions(['clipboard-read', 'clipboard-write']);
      const other = await context.newPage();
      await other.goto(new URL('gallery.html', appUrl).href);
      await other.evaluate(async html => {
        await navigator.clipboard.write([new ClipboardItem({ 'text/html': new Blob([html], { type: 'text/html' }), 'text/plain': new Blob(['plain'], { type: 'text/plain' }) })]);
      }, foreign);
      await other.close();
      await writing.click();
      await page.keyboard.press('Control+a');
      await page.keyboard.press('Control+v');
      await expect.poll(() => readRuns(stored(page))).toEqual(expected);
    }
  });

  test('paste ignores foreign slice metadata and never replaces an answer with discarded content',
    { tag: ['@DEC-63'] }, async ({ page, appUrl }) => {
      const errors: Error[] = [];
      page.on('pageerror', error => errors.push(error));
      await openLab(page, appUrl);
      const writing = box(page);
      await writing.click();
      await page.keyboard.type('KEEP');
      await checkRequirement('DEC-63', async () => {
        for (const [html, fallback, expected] of [
          ['<p><img alt="image"></p>', '', 'KEEP'],
          ['<img alt="image">', 'usable text', 'usable text'],
          ['<p data-pm-slice="1 1 null"><b>valid</b></p>', 'plain', 'valid'],
          ['<p data-pm-slice="1 1 []">a  b\tc</p>', 'plain', 'a  b\tc'],
          ['<b DATA-PM-SLICE="1 1 []">title</b><p>body</p>', 'plain', 'title\nbody'],
          ['<p data-pm-slice=\'1 1 ["paragraph",null]\'>data-pm-slice</p>', '', 'data-pm-slice']
        ]) {
          await page.keyboard.press('Control+a');
          expect(await scriptedPaste(writing, { 'text/html': html, 'text/plain': fallback }), html).toBe(true);
          expect(errors).toEqual([]);
          expect(plain(await readRuns(writing))).toBe(expected);
          await expect.poll(async () => plain(await readRuns(stored(page)))).toBe(expected);
          if (expected === 'valid') await expect(writing.locator('strong')).toHaveText(expected);
        }
        // The toolbar gets the same two formats from the asynchronous API.
        await page.evaluate(() => {
          const formats: Record<string, string> = { 'text/html': '<p><img></p>', 'text/plain': 'toolbar text' };
          Object.defineProperty(navigator, 'clipboard', { value: {
            read: async () => [{ types: Object.keys(formats), getType: async (type: string) => new Blob([formats[type]], { type }) }]
          } });
        });
        await page.keyboard.press('Control+a');
        await tool(page, 'paste').click();
        await expect(stored(page)).toHaveText('toolbar text');
        expect(errors).toEqual([]);
      });
    });

  test('delayed clipboard access cannot cut another selection or paste after time-up',
    { tag: ['@DEC-63', '@UI-FRQ-19'] }, async ({ page, appUrl }) => {
      await page.clock.install({ time: new Date('2026-12-17T09:00:00Z') });
      await openLab(page, appUrl);
      const writing = box(page);
      await writing.click();
      await page.keyboard.type('one two');
      await waitSaved(page);
      const { deadline } = (await storedRecord(page)).attempt.sections.II.timer;
      await page.evaluate(() => {
        document.execCommand = () => false; // Exercise the async Cut fallback.
        Object.defineProperty(navigator, 'clipboard', { value: {
          writeText: (value: string) => new Promise<void>(resolve => {
            document.body.dataset.written = value;
            window.addEventListener('allow-cut', () => resolve(), { once: true });
          }),
          readText: () => new Promise<string>(resolve => {
            document.body.dataset.read = 'pending';
            window.addEventListener('allow-paste', () => resolve('late'), { once: true });
          })
        } });
      });
      await checkRequirement('DEC-63', async () => {
        for (let i = 0; i < 3; i++) await page.keyboard.press('Shift+ArrowLeft');
        await tool(page, 'cut').click();
        await expect(page.locator('body')).toHaveAttribute('data-written', 'two');
        await page.keyboard.press('Home');
        for (let i = 0; i < 3; i++) await page.keyboard.press('Shift+ArrowRight');
        expect(await page.evaluate(() => getSelection()?.toString())).toBe('one');
        await page.evaluate(() => window.dispatchEvent(new Event('allow-cut')));
        await expect(writing).toHaveText('one two');
        await expect(stored(page)).toHaveText('one two');
      });
      await checkRequirement('UI-FRQ-19', async () => {
        await tool(page, 'paste').click();
        await expect(page.locator('body')).toHaveAttribute('data-read', 'pending');
        await page.clock.pauseAt(deadline + 500);
        await expect(writing).toHaveAttribute('aria-readonly', 'true');
        await page.evaluate(() => window.dispatchEvent(new Event('allow-paste')));
        await expect(writing).toHaveText('one two');
        expect(plain((await storedRecord(page)).attempt.responses.A.paragraphs)).toBe('one two');
      });
    });

  test('the special-characters popover inserts at the caret and returns focus', { tag: ['@UI-FRQ-08', '@UI-FRQ-09', '@DEC-62'] }, async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const writing = box(page);
    await writing.click();
    await page.keyboard.type('ab');
    await page.keyboard.press('ArrowLeft');
    const picker = page.locator('.SymbolPicker [role="dialog"]');
    await checkRequirement('UI-FRQ-09', async () => {
      const idle = await tool(page, 'symbols').evaluate(element => getComputedStyle(element).backgroundColor);
      await tool(page, 'symbols').click();
      await expect(picker).toBeVisible();
      await expect(tool(page, 'symbols')).toHaveClass(/EditorToolbar__button--open/);
      await expect(tool(page, 'symbols')).toHaveAttribute('aria-expanded', 'true');
      await expect(tool(page, 'symbols')).toHaveCSS('background-color', 'rgb(224, 224, 224)');
      expect(idle).not.toBe('rgb(224, 224, 224)');
    });
    await checkRequirement('UI-FRQ-08', async () => {
      const options = await picker.locator('select option').allTextContents();
      expect(options).toEqual(['All', 'Common', 'Currency', 'Greek', 'Latin', 'Mathematical', 'Arrows', 'Text']);
      await picker.locator('select').selectOption('greek');
      await expect(picker.getByRole('group')).toHaveAttribute('aria-label', 'Greek characters');
      const alpha = picker.getByRole('button', { name: 'Greek small letter alpha', exact: true });
      await alpha.hover();
      await expect(picker.locator('.SymbolPicker__name')).toHaveText('Greek small letter alpha');
      await expect(picker.locator('.SymbolPicker__code')).toHaveText('U+03B1');
      await shot('special-characters-popover', 'viewport');
      await alpha.click();
      await expect(picker).toHaveCount(0);
      await expect(writing).toBeFocused();
      await expect.poll(async () => plain(await readRuns(stored(page)))).toBe('aαb');
      // Typing goes on at the caret after the glyph: focus and selection came back to the box.
      await page.keyboard.type('!');
      await expect.poll(async () => plain(await readRuns(stored(page)))).toBe('aα!b');
    });
    await checkRequirement('DEC-62', async () => {
      // By keyboard: open with the chord, move in the grid, choose with Enter.
      await page.keyboard.press('Control+Shift+Slash');
      await expect(picker).toBeVisible();
      const first = picker.locator('.SymbolPicker__glyph').first();
      await expect(first).toBeFocused();
      await first.hover();
      await page.keyboard.press('ArrowRight');
      const registered = picker.getByRole('button', { name: 'Registered sign' });
      await expect(registered).toBeFocused();
      // A stationary pointer can re-enter after the grid lays out or scrolls in WebKit.
      await first.dispatchEvent('mouseenter');
      await expect(picker.locator('.SymbolPicker__name')).toHaveText('Registered sign');
      await expect(picker.getByRole('status')).toContainText('U+00AE');
      await expect(registered).toHaveAccessibleDescription('U+00AE');
      await page.keyboard.press('Control+End');
      const last = picker.getByRole('button', { name: 'Interrobang' });
      await expect(last).toBeFocused();
      await expect(last).toBeInViewport();
      // Let the pointer event generated by scrolling reach the grid before reading the footer.
      await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
      await expect(picker.getByRole('status')).toContainText('U+203D');
      await page.mouse.move(0, 0);
      await expect(picker.getByRole('status')).toContainText('Interrobang');
      await page.keyboard.press('Enter');
      await expect(writing).toBeFocused();
      await expect.poll(async () => plain(await readRuns(stored(page)))).toBe('aα!‽b');
      // Escape closes without inserting; a click elsewhere closes too.
      await page.keyboard.press('Control+Shift+Slash');
      await page.keyboard.press('Escape');
      await expect(picker).toHaveCount(0);
      await expect(writing).toBeFocused();
      await tool(page, 'symbols').click();
      await page.locator('.Lab__title').click();
      await expect(picker).toHaveCount(0);
      expect(plain(await readRuns(stored(page)))).toBe('aα!‽b');
    });
  });

  test('a formatted response round-trips through snapshot and restore and renders read-only', { tag: ['@DEC-58', '@UI-FRQ-03'] }, async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const writing = box(page);
    await writing.click();
    await page.keyboard.type('Rule 7 ');
    await page.keyboard.press('Control+b');
    await page.keyboard.type('denies');
    await page.keyboard.press('Control+i');
    await page.keyboard.type(' inbound');
    await page.keyboard.press('Control+b');
    await page.keyboard.press('Control+i');
    await page.keyboard.press('Control+u');
    await page.keyboard.type(' SSH');
    await page.keyboard.press('Control+u');
    await page.keyboard.press('Enter');
    await tool(page, 'indent').click();
    await page.keyboard.type('2');
    await page.keyboard.press('Control+Shift+Equal');
    await page.keyboard.type('16');
    await page.keyboard.press('Control+Shift+Equal');
    await page.keyboard.type(' ports; H');
    await page.keyboard.press('Control+Shift+Minus');
    await page.keyboard.type('2');
    await page.keyboard.press('Control+Shift+Minus');
    await page.keyboard.type('O');
    await page.keyboard.press('Enter');
    await tool(page, 'indent').click();
    // Tab moves focus on (DEC-56), so a tab character arrives as inserted text, as from an input method.
    await page.keyboard.insertText('\tchmod 640 /etc/shadow');
    const expected: Paragraph[] = [
      { indent: 0, runs: [{ text: 'Rule 7 ', marks: [] }, { text: 'denies', marks: ['bold'] }, { text: ' inbound', marks: ['bold', 'italic'] }, { text: ' SSH', marks: ['underline'] }] },
      { indent: 1, runs: [{ text: '2', marks: [] }, { text: '16', marks: ['superscript'] }, { text: ' ports; H', marks: [] }, { text: '2', marks: ['subscript'] }, { text: 'O', marks: [] }] },
      { indent: 2, runs: [{ text: '\tchmod 640 /etc/shadow', marks: [] }] }
    ];
    await checkRequirement('DEC-58', async () => {
      await expect.poll(() => readRuns(stored(page))).toEqual(expected);
      await waitSaved(page);
      expect((await storedRecord(page)).attempt.responses.A.paragraphs).toEqual(expected);
    });
    await shot('formatted-response', page.locator('#part-A'));
    await shot('formatted-response-read-only', page.locator('.Lab__stored'));
    await page.reload();
    await expect(box(page)).toBeVisible();
    await checkRequirement('UI-FRQ-03', async () => {
      expect(await readRuns(box(page)), 'the editor reopens the stored response').toEqual(expected);
      expect(await readRuns(stored(page)), 'the read-only view draws it').toEqual(expected);
      await expect(stored(page)).not.toHaveAttribute('contenteditable', /.*/);
      expect(await stored(page).evaluate(element => element.querySelectorAll('[contenteditable], input, textarea').length)).toBe(0);
    });
  });

  test('a failing write shows the failure notice until the next successful write', { tag: ['@DEC-58', '@UI-FRQ-06'] }, async ({ page, appUrl, shot }) => {
    // Seeded storage failure, test side only: attempt writes throw a quota error while the flag is set.
    await page.addInitScript(() => {
      const original = Storage.prototype.setItem;
      Storage.prototype.setItem = function setItem(key: string, value: string) {
        if ((window as unknown as { __apcyFailWrites?: boolean }).__apcyFailWrites && key.startsWith('apcy:v1:attempt:'))
          throw new DOMException('Seeded failure', 'QuotaExceededError');
        return original.call(this, key, value);
      };
    });
    await openLab(page, appUrl);
    const writing = box(page);
    await writing.click();
    await page.keyboard.type('first');
    await waitSaved(page);
    await expect(caption(page)).toHaveText(text.saveCaption);
    await checkRequirement('DEC-58', async () => {
      await page.evaluate(() => { (window as unknown as { __apcyFailWrites: boolean }).__apcyFailWrites = true; });
      await page.keyboard.type(' second');
      await expect(page.locator('#lab-save-status')).toHaveText('failed');
      await expect(caption(page)).toHaveText(text.saveFailed);
      await expect(caption(page)).toHaveAttribute('data-state', 'failed');
      await expect(caption(page, 'B')).toHaveText(text.saveFailed);
      await expect(caption(page)).toHaveCSS('color', 'rgb(171, 35, 53)');
      // Nothing typed is lost: the engine holds it and the box keeps it.
      expect(plain(await readRuns(stored(page)))).toBe('first second');
      expect(plain((await storedRecord(page)).attempt.responses.A.paragraphs)).toBe('first');
    });
    await shot('caption-save-failed', page.locator('#part-A'));
    await checkRequirement('UI-FRQ-06', async () => {
      await page.evaluate(() => { (window as unknown as { __apcyFailWrites: boolean }).__apcyFailWrites = false; });
      await page.keyboard.type(' third');
      await waitSaved(page);
      await expect(caption(page)).toHaveText(text.saveCaption);
      await expect(caption(page)).toHaveAttribute('data-state', 'ok');
      expect(plain((await storedRecord(page)).attempt.responses.A.paragraphs)).toBe('first second third');
    });
    await shot('caption-save-recovered', page.locator('#part-A'));
  });

  test('a stored attempt missing its phase cannot prevent startup', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await waitSaved(page);
    const key = await page.evaluate(() => Object.keys(localStorage).find(key => key.startsWith('apcy:v1:attempt:'))!);
    // Corrupt just the phase, after the old page's lifecycle flush and before the lab reads storage.
    await page.addInitScript(key => {
      const record = JSON.parse(localStorage.getItem(key)!);
      delete record.snapshot.phase;
      localStorage.setItem(key, JSON.stringify(record));
    }, key);
    await page.reload();
    await expect(box(page)).toBeEditable();
    await expect(page.locator('#lab-phase')).toHaveText('question');
    await waitSaved(page);
    expect(await page.evaluate(key => JSON.parse(localStorage.getItem(key)!).snapshot, key)).not.toHaveProperty('phase');
    expect(await page.evaluate(() => Object.keys(localStorage).filter(key => key.startsWith('apcy:v1:attempt:')))).toHaveLength(2);
  });

  test('another window takes ownership, locks both boxes and leaves keyboard Copy available',
    { tag: ['@DEC-58', '@UI-KEY-21'] }, async ({ page, appUrl, context, shot }) => {
      await openLab(page, appUrl);
      await box(page).click();
      await page.keyboard.type('original');
      await waitSaved(page);
      const owner = await context.newPage();
      await openLab(owner, appUrl);
      await expect(box(owner)).toHaveText('original');
      await checkRequirement('DEC-58', async () => {
        await expect(page.locator('#lab-save-status')).toHaveText('superseded');
        for (const part of ['A', 'B']) {
          await expect(caption(page, part)).toHaveText(text.saveSuperseded);
          await expect(caption(page, part)).toHaveAttribute('data-state', 'superseded');
          await expect(box(page, part)).toHaveAttribute('contenteditable', 'false');
          await expect(tool(page, 'paste', part)).toHaveAttribute('aria-disabled', 'true');
        }
        await box(owner).click();
        await owner.keyboard.press('End');
        await owner.keyboard.type(' updated');
        await waitSaved(owner);
        await scriptedPaste(box(page), { 'text/plain': 'stale' });
        await expect(stored(page)).toHaveText('original');
        expect(plain((await storedRecord(page)).attempt.responses.A.paragraphs)).toBe('original updated');
      });
      await page.bringToFront();
      await shot('caption-superseded', page.locator('#part-A'));
      await checkRequirement('UI-KEY-21', async () => {
        await tool(page, 'bold').focus();
        await page.keyboard.press('Tab');
        await expect(box(page)).toBeFocused();
        await page.keyboard.press('Control+a');
        expect(await page.evaluate(() => getSelection()?.getRangeAt(0).toString())).toBe('original');
        await expect(tool(page, 'copy')).not.toHaveAttribute('aria-disabled', 'true');
        await page.evaluate(() => {
          const copied: string[] = [];
          document.addEventListener('copy', event => {
            copied.push(event.clipboardData!.getData('text/plain'));
            document.body.dataset.copied = JSON.stringify(copied);
          });
        });
        await page.keyboard.press('Control+c');
        await expect(page.locator('body')).toHaveAttribute('data-copied', '["original"]');
        await page.keyboard.press('Control+x');
        await expect(box(page)).toHaveText('original');
        await page.keyboard.press('Alt+F10');
        await expect(tool(page, 'bold')).toBeFocused();
        await page.keyboard.press('Escape');
        await expect(box(page)).toBeFocused();
      });
      await owner.close();
    });

  for (const source of ['DOM mutation', 'keyboard input']) {
    test(`pagehide saves a pending ${source} one millisecond before expiry`,
      { tag: ['@DEC-58', '@UI-FRQ-19'] }, async ({ page, appUrl }) => {
        await page.clock.install({ time: new Date('2026-12-17T09:00:00Z') });
        await openLab(page, appUrl);
        const writing = box(page);
        await writing.click();
        await page.keyboard.type('kept');
        const { deadline } = (await storedRecord(page)).attempt.sections.II.timer;
        await page.clock.pauseAt(deadline - 1);
        await writing.evaluate((element, source) => {
          const hide = () => {
            window.dispatchEvent(new Event('pagehide'));
            const key = Object.keys(localStorage).find(key => key.startsWith('apcy:v1:attempt:'))!;
            const snapshot = JSON.parse(localStorage.getItem(key)!).snapshot;
            element.setAttribute('data-at-hide', snapshot.attempt.responses.A.paragraphs[0].runs[0].text);
          };
          if (source === 'DOM mutation') {
            element.querySelector('p')!.firstChild!.textContent += '한';
            hide();
          } else element.addEventListener('input', hide, { once: true });
        }, source);
        if (source === 'keyboard input') await page.keyboard.press('z');
        const expected = source === 'DOM mutation' ? 'kept한' : 'keptz';
        await checkRequirement('UI-FRQ-19', async () => {
          await page.clock.runFor(251);
          await expect(page.locator('#lab-phase')).toHaveText('finished');
          expect(await writing.getAttribute('data-at-hide')).toBe(expected);
          await expect(writing).toHaveText(expected);
          await expect(stored(page)).toHaveText(expected);
          expect(plain((await storedRecord(page)).attempt.responses.A.paragraphs)).toBe(expected);
        });
      });
  }

  test('at time-up pending input is kept and the box becomes read-only', { tag: ['@DEC-58', '@UI-FRQ-19'] }, async ({ page, appUrl, shot }) => {
    await page.clock.install({ time: new Date('2026-12-17T09:00:00Z') });
    await openLab(page, appUrl);
    await waitSaved(page);
    const { deadline } = (await storedRecord(page)).attempt.sections.II.timer;
    const writing = box(page);
    await writing.click();
    await page.keyboard.type('early ');
    // The last second of Section II: the clock reads 0:01 and keystrokes still reach the engine.
    await page.clock.pauseAt(deadline - 1000);
    await page.clock.runFor(250);
    await expect(page.locator('#lab-time-left')).toHaveText('0:01');
    await page.keyboard.type('until the last second');
    await page.keyboard.press('Control+b');
    await page.keyboard.type('!');
    await checkRequirement('UI-FRQ-19', async () => {
      await page.clock.runFor(1250);
      await expect(page.locator('#lab-phase')).toHaveText('finished');
      await expect(writing).toHaveAttribute('contenteditable', 'false');
      await expect(writing).toHaveAttribute('aria-readonly', 'true');
      const kept = [{ indent: 0, runs: [{ text: 'early until the last second', marks: [] }, { text: '!', marks: ['bold'] }] }];
      expect(await readRuns(stored(page))).toEqual(kept);
      const record = await storedRecord(page);
      expect(record.phase.kind).toBe('finished');
      expect(record.attempt.responses.A.paragraphs).toEqual(kept);
      // After the deadline nothing changes the response, by keyboard, toolbar or paste.
      await writing.click();
      await page.keyboard.type('late');
      await page.keyboard.press('Control+z');
      await expect(tool(page, 'bold')).toHaveAttribute('aria-disabled', 'true');
      await expect(tool(page, 'symbols')).toHaveAttribute('aria-disabled', 'true');
      await scriptedPaste(writing, { 'text/plain': 'late paste' });
      expect(await readRuns(writing)).toEqual(kept);
      expect(await readRuns(stored(page))).toEqual(kept);
      await expect(caption(page)).toHaveText(text.editorReadOnly);
    });
    await shot('time-up-read-only', page.locator('#part-A'));
  });

  test('input past the 20,000-character limit is refused with a notice', { tag: ['@DEC-56'] }, async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const writing = box(page);
    await writing.click();
    await checkRequirement('DEC-56', async () => {
      await scriptedPaste(writing, { 'text/plain': 'x'.repeat(19_999) });
      await expect.poll(async () => plain(await readRuns(stored(page))).length).toBe(19_999);
      await page.keyboard.type('y');
      const limit = t('editorLimit', { limit: '20,000' });
      await writing.evaluate(element => element.addEventListener('keyup', () => {
        element.setAttribute('data-notice-at-keyup', document.querySelector('#part-A-notice')!.textContent!);
      }));
      for (const key of ['w', 'q', 'Enter']) {
        await page.keyboard.press(key);
        expect(await writing.getAttribute('data-notice-at-keyup')).toBe(limit);
        await expect(page.locator('#part-A-notice')).toHaveText(limit);
        expect(plain(await readRuns(stored(page))).length).toBe(20_000);
        expect(await readRuns(writing)).toEqual(await readRuns(stored(page)));
      }
      await page.keyboard.press('Backspace');
      await expect(page.locator('#part-A-notice')).toBeEmpty();
      await scriptedPaste(writing, { 'text/plain': 'zz' });
      await expect(page.locator('#part-A-notice')).toHaveText(limit);
      expect(plain(await readRuns(stored(page))).length).toBe(19_999);
    });
  });

  test('the native context menu stays available inside the box', async ({ page, appUrl }) => {
    // ADR 0002 section 3: the shell suppresses the webview menu everywhere else; inside the box it is the editing menu.
    await openLab(page, appUrl);
    const writing = box(page);
    await expect(writing).toHaveAttribute('data-native-context-menu', 'true');
    const prevented = await writing.evaluate(element => {
      const event = new MouseEvent('contextmenu', { bubbles: true, cancelable: true });
      element.dispatchEvent(event);
      return event.defaultPrevented;
    });
    expect(prevented).toBe(false);
  });
});
