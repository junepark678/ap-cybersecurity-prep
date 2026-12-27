// The words of the phone's native pages, by the name they have in the app's own resources, so that a driver goes on
// when a word is changed. A name that is gone says so. They are those of this checkout: drive a build of the same words.
import { readdirSync, readFileSync } from 'node:fs';

const VALUES = new URL('../src-tauri/gen/android/app/src/main/res/values/', import.meta.url);
const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };

/** The strings of one resource file, as the phone shows them. */
export const stringsOf = xml => Object.fromEntries([...xml.matchAll(/<string name="(\w+)"[^>]*>([\s\S]*?)<\/string>/g)]
  .map(([, name, value]) => [name, value.replace(/&(\w+);/g, (all, code) => ENTITIES[code] ?? all).replace(/\\(['"@?])/g, '$1')]));

const strings = Object.assign({}, ...readdirSync(VALUES).filter(name => name.endsWith('.xml')).map(name => stringsOf(readFileSync(new URL(name, VALUES), 'utf8'))));

/** `text.dont_know`, and so on. */
export const text = new Proxy(strings, {
  get(all, name) {
    if (!(name in all)) throw new Error(`the app has no string ${String(name)}: see res/values/`);
    return all[name];
  },
});
const literal = words => words.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
/** A string with its numbers and names filled in. */
export const filled = (name, ...values) => text[name].replace(/%(?:(\d+)\$)?[ds]/g, (_, at = '1') => values[at - 1]).replaceAll('%%', '%');
/** Exactly one of these strings, whatever stands where they are filled in. */
export const like = (...names) => new RegExp(`^(?:${names.map(name => text[name].split(/%(?:\d+\$)?([ds])/).map((part, k) => k % 2 ? part === 'd' ? '\\d+' : '.+' : literal(part.replaceAll('%%', '%'))).join('')).join('|')})$`);

/** The heading that every sheet begins with, which the web page draws. */
export const KEY_IDEA = /\bkeyIdea: '([^']+)'/.exec(readFileSync(new URL('../src/text/trainer-sheets.ts', import.meta.url), 'utf8'))[1];
