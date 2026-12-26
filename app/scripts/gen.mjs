// Generates everything the app derives from schemas/ into src/content/generated/ (git-ignored):
//
//   validators.js       standalone, self-contained validator code (Ajv standalone, helpers bundled in)
//   validators.d.ts     its typings
//   exam-package.ts     types of the full exam package, from exam-package.schema.json
//   exam-package-questions.ts   types of the question-only package
//   info.ts             the expected schema_version and a digest of the schemas the output came from
//   blocks.ts           types of every content block and the list of block kinds, from blocks.schema.json
//   trainer.ts          types of the Trainer's content, from the trainer-*.schema.json files
//
// It also turns our own icons (src/assets/own/*.svg) into src/assets/generated/icons.ts and our own screen artwork
// (src/assets/own/artwork/*.svg) into src/assets/generated/artwork.ts, and the reference sheet's figures
// (src/assets/own/reference/*.svg, #377) into src/assets/generated/reference-figures.ts (git-ignored too; see
// scripts/icons.mjs for the checks applied to each drawing), and rewrites three committed style sheets from their
// sources: src/styles/tokens.css from src/styles/tokens.ts, src/styles/trainer-tokens.css from
// src/styles/trainer-tokens.ts and src/styles/fonts.css from src/assets/fonts/fonts.json.
// All are deterministic, so a clean checkout regenerates them byte for byte (tests check that they are in sync).
//
// Why standalone code: the shipped policy (ADR 0001 section 1, ADR 0002 section 4) forbids eval, and
// `ajv.compile()` builds its validator with `new Function`, which that policy refuses. Standalone
// code is plain JavaScript produced here, in Node, where eval is allowed. The two small Ajv runtime
// helpers it requires are bundled into the file so it has no imports and runs unchanged in the
// browser bundle, in Vitest and in Node.
//
// Run through `pnpm gen`. It always starts from an empty output folder, so a clean checkout and a
// re-run give the same files.

import { createHash } from 'node:crypto';
import { mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parse as parseYaml } from 'yaml';
import Ajv2020 from 'ajv/dist/2020.js';
import standaloneCode from 'ajv/dist/standalone/index.js';
import { build } from 'esbuild';
import { compile } from 'json-schema-to-typescript';
import { artworkModule, iconModule, readArtwork, readIcons, readReferenceFigures, referenceModule } from './icons.mjs';
import { fontFaceCss, fontsCssPath, readManifest } from './fonts.mjs';

const appRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const schemaDir = resolve(appRoot, '../schemas');
const profileDir = resolve(appRoot, '../profiles');
const outDir = resolve(appRoot, 'src/content/generated');
const iconDir = resolve(appRoot, 'src/assets/generated');

// Each validator export maps to a schema file.
const ENTRY_POINTS = {
  validateTrainerItemShape: 'trainer-item.schema.json',
  validateTrainerSheetShape: 'trainer-sheet.schema.json',
  validateTrainerSkillsShape: 'trainer-skills.schema.json',
  validateTrainerPackShape: 'trainer-pack.schema.json',
  validateTrainerIndexShape: 'trainer-index.schema.json',
  validateExamPackageShape: 'exam-package.schema.json',
  validateExamQuestionsShape: 'exam-package-questions.schema.json',
  validateVersionedPlanShape: 'versioned-plan.schema.json',
  validateVersionedManifestShape: 'versioned-manifest.schema.json',
  validateVersionedQuestionsShape: 'versioned-questions.schema.json',
  validateVersionedAnswersShape: 'versioned-answers.schema.json',
  validateVersionedRouteKeysShape: 'versioned-route-keys.schema.json'
};
// Root schemas whose types are generated: [schema file, root type name, output file].
const TYPE_ROOTS = [
  // The Trainer's content (TE0.7) is one module; see generateTrainerTypes.
  ['trainer-item.schema.json', 'TrainerItemFile', 'trainer.ts'],
  ['trainer-sheet.schema.json', 'TrainerSheet', 'trainer.ts'],
  ['trainer-skills.schema.json', 'TrainerSkills', 'trainer.ts'],
  ['trainer-pack.schema.json', 'TrainerPack', 'trainer.ts'],
  ['trainer-index.schema.json', 'TrainerIndex', 'trainer.ts'],
  ['exam-package.schema.json', 'ExamPackage', 'exam-package.ts'],
  ['exam-package-questions.schema.json', 'ExamPackageQuestions', 'exam-package-questions.ts'],
  ['versioned-plan.schema.json', 'VersionedPlan', 'versioned-plan.ts'],
  ['versioned-manifest.schema.json', 'VersionedManifest', 'versioned-manifest.ts'],
  ['versioned-questions.schema.json', 'VersionedQuestions', 'versioned-questions.ts'],
  ['versioned-answers.schema.json', 'VersionedAnswers', 'versioned-answers.ts'],
  ['versioned-route-keys.schema.json', 'VersionedRouteKeys', 'versioned-route-keys.ts']
];
// The Trainer's event log (TE0.2, ADR 0010 section 3.6).
ENTRY_POINTS.validateTrainerEventShape = 'trainer-event.schema.json';
TYPE_ROOTS.push(['trainer-event.schema.json', 'TrainerEvent', 'trainer-event.ts']);
// The log also checks each line against the one record type it names: asking the oneOf of them all costs several times as
// much, too much for opening a long log (TE1.1).
const EVENT_VALIDATORS = ['device', 'prefs', 'set_start', 'answer', 'set_end', 'sheet', 'flag', 'evidence', 'reset']
  .map((type) => ({ type, validator: `validateTrainerEvent_${type}` }));
const HEADER = 'Generated by app/scripts/gen.mjs from schemas/*.schema.json. Do not edit; run `pnpm gen`.';

// Code that evaluates strings at run time. None of it may reach the shipped bundle.
const EVAL_PATTERN = /\bnew\s+Function\b|\beval\s*\(|(?<![.\w$])Function\s*\(/;

/** Names of every schema file, in a fixed order. */
async function schemaFiles() {
  return (await readdir(schemaDir)).filter((name) => name.endsWith('.schema.json')).sort();
}

/** SHA-256 over every schema file name and content, so a stale generated folder is detectable. */
export async function schemaDigest() {
  const hash = createHash('sha256');
  for (const name of await schemaFiles()) {
    hash.update(`${name}\0`);
    hash.update(await readFile(resolve(schemaDir, name)));
    hash.update('\0');
  }
  return hash.digest('hex');
}

async function readSchema(name) {
  return JSON.parse(await readFile(resolve(schemaDir, name), 'utf8'));
}

/** `wanted` narrows the exports by name: the Trainer-only build takes its own validators, without the exam's (#526). */
export async function generateValidators(wanted = () => true) {
  const schemas = await Promise.all((await schemaFiles()).map(readSchema));
  // Two choices keep the shipped code small; neither changes what is accepted or which errors are reported. A referenced
  // schema is one function that its users call (`inlineRefs`). And no `unevaluated*` keyword is in use, so the bookkeeping
  // for them is left out: Ajv2020 turns it on itself, hence after the constructor. It also hangs a property on every
  // validator, which kept a bundler from dropping the ones nothing calls.
  if (schemas.some(schema => /"unevaluated(Properties|Items)"/.test(JSON.stringify(schema))))
    throw new Error('A schema uses unevaluatedProperties or unevaluatedItems: turn `unevaluated` back on in gen.mjs.');
  const ajv = new Ajv2020({ schemas, allErrors: true, strict: true, inlineRefs: false, code: { source: true, esm: true } });
  ajv.opts.unevaluated = false;
  const exports = {};
  for (const [exportName, file] of Object.entries(ENTRY_POINTS)) {
    if (wanted(exportName)) exports[exportName] = (await readSchema(file)).$id;
  }
  const eventSchema = (await readSchema(ENTRY_POINTS.validateTrainerEventShape)).$id;
  for (const { type, validator } of EVENT_VALIDATORS) {
    if (wanted(validator)) exports[validator] = `${eventSchema}#/$defs/${type}_event`;
  }
  const source = standaloneCode(ajv, exports);
  // The standalone source calls require() for two runtime helpers. Bundling resolves them statically
  // and leaves a file with no imports at all.
  const result = await build({
    stdin: { contents: source, resolveDir: appRoot, loader: 'js' },
    bundle: true, format: 'esm', target: 'es2020', write: false, logLevel: 'warning', legalComments: 'none'
  });
  const code = result.outputFiles[0].text;
  const found = EVAL_PATTERN.exec(code);
  if (found) throw new Error(`Generated validators contain run-time code evaluation (${found[0]}); the content policy forbids it.`);
  return `/* ${HEADER} */\n${code}`;
}

function validatorTypings() {
  const contracts = Object.entries(ENTRY_POINTS).map(([validator, schema]) => {
    const [, type, file] = TYPE_ROOTS.find(([name]) => name === schema);
    return { validator, type, file: file.replace(/\.ts$/, '') };
  });
  return `/* ${HEADER} */
import type { ErrorObject } from 'ajv';
${contracts.map(({ type, file }) => `import type { ${type} } from './${file}';`).join('\n')}

export interface ShapeValidator<T> {
  (data: unknown): data is T;
  errors?: ErrorObject[] | null;
}
${contracts.map(({ validator, type }) => `export const ${validator}: ShapeValidator<${type}>;`).join('\n')}
${EVENT_VALIDATORS.map(({ validator }) => `export const ${validator}: ShapeValidator<TrainerEvent>;`).join('\n')}
`;
}

async function generateTypes() {
  const options = {
    cwd: `${schemaDir}/`, bannerComment: `/* ${HEADER} */`, additionalProperties: false, strictIndexSignatures: false
  };
  const files = [['trainer.ts', await generateTrainerTypes(options)]];
  for (const [file, typeName, outFile] of TYPE_ROOTS.filter(([, , out]) => out !== 'trainer.ts')) {
    // The schema's own title would name the root type; pin the name the app imports.
    const schema = { ...(await readSchema(file)), title: typeName };
    files.push([outFile, await compile(schema, typeName, options)]);
  }
  return files;
}

/**
 * Types of the Trainer's content (#523). Its schemas refer to each other, so one run declares each name once. A block
 * list is typed with the app's two block sets; the schemas' own composition of them would only type a looser copy.
 */
async function generateTrainerTypes(options) {
  const read = async ({ url }) => {
    const schema = JSON.parse(await readFile(url, 'utf8'));
    if (url.endsWith('/trainer-item.schema.json')) schema.$defs.blocks = { tsType: 'ContentBlock[] | Blocks' };
    return schema;
  };
  const roots = ['item', 'sheet', 'skills', 'pack', 'index'].map((name) => ({
    $ref: `trainer-${name}.schema.json${name === 'sheet' ? '#/$defs/sheet' : ''}`
  }));
  const bannerComment = `${options.bannerComment}\nimport type { ContentBlock } from './blocks';\nimport type { Blocks } from './versioned-plan';`;
  return compile({ title: 'TrainerContent', anyOf: roots }, 'TrainerContent',
    { ...options, bannerComment, $refOptions: { resolve: { file: { read } } } });
}

/**
 * Types of every content block (#77), from blocks.schema.json. The schema's `block` and `flow_block` choose a record by
 * `type` with if/then, which the type compiler cannot follow, so the unions are built here from the same enums: a kind
 * added to the schema joins `ContentBlock` and `BLOCK_KINDS`, and the renderer's table of kinds stops type-checking
 * until the kind has a renderer.
 */
export async function generateBlockTypes() {
  const schema = await readSchema('blocks.schema.json');
  const kinds = schema.$defs.block.properties.type.enum;
  const flowKinds = schema.$defs.flow_block.properties.type.enum;
  for (const kind of kinds) if (!schema.$defs[kind]) throw new Error(`blocks.schema.json lists block kind ${kind} but has no $defs.${kind}.`);
  const defs = { ...schema.$defs, flow_block: { anyOf: flowKinds.map((kind) => ({ $ref: `#/$defs/${kind}` })) } };
  delete defs.block;
  delete defs.blocks;
  const root = { title: 'ContentBlock', $defs: defs, anyOf: kinds.map((kind) => ({ $ref: `#/$defs/${kind}` })) };
  const types = await compile(root, 'ContentBlock', { bannerComment: `/* ${HEADER} */`, additionalProperties: false, strictIndexSignatures: false });
  return `${types}
/** Every block kind of blocks.schema.json, in schema order. */
export const BLOCK_KINDS = ${JSON.stringify(kinds)} as const;
/** The kinds a message or excerpt body may hold. */
export const FLOW_BLOCK_KINDS = ${JSON.stringify(flowKinds)} as const;
export type BlockKind = (typeof BLOCK_KINDS)[number];
`;
}

async function generateInfo() {
  const version = (await readSchema('common.schema.json')).$defs.schema_version.const;
  if (!Number.isInteger(version)) throw new Error('common.schema.json no longer defines schema_version as an integer constant.');
  return `/* ${HEADER} */
/** The only exam-package schema_version this build understands, read from common.schema.json. */
export const SCHEMA_VERSION = ${version};
/** Digest of the schema files this folder was generated from. */
export const SCHEMA_SHA256 = '${await schemaDigest()}';
`;
}

async function generateProfiles() {
  const profiles = {};
  const ajv = new Ajv2020({ schemas: await Promise.all((await schemaFiles()).map(readSchema)), strict: true });
  const validate = ajv.getSchema('https://apcy.invalid/schemas/versioned-profile.schema.json');
  async function visit(directory, prefix = '') {
    for (const entry of (await readdir(directory, { withFileTypes: true })).sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0)) {
      const relative = prefix ? `${prefix}/${entry.name}` : entry.name;
      if (entry.isDirectory()) await visit(resolve(directory, entry.name), relative);
      else if (entry.name.endsWith('.json')) {
        const profile = JSON.parse(await readFile(resolve(directory, entry.name), 'utf8'));
        if (!validate(profile)) throw new Error(`Invalid profile ${relative}: ${ajv.errorsText(validate.errors)}`);
        if (profile.id !== relative.slice(0, -5)) throw new Error(`Profile ID disagrees with ${relative}`);
        // Domain IDs, and skill IDs across every domain, each name one category, as the compiler checks (#373).
        const domains = (profile.domains ?? []).map(domain => domain.id);
        const skills = (profile.domains ?? []).flatMap(domain => domain.skills.map(skill => skill.id));
        if (new Set(domains).size !== domains.length || new Set(skills).size !== skills.length)
          throw new Error(`Profile ${relative} repeats a domain or skill ID`);
        profiles[profile.id] = profile;
      }
    }
  }
  await visit(profileDir);
  const registry = parseYaml(await readFile(resolve(appRoot, '../blueprints/calculus-bc/strands.yaml'), 'utf8'));
  const ab = registry.strands.filter(row => row.scope === 'ab');
  if (!ab.length || profiles['calculus-ab/1']?.calculus_strand_scope !== 'ab')
    throw new Error('The AB profile requires the certified AB strand list');
  // One constant per profile lets a module import it by name (#341). The compile-time release flag selects a
  // separate profile map; Vitest leaves the flag undefined and development bundles define it as false.
  const name = id => `PROFILE_${id.toUpperCase().replace(/[^A-Z0-9]+/g, '_')}`;
  const constants = Object.values(profiles).map(profile =>
    `export const ${name(profile.id)}: VersionedManifest['profile'] = ${JSON.stringify(profile, null, 2)};\n`).join('');
  // Release membership is an explicit policy list. The compile-time flag lets esbuild remove the development map
  // and its profile constants from release bundles; profile naming alone never decides what ships.
  const releaseIds = ['cyber/1', 'calculus-bc/1', 'sat/1'];
  for (const id of releaseIds) if (!profiles[id]) throw new Error(`Missing release profile ${id}`);
  const mapFor = ids => ids.map(id => `  ${JSON.stringify(id)}: ${name(id)},`).join('\n');
  const allMap = mapFor(Object.keys(profiles));
  const releaseMap = mapFor(releaseIds);
  const developmentIds = Object.keys(profiles).filter(id => !releaseIds.includes(id));
  return { source: `/* ${HEADER} */
import type { VersionedManifest } from './versioned-manifest';
declare const __APCY_RELEASE__: boolean | undefined;
export const AB_STRANDS: readonly string[] = typeof __APCY_RELEASE__ !== 'undefined' && __APCY_RELEASE__ ? [] : ${JSON.stringify(ab.map(row => row.id))};
export const AB_UNITS: readonly number[] = typeof __APCY_RELEASE__ !== 'undefined' && __APCY_RELEASE__ ? [] : ${JSON.stringify([...new Set(ab.map(row => row.unit))])};
${constants}const DEVELOPMENT_PROFILES: Readonly<Record<string, VersionedManifest['profile']>> = {\n${allMap}\n};
const RELEASE_PROFILES: Readonly<Record<string, VersionedManifest['profile']>> = {\n${releaseMap}\n};
export const EXAM_PROFILES = typeof __APCY_RELEASE__ !== 'undefined' && __APCY_RELEASE__ ? RELEASE_PROFILES : DEVELOPMENT_PROFILES;
`, developmentIds };
}

export async function generate() {
  const [validators, types, info, blocks, profiles] = await Promise.all([
    generateValidators(), generateTypes(), generateInfo(), generateBlockTypes(), generateProfiles()
  ]);
  await rm(outDir, { recursive: true, force: true });
  await mkdir(outDir, { recursive: true });
  await writeFile(resolve(outDir, 'validators.js'), validators);
  await writeFile(resolve(outDir, 'validators.d.ts'), validatorTypings());
  for (const [name, text] of types) await writeFile(resolve(outDir, name), text);
  await writeFile(resolve(outDir, 'info.ts'), info);
  await writeFile(resolve(outDir, 'blocks.ts'), blocks);
  await writeFile(resolve(outDir, 'profiles.ts'), profiles.source);
  await writeFile(resolve(outDir, 'profiles.development.json'), `${JSON.stringify(profiles.developmentIds, null, 2)}\n`);
  const icons = iconModule(readIcons());
  await rm(iconDir, { recursive: true, force: true });
  await mkdir(iconDir, { recursive: true });
  await writeFile(resolve(iconDir, 'icons.ts'), icons);
  await writeFile(resolve(iconDir, 'artwork.ts'), artworkModule(readArtwork()));
  await writeFile(resolve(iconDir, 'reference-figures.ts'), referenceModule(readReferenceFigures()));
  const { tokensCss } = await import('../src/styles/tokens.ts');
  await writeFile(resolve(appRoot, 'src/styles/tokens.css'), tokensCss());
  const { trainerTokensCss } = await import('../src/styles/trainer-tokens.ts');
  await writeFile(resolve(appRoot, 'src/styles/trainer-tokens.css'), trainerTokensCss());
  await writeFile(fontsCssPath, fontFaceCss(readManifest().manifest));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) await generate();
