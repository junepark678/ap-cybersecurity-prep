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
});
