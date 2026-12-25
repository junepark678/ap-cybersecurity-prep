import { isInSet } from '../screens/trainer';
import type { TrainerNav } from './trainer-nav';

/** What `MainActivity.kt` gives the page before it loads, in the Android app alone (#543). Its calls return at once. */
interface Phone {
  /** Whether the system closed the app during a set, and has now opened it again for the learner to go on. */
  inSet(): boolean;
  /** Where the Trainer is now. Only while `canGoBack` does Back come to the page; otherwise it leaves the app. */
  at(canGoBack: boolean, inSet: boolean): void;
  /** Start can be used. */
  ready(): void;
  leave(): void;
}

/** What `MainActivity.kt` calls. */
interface PhoneCalls {
  back(): void;
  /** The system's text size: 1 as it comes, 2 at 200%. */
  text(scale: number): void;
  /** In CSS pixels: the bars, the camera and rounded corners, not the keyboard. */
  insets(top: number, right: number, bottom: number, left: number): void;
}

declare global {
  interface Window { TrainerPhone?: Phone; trainerPhone?: PhoneCalls }
}

/** Joins the Trainer to the phone. Null where there is none. */
export function bindPhone(nav: TrainerNav, win: Window = window): Phone | null {
  const phone = win.TrainerPhone;
  if (!phone) return null;
  const root = win.document.documentElement.style;
  win.trainerPhone = {
    // The phone may have asked just before it heard that there is nothing left to go back to.
    back: () => { if (!nav.back()) phone.leave(); },
    // The type and what is measured with it are in rem.
    text: scale => root.setProperty('font-size', `${scale * 100}%`),
    insets: (...sizes) => (['top', 'right', 'bottom', 'left'] as const).forEach((side, k) => root.setProperty(`--trainer-inset-${side}`, `${sizes[k]}px`)),
  };
  const tell = () => phone.at(nav.canGoBack(), nav.place() === 'set' || isInSet(nav.place()));
  nav.subscribe(tell);
  tell();
  return phone;
}
