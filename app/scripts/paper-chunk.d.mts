/** What the chunk takes from the page, by the name it has in `shared.ts`, and the names it may take of each. */
export const SHARED_SOURCES: Readonly<Record<string, { readonly file: string; readonly names: readonly string[] }>>;
export const SHARED_PACKAGES: readonly string[];
/** What must not be in the bundle that the phone loads at its start. */
export const CHUNK_CODE: RegExp;
