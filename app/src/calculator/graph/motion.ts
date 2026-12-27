/**
 * How the graph moves after the finger has left it (#716): the speed of a drag when it ends, and a throw that slows
 * and stops as Android's own scrolling does. Pure numbers; lengths are CSS pixels (which are dp on a phone), times
 * milliseconds.
 */

export interface Speed { readonly vx: number; readonly vy: number }

/** A drag slower than this, in pixels a second, is not a throw; a faster one than `most` is held to it. */
export const THROW = { least: 50, most: 8000 } as const;

/** Positions older than this are not looked at, and a pointer that stood still for `still` before lifting throws nothing. */
const WINDOW_MS = 100;
const STILL_MS = 40;

interface Sample { readonly t: number; readonly x: number; readonly y: number }

/** The speed of a pointer from where it was in its last tenth of a second. */
export class SpeedMeter {
  private samples: Sample[] = [];

  reset(): void { this.samples = []; }

  add(t: number, x: number, y: number): void {
    this.samples.push({ t, x, y });
    while (this.samples.length > 1 && t - this.samples[0]!.t > WINDOW_MS) this.samples.shift();
  }

  /** Pixels a second when the pointer lifts at time `t`; zero when it rested first or there is too little to go by. */
  at(t: number): Speed {
    const recent = this.samples.filter(sample => t - sample.t <= WINDOW_MS);
    const last = recent[recent.length - 1];
    if (recent.length < 2 || !last || t - last.t > STILL_MS) return { vx: 0, vy: 0 };
    // The slope of the line that fits the positions best: one late or doubled event does not decide the speed.
    const mean = (pick: (sample: Sample) => number): number => recent.reduce((sum, sample) => sum + pick(sample), 0) / recent.length;
    const mt = mean(sample => sample.t), mx = mean(sample => sample.x), my = mean(sample => sample.y);
    let spread = 0, sx = 0, sy = 0;
    for (const sample of recent) {
      spread += (sample.t - mt) ** 2;
      sx += (sample.t - mt) * (sample.x - mx);
      sy += (sample.t - mt) * (sample.y - my);
    }
    if (spread < 1) return { vx: 0, vy: 0 };
    return { vx: sx / spread * 1000, vy: sy / spread * 1000 };
  }
}

/**
 * Android's throw (the platform's scroller, from its published source): how far and how long follow from the speed by
 * a power law of the friction, and the way along is a fixed curve that starts at the speed of the finger and ends flat.
 */
const FRICTION = 0.015;
/** Gravity in inches a second squared, times the pixels of an inch at density 1, times the platform's own factor. */
const DRAG = 9.80665 * 39.37 * 160 * 0.84;
const INFLEXION = 0.35;
const RATE = Math.log(0.78) / Math.log(0.9);
const START_TENSION = 0.5;
const P1 = START_TENSION * INFLEXION;
const P2 = INFLEXION;

const pull = (speed: number): number => Math.log(INFLEXION * speed / (FRICTION * DRAG));

/** Milliseconds a throw at `speed` pixels a second lasts. */
export const throwTime = (speed: number): number => 1000 * Math.exp(pull(speed) / (RATE - 1));

/** Pixels a throw at `speed` pixels a second travels. */
export const throwLength = (speed: number): number => FRICTION * DRAG * Math.exp(RATE / (RATE - 1) * pull(speed));

/** The share of the way done after the share `time` (0 to 1) of the duration. */
export function throwShare(time: number): number {
  if (time <= 0) return 0;
  if (time >= 1) return 1;
  // The curve is given by a parameter; find the parameter of this time by halving.
  let low = 0, high = 1, at = 0.5;
  for (let step = 0; step < 24; step += 1) {
    at = (low + high) / 2;
    const reached = 3 * at * (1 - at) * ((1 - at) * P1 + at * P2) + at ** 3;
    if (reached > time) high = at; else low = at;
  }
  return 3 * at * (1 - at) * ((1 - at) * START_TENSION + at) + at ** 3;
}

export interface Throw {
  /** Milliseconds it lasts. */
  readonly time: number;
  /** Where the content has moved to, in pixels from where it was thrown, `elapsed` milliseconds later. */
  readonly at: (elapsed: number) => { readonly dx: number; readonly dy: number; readonly done: boolean };
}

/** The throw that a drag ending at this speed starts, or null when it is too slow to be one. */
export function throwOf(speed: Speed): Throw | null {
  const size = Math.hypot(speed.vx, speed.vy);
  if (!(size >= THROW.least)) return null;
  const held = Math.min(size, THROW.most);
  const time = throwTime(held);
  const length = throwLength(held);
  const ux = speed.vx / size, uy = speed.vy / size;
  return {
    time,
    at(elapsed) {
      const share = throwShare(elapsed / time);
      return { dx: ux * length * share, dy: uy * length * share, done: elapsed >= time };
    }
  };
}

/** Eases in and out, for the short moves of a key, a double tap and Home. */
export const ease = (time: number): number => (time <= 0 ? 0 : time >= 1 ? 1 : time * time * (3 - 2 * time));
