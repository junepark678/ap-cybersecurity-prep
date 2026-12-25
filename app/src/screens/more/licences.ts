import type { text } from '../../text/catalogue';

/**
 * The licence notices Help shows (ADR 0002 section 13, B2.5): one catalogue line per runtime package and vendored
 * typeface that `scripts/build.mjs` writes into THIRD-PARTY-LICENSES.txt. `more.test.ts` walks the same dependency
 * tree and font manifest as the build and fails if this list and the notice file drift apart.
 */
export const PACKAGE_NOTICES: Readonly<Record<string, keyof typeof text>> = {
  '@tauri-apps/api': 'licenceTauriApi',
  ajv: 'licenceAjv',
  'fast-deep-equal': 'licenceFastDeepEqual',
  'fast-uri': 'licenceFastUri',
  'json-schema-traverse': 'licenceJsonSchemaTraverse',
  preact: 'licencePreact',
  'require-from-string': 'licenceRequireFromString',
  'orderedmap': 'licenceOrderedmap',
  'prosemirror-commands': 'licenceProsemirrorCommands',
  'prosemirror-history': 'licenceProsemirrorHistory',
  'prosemirror-keymap': 'licenceProsemirrorKeymap',
  'prosemirror-model': 'licenceProsemirrorModel',
  'prosemirror-state': 'licenceProsemirrorState',
  'prosemirror-transform': 'licenceProsemirrorTransform',
  'prosemirror-view': 'licenceProsemirrorView',
  'rope-sequence': 'licenceRopeSequence',
  'w3c-keyname': 'licenceW3cKeyname',
};

export const FONT_NOTICES: Readonly<Record<string, keyof typeof text>> = {
  Roboto: 'licenceRoboto',
  'Noto Serif': 'licenceNotoSerif',
  'Roboto Mono': 'licenceRobotoMono',
  'Noto Sans Math': 'licenceNotoSansMath',
};
