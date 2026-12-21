// The build-generated plan catalogue (#435): one entry per compiled v2 plan, which Home lists beside the legacy forms
// as `APCY_DATA.planCatalogue` (docs/contracts.md). A compiled plan is a directory holding plan.js and its assets, as
// `apcy compile-plan` writes it.
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';

/**
 * The fixture plans compiled into e2e/fixtures/plans. Development builds install and list them; a release never does
 * (check-release-content.mjs refuses any fixture path or reference in a release tree).
 */
export const FIXTURE_PLANS = ['fx-paper4', 'fx-branch', 'fx-math', 'fx-bc-timed', 'fx-bc-score', 'fx-sat-routing'];

/**
 * The display input for the fixture plans, beside them: their programs' and editions' titles. The fixtures carry no
 * form numbers, so Home lists each by its own plan title (docs/contracts.md).
 */
export const FIXTURE_DISPLAY = 'e2e/fixtures/plans/catalogue.json';

const SEGMENT = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const isRecord = value => !!value && typeof value === 'object' && !Array.isArray(value);
const title = (value, where) => {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`plan display: ${where} must be a non-blank title`);
  return value;
};

/**
 * A build's display input for its plans, checked: `programs` gives each program id its `title` and, by edition id,
 * its editions' titles; `forms` gives a form id its display `number` ("Practice Exam N"). Every part is optional, and
 * what it leaves out Home names by its fallback: the program or edition id, and a form's own plan title.
 */
export function planDisplay(value) {
  if (!isRecord(value)) throw new Error('plan display: must be an object');
  for (const key of Object.keys(value)) if (key !== 'programs' && key !== 'forms') throw new Error(`plan display: unknown field ${key}`);
  const programs = {};
  for (const [program, names] of Object.entries(value.programs ?? {})) {
    if (!SEGMENT.test(program) || !isRecord(names)) throw new Error(`plan display: program ${program} must be a kebab-case id with an object`);
    const editions = {};
    for (const [edition, name] of Object.entries(names.editions ?? {})) {
      if (!SEGMENT.test(edition)) throw new Error(`plan display: edition ${edition} of ${program} must be a kebab-case id`);
      editions[edition] = title(name, `edition ${edition} of ${program}`);
    }
    programs[program] = { ...(names.title === undefined ? {} : { title: title(names.title, `program ${program}`) }), editions };
  }
  const forms = {};
  for (const [form, names] of Object.entries(value.forms ?? {})) {
    if (!SEGMENT.test(form) || !isRecord(names)) throw new Error(`plan display: form ${form} must be a kebab-case id with an object`);
    if (names.number !== undefined && !(Number.isSafeInteger(names.number) && names.number >= 1))
      throw new Error(`plan display: the number of ${form} must be a whole number from 1`);
    forms[form] = names.number === undefined ? {} : { number: names.number };
  }
  return { programs, forms };
}

/** Read and check a display input file. */
export async function readPlanDisplay(file) {
  return planDisplay(JSON.parse(await readFile(file, 'utf8')));
}

/**
 * A compiled plan's catalogue entry, read from its plan.js envelope: the tuple identity, the app-relative directory,
 * the plan and manifest hashes, the plan's title and profile, and how many sections its path has (a route counts once).
 * The build's checked display input (`planDisplay`) adds the program and edition titles and the form number it gives.
 */
export async function readCompiledPlan(directory, relative, display = { programs: {}, forms: {} }) {
  const registry = {};
  runInNewContext(await readFile(resolve(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
  const keys = Object.keys(registry).filter(key => key.endsWith('/plan'));
  if (keys.length !== 1) throw new Error(`${relative}/plan.js must register exactly one plan`);
  const envelope = registry[keys[0]];
  const { plan, manifest_hash: manifestHash } = envelope.payload;
  if (`${envelope.exam_id}/plan` !== keys[0]) throw new Error(`${relative}/plan.js registers ${keys[0]} for ${envelope.exam_id}`);
  const [program, edition, form] = envelope.exam_id.split('/');
  const names = display.programs[program];
  const programTitle = names?.title;
  const editionTitle = names?.editions[edition];
  const number = display.forms[form]?.number;
  return {
    id: envelope.exam_id, title: plan.title, directory: relative, hash: envelope.exam_hash, manifestHash,
    profile: plan.profile, sections: plan.slots.filter(slot => slot.type !== 'break').length,
    ...(programTitle === undefined ? {} : { program_title: programTitle }),
    ...(editionTitle === undefined ? {} : { edition_title: editionTitle }),
    ...(number === undefined ? {} : { number }),
  };
}

/**
 * The entries a build lists (#446): every plan in a development build; in a release, only plans whose profile is on
 * the release allowlist, so a plan of a development-only profile is never offered. Each one left out is returned in
 * `dropped` for the build to report. Two listed forms of one program and edition may not share a number.
 */
export function planCatalogue(entries, { release, developmentProfiles }) {
  const allowed = entry => !release || !developmentProfiles.includes(entry.profile);
  const listed = entries.filter(allowed);
  const numbers = new Map();
  for (const entry of listed) {
    if (entry.number === undefined) continue;
    const place = `${entry.id.split('/').slice(0, 2).join('/')} number ${entry.number}`;
    if (numbers.has(place)) throw new Error(`plan catalogue: ${numbers.get(place)} and ${entry.id} share ${place}`);
    numbers.set(place, entry.id);
  }
  return { listed, dropped: entries.filter(entry => !allowed(entry)) };
}

/** The catalogue script's JSON, escaped as the legacy catalogue's is: no `<` and only ASCII, so it is inert in a script. */
export const scriptJson = value => JSON.stringify(value).replace(/</g, '\\u003c')
  .replace(/[\u007f-\uffff]/g, char => `\\u${char.charCodeAt(0).toString(16).padStart(4, '0')}`);

/**
 * exams/catalog.js: the legacy catalogue, then the plan catalogue where the build lists any plan. With none it is the
 * very file the build wrote before plans were listed, byte for byte.
 */
export function catalogueScript(catalogue, plans) {
  const plansPart = plans.length ? `r.planCatalogue=JSON.parse(${JSON.stringify(scriptJson(plans))});` : '';
  return `(function(r){r.catalog=JSON.parse(${JSON.stringify(scriptJson(catalogue))});${plansPart}})(self.APCY_DATA=self.APCY_DATA||{});\n`;
}
