import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, dispatchKeyByCode, pressCode } from './harness.ts';
import { chordName, modifiersOf, reportPlatform } from './support/keys.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { KEY_ACTIONS, KEY_ROWS, TAKEN_CHORDS, type KeyAction, type KeyActionId, type KeyChord } from '../src/shell/hooks/keymap.generated.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The keyboard shortcuts of #87 in the built app: every binding of the generated keymap, pressed on both platform
 * styles (the page reports a Windows or a Mac machine), and its Control + comma fallback (DEC-64), each asserting what
 * the action did; region cycling (UI-KEY-02, UI-FOCUS-03); the modal and typing-field guards; one unmapped chord left
 * to the browser; and More → Shortcuts drawn from the same keymap with the chords a system may keep (ADR 0002).
 */
const VIEW = { width: 1366, height: 768 } as const;
const PACK = questionPackage();
const TOTAL = PACK.section1.questions.length;
const ID = 'e2e-keys';
const STYLES = [
  { name: 'windows', report: 'Win32', column: 'standard' },
  { name: 'mac', report: 'MacIntel', column: 'mac' },
] as const;
type Style = (typeof STYLES)[number];
const SHELL = KEY_ACTIONS.filter(action => action.owner === 'shell');
test.use({ deviceScaleFactor: 1 });

const ui = (page: Page) => ({
  content: page.locator('.ExamFrame__content'),
  header: page.locator('.ExamFrame__header'),
  footer: page.locator('.ExamFrame__footer'),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  navigator: page.locator('.Navigator'),
  directions: page.locator('.DirectionsPanel'),
  hiddenTimer: page.locator('.Timer__hidden'),
  digits: page.locator('.Timer__digits'),
  mark: page.locator('.QuestionBar__mark button'),
  eliminator: page.locator('.QuestionBar__eliminator button'),
  choice: (letter: string) => page.locator(`.Choice[data-option="${letter}"]`),
  sheet: page.locator('.AnnotationSheet'),
  note: page.locator('.AnnotationSheet__notes'),
  reader: page.locator('.LineReader'),
  shortcuts: page.getByRole('dialog', { name: text.shortcutsTitle }),
  help: page.getByRole('dialog', { name: text.helpTitle }),
  more: page.locator('.ExamFrame__tool--more .ToolButton'),
  annotate: page.locator('.ExamFrame__tool--annotate button'),
});
type Ui = ReturnType<typeof ui>;

async function open(page: Page, appUrl: string, style: Style, sitting: SittingOptions = {}) {
  await reportPlatform(page, style.report);
  await page.setViewportSize(VIEW);
  await seedSitting(page, sittingRecord({ id: ID, index: 2, ...sitting }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return ui(page);
}

const press = (page: Page, chord: KeyChord) => pressCode(page, chord.code, modifiersOf(chord));
const fallback = async (page: Page, action: KeyAction) => {
  await pressCode(page, 'Comma', ['Control']);
  await pressCode(page, action.fallback!);
};
const positionOf = async (u: Ui) => Number(/Question (\d+) of/.exec(await u.position.innerText())?.[1]);
const focusedRegion = (page: Page) => page.evaluate(() => document.activeElement?.closest('[data-region]')?.getAttribute('data-region') ?? null);

test('AltGraph and held shortcut letters cannot change a note or answer', { tag: ['@DEC-64'] }, async ({ page, appUrl }) => {
  const u = await open(page, appUrl, STYLES[0]);
  await u.content.focus();
  await selectStem(page);
  await page.keyboard.down('Control');
  await page.keyboard.down('KeyH');
  await page.keyboard.up('Control');
  await expect(u.note).toBeFocused();
  await page.keyboard.down('KeyH');
  await page.keyboard.up('KeyH');
  await page.keyboard.type('draft');
  await checkRequirement('DEC-64', async () => {
    for (const [code, key] of [['Digit1', 'Dead'], ['KeyT', 'Unidentified'], ['KeyH', 'h']]) {
      const ignored = await u.note.evaluate((element, [code, key]) => {
        const event = new KeyboardEvent('keydown', { code, key, ctrlKey: true, altKey: true,
          modifierAltGraph: true, bubbles: true, cancelable: true });
        return event.getModifierState('AltGraph') && element.dispatchEvent(event);
      }, [code, key]);
      expect(ignored).toBe(true);
    }
    await expect(u.note).toHaveValue('draft');
    await expect(u.choice('A')).not.toHaveClass(/Choice--eliminated/);
    await expect(u.hiddenTimer).toHaveCount(0);
  });
});

test('shortcut dismissal returns to a persistent button after focus moves', { tag: ['@DEC-43', '@DEC-17'] }, async ({ page, appUrl }) => {
  const u = await open(page, appUrl, STYLES[0]);
  await checkRequirement('DEC-43', async () => {
    await page.keyboard.press('Control+Alt+g');
    await expect(u.navigator).toBeVisible();
    await page.keyboard.press('F6');
    await page.keyboard.press('Control+Alt+g');
    await expect(u.navigator).toHaveCount(0);
    await expect(u.position).toBeFocused();
  });
  await checkRequirement('DEC-17', async () => {
    for (const button of [u.more, u.position]) {
      await button.press('Enter');
      await expect(button === u.more ? page.locator('.MoreMenu') : u.navigator).toBeVisible();
      await page.keyboard.press('F1');
      await expect(u.shortcuts).toBeVisible();
      await page.keyboard.press('Escape');
      await expect(button).toBeFocused();
    }
  });
});

/** Selects the first characters of the open question's stem, as a student's drag would. */
async function selectStem(page: Page) {
  await page.evaluate(() => {
    const stem = document.querySelector('.QuestionPane__stem')!;
    const walker = document.createTreeWalker(stem, NodeFilter.SHOW_TEXT, { acceptNode: node => (node.textContent!.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP) });
    const node = walker.nextNode() as Text;
    document.getSelection()!.setBaseAndExtent(node, 0, node, Math.min(8, node.data.length));
  });
}

/**
 * What each shell action must do, given a way to fire it. Each check leaves the screen as it found it where the action
 * toggles, so the same check runs for every chord and then for the fallback.
 */
type Check = (page: Page, u: Ui, fire: () => Promise<void>) => Promise<void>;
const toggles = (locator: (u: Ui) => Locator, attribute: string): Check => async (_, u, fire) => {
  await expect(locator(u)).toHaveAttribute(attribute, 'false');
  await fire();
  await expect(locator(u)).toHaveAttribute(attribute, 'true');
  await fire();
  await expect(locator(u)).toHaveAttribute(attribute, 'false');
};
const strikes = (letter: string): Check => async (_, u, fire) => {
  await fire();
  await expect(u.choice(letter)).toHaveClass(/Choice--eliminated/);
  // DEC-36: the shortcut turned the eliminator on before it struck the choice.
  await expect(u.eliminator).toHaveAttribute('aria-pressed', 'true');
  await fire();
  await expect(u.choice(letter)).not.toHaveClass(/Choice--eliminated/);
};
const CHECKS: Record<Exclude<KeyActionId, 'zoomIn' | 'zoomOut' | 'zoomReset' | 'bold' | 'italic' | 'underline' | 'superscript' | 'subscript' | 'undo' | 'redo' | 'symbols' | 'toolbar' | 'cut' | 'copy' | 'paste'>, Check> = {
  back: async (_, u, fire) => {
    const before = await positionOf(u);
    await fire();
    await expect(u.position).toHaveText(`Question ${before - 1} of ${TOTAL}`);
  },
  next: async (_, u, fire) => {
    const before = await positionOf(u);
    await fire();
    await expect(u.position).toHaveText(`Question ${before + 1} of ${TOTAL}`);
  },
  regionNext: async (page, u, fire) => {
    await u.content.focus();
    await fire();
    expect(await focusedRegion(page)).toBe('footer');
    await fire();
    expect(await focusedRegion(page)).toBe('header');
    await fire();
    await expect(u.content).toBeFocused();
  },
  regionPrevious: async (page, u, fire) => {
    await u.content.focus();
    await fire();
    expect(await focusedRegion(page)).toBe('header');
    await fire();
    expect(await focusedRegion(page)).toBe('footer');
    await fire();
    await expect(u.content).toBeFocused();
  },
  questionMenu: async (_, u, fire) => {
    await fire();
    await expect(u.navigator).toBeVisible();
    await fire();
    await expect(u.navigator).toHaveCount(0);
    await expect(u.position, 'focus returns to the pill').toBeFocused();
  },
  directions: async (_, u, fire) => {
    await fire();
    await expect(u.directions).toBeVisible();
    await fire();
    await expect(u.directions).toHaveCount(0);
  },
  timer: async (_, u, fire) => {
    await fire();
    await expect(u.hiddenTimer).toBeVisible();
    await fire();
    await expect(u.digits).toBeVisible();
  },
  mark: toggles(u => u.mark, 'aria-pressed'),
  annotate: async (page, u, fire) => {
    await u.content.focus();
    await selectStem(page);
    await fire();
    await expect(u.sheet).toBeVisible();
    await expect(u.note).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(u.sheet).toHaveCount(0);
  },
  eliminator: toggles(u => u.eliminator, 'aria-pressed'),
  eliminateA: strikes('A'), eliminateB: strikes('B'), eliminateC: strikes('C'), eliminateD: strikes('D'),
  selectA: toggles(u => u.choice('A'), 'aria-checked'), selectB: toggles(u => u.choice('B'), 'aria-checked'),
  selectC: toggles(u => u.choice('C'), 'aria-checked'), selectD: toggles(u => u.choice('D'), 'aria-checked'),
  lineReader: async (_, u, fire) => {
    await fire();
    await expect(u.reader).toBeVisible();
    await fire();
    await expect(u.reader).toHaveCount(0);
  },
  shortcuts: async (_, u, fire) => {
    await u.content.focus();
    await fire();
    await expect(u.shortcuts).toBeVisible();
    // DEC-17: the same shortcut closes the view and focus returns to where it was.
    await fire();
    await expect(u.shortcuts).toHaveCount(0);
    await expect(u.content).toBeFocused();
  },
  help: async (_, u, fire) => {
    await u.content.focus();
    await fire();
    await expect(u.help).toBeVisible();
    await fire();
    await expect(u.help).toHaveCount(0);
    await expect(u.content).toBeFocused();
  },
};

test.describe('every shortcut on both platform styles (#87)', () => {
  test('the table covers every shell action of the keymap', () => {
    expect(Object.keys(CHECKS).sort()).toEqual(SHELL.map(action => action.id).sort());
  });

  for (const style of STYLES) {
    for (const action of SHELL) {
      const chords = action[style.column];
      test(`${style.name}: ${action.id} by ${chords.map(chordName).join(' and ')} and by its fallback`, {
        tag: [`@${action.requirement}`, '@DEC-64', '@UI-KEY-19'],
      }, async ({ page, appUrl }) => {
        // Back needs somewhere to go and Next somewhere after; the others start on question 3.
        const u = await open(page, appUrl, style);
        const check = CHECKS[action.id as keyof typeof CHECKS];
        await checkRequirement(action.requirement, async () => {
          for (const chord of chords) await check(page, u, () => press(page, chord));
        });
        await checkRequirement('DEC-64', async () => {
          await check(page, u, () => fallback(page, action));
        });
      });
    }
  }
});

test.describe('focus regions (UI-KEY-02, UI-FOCUS-03)', () => {
  test('F6 visits header, content and footer in order and back; the sheet stands in for the covered footer', {
    tag: ['@UI-KEY-02', '@UI-FOCUS-03', '@DEC-10', '@UI-ANN-17'],
  }, async ({ page, appUrl, shot }) => {
    const u = await open(page, appUrl, STYLES[0]);
    await checkRequirement('UI-FOCUS-03', async () => {
      const shown = new Set<string>();
      for (const [name, step] of [['header', 'F6'], ['content', 'F6'], ['footer', 'F6'], ['header', 'F6'], ['footer', 'Shift+F6'], ['content', 'Shift+F6'], ['header', 'Shift+F6']] as const) {
        await pressCode(page, 'F6', step === 'Shift+F6' ? ['Shift'] : []);
        expect(await focusedRegion(page), `${step} → ${name}`).toBe(name);
        if (!shown.has(name)) {
          shown.add(name);
          await shot(`region-${name}`, 'viewport');
        }
      }
      await expect(page.getByRole('button', { name: text.directions, exact: true }), 'the header starts at its first control').toBeFocused();
    });
    await checkRequirement('UI-KEY-02', async () => {
      // The annotation sheet covers the footer (UI-ANN-17): it takes the footer's turn.
      await u.content.focus();
      await selectStem(page);
      await u.annotate.click();
      await expect(u.sheet).toBeVisible();
      await pressCode(page, 'F6');
      expect(await focusedRegion(page)).toBe('header');
      await pressCode(page, 'F6');
      expect(await focusedRegion(page)).toBe('content');
      await pressCode(page, 'F6');
      expect(await focusedRegion(page)).toBe('sheet');
      await shot('region-sheet', 'viewport');
      await page.keyboard.press('Escape');
      // The directions panel dims the content and footer: only the header is left to visit.
      await pressCode(page, 'KeyD', ['Control', 'Alt', 'Shift']);
      await expect(u.directions).toBeVisible();
      await pressCode(page, 'F6');
      expect(await focusedRegion(page)).toBe('header');
      await pressCode(page, 'F6', ['Shift']);
      expect(await focusedRegion(page)).toBe('header');
    });
  });

  test('Shift+F6 and Shift+Tab reported as Unidentified are matched by physical key (ADR 0002 section 5)', {
    tag: ['@UI-KEY-02', '@UI-MORE-11', '@DEC-17'],
  }, async ({ page, appUrl }) => {
    const u = await open(page, appUrl, STYLES[0]);
    await checkRequirement('UI-KEY-02', async () => {
      await u.content.focus();
      await dispatchKeyByCode(u.content, 'F6', { modifiers: ['Shift'] });
      expect(await focusedRegion(page)).toBe('header');
    });
    await checkRequirement('DEC-17', async () => {
      await pressCode(page, 'F1');
      await expect(u.shortcuts).toBeVisible();
      const controls = u.shortcuts.locator('button, [tabindex="0"]');
      await controls.first().focus();
      await dispatchKeyByCode(controls.first(), 'Tab', { modifiers: ['Shift'] });
      await expect(controls.last(), 'Shift+Tab with key Unidentified wraps to the last control').toBeFocused();
      await dispatchKeyByCode(controls.last(), 'Tab');
      await expect(controls.first(), 'and Tab wraps back').toBeFocused();
    });
  });
});

test.describe('guards (DEC-64, DEC-17)', () => {
  for (const style of STYLES) {
    test(`${style.name}: nothing acts behind a modal dialog except the shortcut that dialog owns`, {
      tag: ['@DEC-64', '@DEC-17', '@UI-KEY-13', '@UI-MORE-11'],
    }, async ({ page, appUrl, shot }) => {
      const u = await open(page, appUrl, style);
      await u.more.click();
      await page.getByRole('menuitem', { name: text.moreExit, exact: true }).click();
      const exit = page.getByRole('dialog', { name: text.exitTitle });
      await expect(exit).toBeVisible();
      const before = { position: await u.position.innerText(), saved: JSON.stringify((await storedRecord(page, ID))?.attempt) };
      await checkRequirement('DEC-64', async () => {
        for (const action of SHELL) for (const chord of action[style.column]) await press(page, chord);
        for (const action of SHELL) await fallback(page, action);
        await expect(exit).toBeVisible();
        await expect(u.navigator).toHaveCount(0);
        await expect(u.directions).toHaveCount(0);
        await expect(u.reader).toHaveCount(0);
        await expect(u.shortcuts).toHaveCount(0);
        await expect(u.digits).toBeVisible();
        expect(await u.position.innerText()).toBe(before.position);
        expect(JSON.stringify((await storedRecord(page, ID))?.attempt), 'nothing behind the dialog changed').toBe(before.saved);
      });
      await shot(`modal-guard-${style.name}`, 'viewport');
      await page.keyboard.press('Escape');
      await expect(exit).toHaveCount(0);
      await checkRequirement('DEC-17', async () => {
        await u.content.focus();
        await pressCode(page, 'F1');
        await expect(u.shortcuts).toBeVisible();
        await press(page, SHELL.find(action => action.id === 'timer')![style.column][0]);
        await expect(u.digits, 'the timer behind Shortcuts did not change').toBeVisible();
        await pressCode(page, 'F1');
        await expect(u.shortcuts).toHaveCount(0);
        await expect(u.content).toBeFocused();
      });
    });
  }

  test('a mapped chord prevents its default and an unmapped one keeps it', {
    tag: ['@DEC-64', '@UI-KEY-19'],
  }, async ({ page, appUrl }) => {
    const u = await open(page, appUrl, STYLES[0]);
    await page.evaluate(() => {
      const seen: [string, boolean][] = [];
      (window as { seen?: typeof seen }).seen = seen;
      window.addEventListener('keydown', event => { seen.push([event.code, event.defaultPrevented]); }, true);
    });
    const seen = () => page.evaluate(() => (window as { seen?: [string, boolean][] }).seen!.filter(([code]) => !/^(Control|Alt|Shift|Meta)/.test(code)));
    await checkRequirement('UI-KEY-19', async () => {
      await u.content.focus();
      await pressCode(page, 'KeyQ', ['Control', 'Alt']);
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      expect(await seen()).toEqual([['KeyQ', false], ['KeyT', true]]);
      // A browser default kept: Ctrl+A selects the page's text.
      await pressCode(page, 'KeyA', ['Control']);
      expect(await page.evaluate(() => document.getSelection()!.toString().length)).toBeGreaterThan(0);
    });
  });

  for (const style of STYLES) {
    test(`${style.name}: in the annotation note, letter and single-key shortcuts do not fire and the text is unchanged`, {
      tag: ['@DEC-64', '@UI-KEY-07', '@UI-KEY-11', '@DEC-24'],
    }, async ({ page, appUrl }) => {
      const u = await open(page, appUrl, style);
      await u.content.focus();
      await selectStem(page);
      await u.annotate.click();
      await expect(u.note).toBeFocused();
      await page.keyboard.type('note');
      const state = async () => ({
        note: await u.note.inputValue(), sheet: await u.sheet.count(), reader: await u.reader.count(),
        mark: await u.mark.getAttribute('aria-pressed'), choices: await page.locator('.Choice[aria-checked="true"]').count(),
        position: await u.position.innerText(), hidden: await u.hiddenTimer.count(),
      });
      const start = await state();
      await checkRequirement('DEC-64', async () => {
        // The timer and focus cycling remain available. The sheet disables navigation.
        const letters = SHELL.filter(action => !['timer', 'regionNext', 'regionPrevious'].includes(action.id))
          .flatMap(action => action[style.column].map(chord => ({ action, chord })));
        expect(letters.length).toBeGreaterThan(0);
        for (const { action, chord } of letters) {
          await press(page, chord);
          expect(await state(), `${action.id} ${chordName(chord)}`).toEqual(start);
          await expect(u.note).toBeFocused();
        }
        // Each fallback key pressed alone is typing: the character goes into the note and nothing else happens.
        let typed = start.note;
        for (const action of SHELL) {
          await pressCode(page, action.fallback!);
          typed += await page.evaluate(() => (document.activeElement as HTMLTextAreaElement).value.slice(-1));
          expect(await state(), `${action.fallback} alone`).toEqual({ ...start, note: typed });
        }
        expect(typed).toHaveLength(start.note.length + SHELL.length);
      });
      await checkRequirement('DEC-24', async () => {
        // A chord that cannot type still reaches the app from the field, which keeps focus and text.
        const before = await u.note.inputValue();
        await press(page, SHELL.find(action => action.id === 'timer')![style.column][0]);
        await expect(u.hiddenTimer).toBeVisible();
        await expect(u.note).toBeFocused();
        expect(await u.note.inputValue()).toBe(before);
      });
    });
  }
});

test.describe('the response editor lab (DEC-64, UI-KEY-14 to UI-KEY-18)', () => {
  for (const style of STYLES) {
    test(`${style.name}: a response box keeps its typing keys, passes safe chords to the app, and takes its own fallbacks`, {
      tag: ['@DEC-64', '@UI-KEY-19', '@UI-KEY-14'],
    }, async ({ page, appUrl }) => {
      await reportPlatform(page, style.report);
      await page.setViewportSize({ width: 1280, height: 800 });
      await page.goto(new URL('gallery-editor.html', appUrl).href);
      const box = page.locator('#part-A .ResponseEditor__text');
      await expect(box).toBeVisible();
      const last = page.locator('#lab-shortcut');
      await box.click();
      await page.keyboard.type('abc');
      const value = () => box.innerText();
      await checkRequirement('DEC-64', async () => {
        for (const action of SHELL.filter(item => !['timer', 'regionNext', 'regionPrevious', 'back', 'next', 'questionMenu'].includes(item.id))) for (const chord of action[style.column]) {
          await press(page, chord);
          await expect(last, `${action.id} ${chordName(chord)}`).toHaveText(/none/);
          // On a Mac, Control+H may be the editor's own Delete Backward (native editing wins): the app never acts on it,
          // and whatever the box itself did is put back before the next chord.
          if (style.name === 'mac' && chord.code === 'KeyH' && chord.ctrl && !chord.meta && (await value()).trim() === 'ab') await page.keyboard.type('c');
          expect((await value()).trim(), `${action.id} ${chordName(chord)}`).toBe('abc');
        }
        await press(page, SHELL.find(action => action.id === 'timer')![style.column][0]);
        await expect(last).toHaveText('timer');
        await expect(box).toBeFocused();
        await fallback(page, SHELL.find(action => action.id === 'next')!);
        await expect(last).toHaveText('next');
        // The box's own sequence goes to the box, not the app: Control + comma, then R is Bold.
        await pressCode(page, 'Comma', ['Control']);
        await pressCode(page, 'KeyR');
        await expect(page.locator('#part-A [data-function="bold"]')).toHaveAttribute('aria-pressed', 'true');
        await expect(last).toHaveText('next');
        expect((await value()).trim()).toBe('abc');
        await expect(box).toBeFocused();
      });
    });
  }
});

test.describe('More → Shortcuts from the keymap (UI-MORE-07, DEC-64, ADR 0002 section 5)', () => {
  for (const style of STYLES) {
    test(`${style.name}: lists every row with its chords and fallback, and the chords a system may keep`, {
      tag: ['@UI-MORE-07', '@DEC-64', '@UI-KEY-19', '@UI-KEY-13'],
    }, async ({ page, appUrl, shot }) => {
      const u = await open(page, appUrl, style);
      await pressCode(page, 'F1');
      await expect(u.shortcuts).toBeVisible();
      await checkRequirement('UI-MORE-07', async () => {
        const rows = u.shortcuts.locator('tbody tr');
        await expect(rows).toHaveCount(KEY_ROWS.length);
        for (const [index, row] of KEY_ROWS.entries()) {
          const cells = rows.nth(index);
          await expect(cells).toHaveAttribute('data-requirement', row.requirement);
          await expect(cells.locator('th')).toHaveText(text[row.label]);
          await expect(cells.locator('td').first()).toHaveText(style.column === 'mac' ? row.mac : row.windows);
          await expect(cells.locator('td').last()).toHaveText(row.fallback ?? text.shortcutsNoFallback);
        }
      });
      await checkRequirement('UI-KEY-19', async () => {
        const taken = u.shortcuts.locator('.MoreShortcuts__taken li');
        await expect(taken).toHaveCount(TAKEN_CHORDS.length);
        await expect(u.shortcuts.locator('.MoreShortcuts__taken h3')).toHaveText(text.shortcutsTakenHeading);
        await expect(taken.nth(0)).toHaveText(t('osTakenLinuxTerminal', { chord: 'Ctrl+Alt+T', fallback: 'T' }));
        await expect(taken.nth(1)).toHaveText(t('osTakenLinuxClipboard', { chord: 'Ctrl+Alt+X', fallback: 'X' }));
        await expect(taken.nth(2)).toHaveText(t('osTakenWindowsAltGr', { chord: 'Ctrl+Alt' }));
        await expect(taken.nth(3)).toHaveText(t('osTakenMacF6', { chord: 'F6', fallback: `] ${text.shortcutsOr} [` }));
      });
      await shot(`shortcuts-list-${style.name}`, 'viewport');
      await u.shortcuts.locator('.Dialog__body').evaluate(body => { body.scrollTop = body.scrollHeight; });
      await shot(`shortcuts-list-${style.name}-kept-chords`, 'viewport');
    });
  }
});
