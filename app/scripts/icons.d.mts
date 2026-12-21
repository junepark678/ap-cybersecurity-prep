// Types for icons.mjs (a Node script `pnpm gen` runs directly).
export type SvgNode = [tag: string, attributes: Record<string, string>, children: SvgNode[]];
export type OwnIcon = { name: string; file: string; note: string; viewBox: string; paint: Record<string, string>; children: SvgNode[] };
export const ownDir: string;
export const NOT_UI_ICONS: Set<string>;
export function parseSvg(source: string, name?: string, paint?: RegExp): SvgNode;
export function readIcons(dir?: string): OwnIcon[];
export function iconModule(icons: OwnIcon[]): string;
export type OwnArtwork = OwnIcon & { author: string };
export const artworkDir: string;
export function readArtwork(dir?: string): OwnArtwork[];
export function artworkModule(artwork: OwnArtwork[]): string;
export type FigureNode = [tag: string, attributes: Record<string, string>, children: (FigureNode | string)[]];
export type ReferenceFigure = { name: string; file: string; title: string; viewBox: string; width: number; height: number; children: FigureNode[] };
export const referenceDir: string;
export function parseFigure(source: string, name?: string): FigureNode;
export function readReferenceFigures(dir?: string): ReferenceFigure[];
export function referenceModule(figures: ReferenceFigure[]): string;
