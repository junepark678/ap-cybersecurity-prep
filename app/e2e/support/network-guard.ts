import type { BrowserContext } from '@playwright/test';

export type NetworkGuard = {
  /** Every request that left the allowed set, in order. Each one was aborted. */
  readonly attempts: string[];
  /** Throws, naming every attempt, if any request left the allowed set. */
  assertNoAttempts(): void;
  /** Forgets earlier attempts (used after the seeded request that proves the guard works). */
  reset(): void;
};

/**
 * Aborts and records every request that is not for the app itself. `allowed` decides per URL; in file mode that is
 * `file:` only, over HTTP it is the static server's origin. The route sees requests from every page of the context,
 * so a request seeded from a page without a policy is caught too (a fetch from the app page is refused by the
 * policy before routing and never reaches here, which is why the seed is made from a separate page).
 */
export async function installNetworkGuard(context: BrowserContext, allowed: (url: URL) => boolean): Promise<NetworkGuard> {
  const attempts: string[] = [];
  const note = (url: string) => { if (!attempts.includes(url)) attempts.push(url); };
  await context.route(/.*/, route => {
    const url = route.request().url();
    if (allowed(new URL(url))) return route.continue();
    note(url);
    return route.abort('blockedbyclient');
  });
  context.on('request', request => {
    const url = request.url();
    if (!/^(about|data|blob):/.test(url) && !allowed(new URL(url))) note(url);
  });
  return {
    attempts,
    assertNoAttempts() {
      if (attempts.length) throw new Error(`Network requests were attempted and blocked:\n${attempts.map(url => `  ${url}`).join('\n')}`);
    },
    reset() { attempts.length = 0; },
  };
}
