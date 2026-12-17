import type { Page } from '@playwright/test';
import type { KeyChord } from '../../src/shell/hooks/keymap.generated.ts';
import { platformOf, type Platform } from '../../src/shell/keys.ts';
import type { Modifier } from '../harness.ts';

/**
 * Key helpers for the browser tests of #87. The platform style is what the page reports, read exactly as the shell's
 * dispatcher reads it; `reportPlatform` makes a page report a Mac or a Windows machine before any app script runs, so
 * both columns of the shortcut table can be pressed in one browser.
 */
export async function pagePlatform(page: Page): Promise<Platform> {
  return platformOf(await page.evaluate(() => ({
    platform: navigator.platform,
    userAgentData: { platform: (navigator as Navigator & { userAgentData?: { platform?: string } }).userAgentData?.platform },
  })));
}

/** Makes the page report `platform` (`MacIntel` or `Win32`) through both `navigator.platform` and client hints. */
export async function reportPlatform(page: Page, platform: 'MacIntel' | 'Win32'): Promise<void> {
  await page.addInitScript(name => {
    Object.defineProperty(Navigator.prototype, 'platform', { configurable: true, get: () => name });
    const hints = (navigator as Navigator & { userAgentData?: object }).userAgentData;
    if (hints) {
      const label = name === 'MacIntel' ? 'macOS' : 'Windows';
      Object.defineProperty(Object.getPrototypeOf(hints), 'platform', { configurable: true, get: () => label });
    }
  }, platform);
}

/** The modifiers Playwright holds for a generated chord, in a fixed order. */
export function modifiersOf(chord: KeyChord): Modifier[] {
  const held: Modifier[] = [];
  if (chord.ctrl) held.push('Control');
  if (chord.alt) held.push('Alt');
  if (chord.shift) held.push('Shift');
  if (chord.meta) held.push('Meta');
  return held;
}

/** Auto-repeat once with the modifiers held, then again with only the command key still down. */
export async function holdShortcut(page: Page, code: string, modifiers: Modifier[] = ['Control']) {
  for (const modifier of modifiers) await page.keyboard.down(modifier);
  await page.keyboard.down(code);
  await page.keyboard.down(code);
  for (const modifier of [...modifiers].reverse()) await page.keyboard.up(modifier);
  await page.keyboard.down(code);
  await page.keyboard.up(code);
}

/** The chord as a person would read it, for test titles and messages. */
export const chordName = (chord: KeyChord): string => [...modifiersOf(chord), chord.code].join('+');
