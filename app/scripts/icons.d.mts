// Types for icons.mjs (a Node script `pnpm gen` runs directly).
export type SvgNode = [tag: string, attributes: Record<string, string>, children: SvgNode[]];
export type OwnIcon = { name: string; file: string; note: string; viewBox: string; paint: Record<string, string>; children: SvgNode[] };
export const ownDir: string;
export const NOT_UI_ICONS: Set<string>;
export function parseSvg(source: string, name?: string): SvgNode;
export function readIcons(dir?: string): OwnIcon[];
export function iconModule(icons: OwnIcon[]): string;
