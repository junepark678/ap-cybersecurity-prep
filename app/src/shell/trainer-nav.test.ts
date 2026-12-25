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
