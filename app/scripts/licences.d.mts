export interface Package { name: string; version: string; licence: string; source?: string; texts: string[] }
export interface Evaluated { record: { name: string; version: string; applied: string[]; source: { archive?: string; registry?: string } }; texts: { text: string }[] }
export function rustStd(): Promise<Package>;
export function writeLicences(dist: string, groups: { id: string; packages: Package[] }[]): Promise<void>;
export function libraryLicences(libraries: string[], kept: Record<string, string[]>, apache: string): Package[];
export function crateLicences(crates: string[], evaluated: Evaluated[], copyleft: string[]): Package[];
export function checkLibraryList(list: string, metadata: string | Uint8Array): void;
export function apkLicences(evaluated: Evaluated[], copyleft: string[]): Promise<{ id: string; packages: Package[] }[]>;
export function readLicences(dist: string): Promise<{ groups: { id: string; packages: (Omit<Package, 'texts'> & { texts: number[] })[] }[]; texts: string[] }>;
export function checkApkLicences(dist: string): Promise<string>;
