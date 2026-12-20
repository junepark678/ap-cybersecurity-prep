// Types for plan-catalogue.mjs (a Node script the build runs directly).
export interface CompiledPlanEntry {
  id: string; title: string; directory: string; hash: string; manifestHash: string; profile: string; sections: number;
}
export const FIXTURE_PLANS: string[];
export function readCompiledPlan(directory: string, relative: string): Promise<CompiledPlanEntry>;
export function planCatalogue<T extends { profile: string }>(entries: T[], options: { release: boolean; developmentProfiles: readonly string[] }): { listed: T[]; dropped: T[] };
export function scriptJson(value: unknown): string;
export function catalogueScript(catalogue: unknown, plans: readonly unknown[]): string;
