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
 * A compiled plan's catalogue entry, read from its plan.js envelope: the tuple identity, the app-relative directory,
 * the plan and manifest hashes, the plan's title and profile, and how many sections its path has (a route counts once).
 */
export async function readCompiledPlan(directory, relative) {
  const registry = {};
  runInNewContext(await readFile(resolve(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
  const keys = Object.keys(registry).filter(key => key.endsWith('/plan'));
  if (keys.length !== 1) throw new Error(`${relative}/plan.js must register exactly one plan`);
  const envelope = registry[keys[0]];
  const { plan, manifest_hash: manifestHash } = envelope.payload;
  if (`${envelope.exam_id}/plan` !== keys[0]) throw new Error(`${relative}/plan.js registers ${keys[0]} for ${envelope.exam_id}`);
  return {
    id: envelope.exam_id, title: plan.title, directory: relative, hash: envelope.exam_hash, manifestHash,
    profile: plan.profile, sections: plan.slots.filter(slot => slot.type !== 'break').length,
  };
}

/**
 * The entries a build lists (#446): every plan in a development build; in a release, only plans whose profile is on
 * the release allowlist, so a plan of a development-only profile is never offered. Each one left out is returned in
 * `dropped` for the build to report.
 */
export function planCatalogue(entries, { release, developmentProfiles }) {
  if (!release) return { listed: entries, dropped: [] };
  const allowed = entry => !developmentProfiles.includes(entry.profile);
  return { listed: entries.filter(allowed), dropped: entries.filter(entry => !allowed(entry)) };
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
