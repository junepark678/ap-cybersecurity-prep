import { expect, it, vi } from 'vitest';
import { bindPhone } from './trainer-android';
import { createTrainerNav } from './trainer-nav';

function phoneWindow() {
  const styles = new Map<string, string>();
  const phone = { inSet: () => false, at: vi.fn(), ready: vi.fn(), leave: vi.fn() };
  const win = { TrainerPhone: phone, document: { documentElement: { style: { setProperty: (name: string, value: string) => styles.set(name, value) } } } } as unknown as Window;
  return { win, phone, styles };
}

it('is nothing in a browser and on the desktop', () => {
  expect(bindPhone(createTrainerNav(), {} as Window)).toBeNull();
});

it('tells the phone at each step whether Back stays in the Trainer, and whether a set is open', () => {
  const { win, phone } = phoneWindow(), nav = createTrainerNav();
  bindPhone(nav, win);
  nav.go('set');
  nav.go('trap/cy-1-1/a trap');
  nav.go('skills');
  nav.go('start');
  expect(phone.at.mock.calls).toEqual([[false, false], [true, true], [true, true], [true, false], [false, false]]);
});

it('takes the phone\'s Back one step at a time, asks the page first, and leaves the app from Start alone', () => {
  const { win, phone } = phoneWindow(), nav = createTrainerNav();
  bindPhone(nav, win);
  nav.go('skills');
  nav.go('set');
  let asking = true;
  nav.intercept(() => asking);
  win.trainerPhone!.back();
  expect(nav.place()).toBe('set');
  asking = false;
  win.trainerPhone!.back();
  expect(nav.place()).toBe('skills');
  win.trainerPhone!.back();
  expect(nav.place()).toBe('start');
  expect(phone.leave).not.toHaveBeenCalled();
  win.trainerPhone!.back();
  expect(phone.leave).toHaveBeenCalledOnce();
});

it('hands the insets and the text size to the styles', () => {
  const { win, styles } = phoneWindow();
  bindPhone(createTrainerNav(), win);
  win.trainerPhone!.insets(51.8, 0, 24, 0);
  win.trainerPhone!.text(2);
  expect(Object.fromEntries(styles)).toEqual({ 'font-size': '200%', '--trainer-inset-top': '51.8px', '--trainer-inset-right': '0px', '--trainer-inset-bottom': '24px', '--trainer-inset-left': '0px' });
});
