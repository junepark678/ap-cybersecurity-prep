import { describe, expect, it } from 'vitest';
import { createTrainerNav } from './trainer-nav';

describe('the Trainer history', () => {
  it('goes back from a set to where it was opened, then to Start, then lets the system close the app', () => {
    const nav = createTrainerNav();
    nav.go('sheets');
    nav.go('skills');
    nav.go('set');
    expect(nav.back()).toBe(true);
    expect(nav.place()).toBe('skills');
    expect(nav.back()).toBe(true);
    expect(nav.place()).toBe('start');
    expect(nav.canGoBack()).toBe(false);
    expect(nav.back()).toBe(false);
  });

  it('goes back from Sync to Settings, or to Start when its notice opened it', () => {
    const nav = createTrainerNav();
    nav.go('settings');
    nav.go('sync');
    nav.back();
    expect(nav.place()).toBe('settings');
    nav.go('start');
    nav.go('sync');
    nav.back();
    expect(nav.place()).toBe('start');
  });

  it('goes back from a sheet to the page it was opened from, and from a trap to its question', () => {
    const nav = createTrainerNav();
    nav.go('skills');
    nav.go('sheet/bc-u3-chain');
    nav.go('set');
    nav.go('trap/bc-u3-chain/outer-only');
    expect([nav.back(), nav.place()]).toEqual([true, 'set']);
    expect([nav.back(), nav.place()]).toEqual([true, 'sheet/bc-u3-chain']);
    expect([nav.back(), nav.place()]).toEqual([true, 'skills']);
  });

  it('goes back from a focus session to the page before its beginning', () => {
    const nav = createTrainerNav();
    nav.go('sheets');
    nav.go('focus');
    expect([nav.back(), nav.place()]).toEqual([true, 'sheets']);
    nav.go('focus');
    nav.go('set');
    nav.go('summary/one');
    expect([nav.back(), nav.place()]).toEqual([true, 'sheets']);
  });

  it('goes back from a set to where the grid of skills was opened, and from the grid to a running question', () => {
    const nav = createTrainerNav();
    nav.go('skills');
    nav.go('choose');
    expect([nav.back(), nav.place()]).toEqual([true, 'skills']);
    nav.go('choose');
    nav.go('set');
    nav.go('choose');
    expect([nav.back(), nav.place()]).toEqual([true, 'set']);
    nav.go('summary/one');
    expect([nav.back(), nav.place()]).toEqual([true, 'skills']);
  });

  it('goes back page by page, and makes a set and its end one stop', () => {
    const nav = createTrainerNav();
    nav.go('skills');
    nav.go('skill/bc-u3-chain');
    nav.go('set');
    nav.go('summary/one');
    nav.go('answer/7');
    nav.back();
    expect(nav.place()).toBe('summary/one');
    // Another set from the end of the first.
    nav.go('set');
    nav.go('summary/two');
    nav.back();
    expect(nav.place()).toBe('skill/bc-u3-chain');
    nav.back();
    expect(nav.place()).toBe('skills');
    // A destination starts over.
    nav.go('skill/bc-u3-chain');
    nav.go('sheets');
    nav.back();
    expect(nav.place()).toBe('start');
  });

  it('leaves for Home once from Start, where there is a Home', () => {
    let left = 0;
    const nav = createTrainerNav(() => { left += 1; });
    nav.go('settings');
    nav.go('start');
    expect(nav.canGoBack()).toBe(true);
    expect(nav.back()).toBe(true);
    expect(nav.back()).toBe(false);
    expect(left).toBe(1);
  });

  it('tells its listeners about a change of place only', () => {
    const nav = createTrainerNav();
    const seen: string[] = [];
    const stop = nav.subscribe(() => seen.push(nav.place()));
    nav.go('start');
    nav.go('skills');
    nav.go('skills');
    stop();
    nav.back();
    expect(seen).toEqual(['skills']);
  });

  it('asks whoever guards the place before each step back, until the guard is taken away', () => {
    const nav = createTrainerNav();
    nav.go('set');
    let asked = 0;
    const stop = nav.intercept(() => { asked += 1; return asked < 3; });
    expect([nav.back(), nav.back()]).toEqual([true, true]);
    expect(nav.place()).toBe('set');
    expect(nav.back(), 'the guard lets it pass').toBe(true);
    expect(nav.place()).toBe('start');

    nav.go('set');
    stop();
    nav.back();
    expect([asked, nav.place()]).toEqual([3, 'start']);
  });
});
