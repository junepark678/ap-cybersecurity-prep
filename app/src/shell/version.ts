declare const __APCY_VERSION__: string | undefined;

/** The version and build of this copy of the app, from `scripts/app-version.mjs`. The tests' own bundles have none. */
export const appVersion: string = typeof __APCY_VERSION__ === 'undefined' ? 'development' : __APCY_VERSION__;
