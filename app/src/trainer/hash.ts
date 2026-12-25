/** FNV-1a, 32-bit, over the UTF-16 units of `text`, which for our ASCII ids are its bytes (ADR 0010 section 3.9, rule 7). */
export function fnv1a(text: string): number {
  let hash = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) hash = Math.imul(hash ^ text.charCodeAt(i), 0x01000193);
  return hash >>> 0;
}
