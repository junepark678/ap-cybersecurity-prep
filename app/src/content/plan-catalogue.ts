// Reads `APCY_DATA.planCatalogue`, the list of compiled versioned forms the build exposes beside the legacy catalogue
// (#435). Like the legacy catalogue it is data from outside the bundle: an entry that does not fit is left out, and
// only the known fields travel into the app.
import type { VersionedCatalogueEntry } from './versioned';

/** One compiled plan as Home lists it: its tuple identity, where its files are, its digests and its display names. */
export interface PlanCatalogueEntry extends VersionedCatalogueEntry {
  /** The form's own title, from its plan. */
  title: string;
  /** The tuple identity of `id`, in program/edition/form order (ADR 0003 section 2). */
  program: string;
  edition: string;
  form: string;
  /** The catalogue's display names for the program and edition, where it gives them. */
  program_title?: string;
  edition_title?: string;
  /** The form's display number within its program and edition, where it has one. */
  number?: number;
  /** How many sections the form's path has, for Home's card. */
  sections?: number;
  /** The plan's profile id, where the build names it, so a build lists only the profiles it carries (#446). */
  profile?: string;
}

const SEGMENT = '[a-z0-9]+(?:-[a-z0-9]+)*';
const ID = new RegExp(`^(${SEGMENT})/(${SEGMENT})/(${SEGMENT})$`);
const DIRECTORY = new RegExp(`^exams(?:/${SEGMENT})+$`);
const HASH = /^[a-f0-9]{64}$/;
const PROFILE = new RegExp(`^${SEGMENT}/${SEGMENT}$`);

const text = (raw: Record<string, unknown>, field: string) => typeof raw[field] === 'string' ? raw[field] as string : '';
const count = (value: unknown) => Number.isSafeInteger(value) && (value as number) >= 1 ? value as number : undefined;

/**
 * The entries this build can open: one whose profile the build does not carry is left out, so a release lists only
 * its allowlisted profiles (#446) whatever its catalogue holds. An entry that names no profile is checked when opened.
 */
export function openablePlans(entries: readonly PlanCatalogueEntry[], profiles: Readonly<Record<string, unknown>>): PlanCatalogueEntry[] {
  return entries.filter(entry => entry.profile === undefined || Object.prototype.hasOwnProperty.call(profiles, entry.profile));
}

/**
 * The plan catalogue's usable entries in file order. An entry with a malformed identity, directory or digest, a blank
 * title, or an id already listed is left out; an optional field that does not fit is dropped and the entry kept.
 */
export function readPlanCatalogue(value: unknown): PlanCatalogueEntry[] {
  if (!Array.isArray(value)) return [];
  const seen = new Set<string>();
  return value.flatMap((raw: unknown): PlanCatalogueEntry[] => {
    if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return [];
    const record = raw as Record<string, unknown>;
    const id = text(record, 'id');
    const tuple = ID.exec(id);
    const entry = { id, directory: text(record, 'directory'), hash: text(record, 'hash'), manifestHash: text(record, 'manifestHash'), title: text(record, 'title') };
    if (!tuple || seen.has(id) || !DIRECTORY.test(entry.directory) || !HASH.test(entry.hash) || !HASH.test(entry.manifestHash) ||
        !entry.title.trim()) return [];
    seen.add(id);
    const read: PlanCatalogueEntry = { ...entry, program: tuple[1], edition: tuple[2], form: tuple[3] };
    for (const field of ['program_title', 'edition_title'] as const) if (text(record, field).trim()) read[field] = text(record, field);
    const number = count(record.number);
    if (number !== undefined) read.number = number;
    const sections = count(record.sections);
    if (sections !== undefined) read.sections = sections;
    if (PROFILE.test(text(record, 'profile'))) read.profile = text(record, 'profile');
    return [read];
  });
}
