// The launch matrix's printed-summary check (#307), kept apart from probe.mjs so it can be tested without a
// display.
//
// When the page calls window.print(), the shell presets GTK's dialog to Print to File, as a PDF in a private
// `.practice-print-<nonce>/` stage inside the Downloads directory exports use, and once the job has finished
// it links that file to the first free `practice-summary-YYYYMMDD-HHMMSS[-N].pdf` (UTC, taken when the
// dialog opens; app/src-tauri/src/platform.rs and print.rs). Accepting the dialog as it opens must therefore
// leave exactly that one file there, nothing in the app's working directory, where GTK would otherwise put
// `output.pdf`, and no stage. A file that takes the default name while the dialog is open must survive
// untouched, with the PDF under the next number.

/** The only names the shell proposes: `practice-summary-YYYYMMDD-HHMMSS[-N].pdf`. */
export const SUMMARY_NAME = /^practice-summary-(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})(?:-([2-9]|[1-9]\d+))?\.pdf$/;

/** The UTC time, in whole-second milliseconds, that a summary name was stamped with, or null. */
export function stampOf(name) {
  const m = SUMMARY_NAME.exec(name);
  if (!m) return null;
  const [year, month, day, hour, minute, second] = m.slice(1, 7).map(Number);
  const time = Date.UTC(year, month - 1, day, hour, minute, second);
  const date = new Date(time);
  return date.getUTCMonth() === month - 1 && date.getUTCDate() === day && hour < 24 && minute < 60 && second < 60 ? time : null;
}

/** A complete PDF: the header, a final `%%EOF` and at least one page object. */
export function pdfPages(bytes) {
  if (!bytes || bytes.length < 16) return 0;
  const text = bytes.toString('latin1');
  if (!text.startsWith('%PDF-') || !text.slice(-32).includes('%%EOF')) return 0;
  return (text.match(/\/Type\s*\/Page[^s]/g) ?? []).length;
}

/**
 * The verdict on one accepted dialog. `before` and `after` are the names in Downloads around the print,
 * `work` the names left in the app's working directory, `pdf` the bytes of the new summary (if any), and
 * `opened`/`printed` the clock (ms) just before the dialog was asked for and once the file was seen.
 */
export function judgePrint({ before, after, work, pdf, opened, printed }) {
  const added = after.filter((name) => !before.includes(name));
  const summaries = added.filter((name) => SUMMARY_NAME.test(name));
  const name = summaries.length === 1 ? summaries[0] : null;
  const stamp = name ? stampOf(name) : null;
  const pages = pdfPages(pdf);
  const reasons = [];
  if (summaries.length !== 1) reasons.push(`expected one new practice-summary PDF in Downloads, found ${summaries.length}`);
  if (added.length !== summaries.length) reasons.push(`other new entries in Downloads: ${added.filter((n) => !summaries.includes(n)).join(', ')}`);
  if (name && stamp === null) reasons.push(`not a real UTC time: ${name}`);
  if (stamp !== null && (stamp < Math.floor(opened / 1000) * 1000 || stamp > printed)) reasons.push(`stamp of ${name} is outside the print`);
  if (name && pages === 0) reasons.push('not a complete PDF with a page');
  if (work.length > 0) reasons.push(`the working directory is not empty: ${work.join(', ')}`);
  return { ok: reasons.length === 0, name, pages, bytes: pdf?.length ?? 0, added, work, reasons };
}

/** The bare summary name stamped with the UTC second of `ms`. */
export function bareName(ms) {
  const d = new Date(Math.floor(ms / 1000) * 1000);
  const two = (n) => String(n).padStart(2, '0');
  return `practice-summary-${d.getUTCFullYear()}${two(d.getUTCMonth() + 1)}${two(d.getUTCDate())}-${two(d.getUTCHours())}${two(d.getUTCMinutes())}${two(d.getUTCSeconds())}.pdf`;
}

/**
 * The names a late collision occupies once the dialog is up: the bare name of every second from `from` to
 * `to` (ms), so whichever second the shell stamped, its default name is taken after the dialog opened.
 */
export function collisionNames(from, to) {
  const names = [];
  for (let t = Math.floor(from / 1000) * 1000; t <= to; t += 1000) names.push(bareName(t));
  return names;
}

/** What a collision file holds, so it can be told from anything the print might have written. */
export const collisionBytes = (name) => Buffer.from(`late collision ${name}\n`);

/**
 * The verdict on the late collision. `name` is the new summary, `files` the collision names as read back
 * after the print: `{ name, kind, bytes }` with kind 'file', 'link', 'directory' or 'missing'. The summary
 * must be the `-2` of a collision name, and every collision file must still be a plain file with its bytes.
 */
export function judgeCollision({ name, files }) {
  const reasons = [];
  const taken = name ? name.replace(/-2\.pdf$/, '.pdf') : null;
  if (!name || taken === name || !files.some((f) => f.name === taken)) {
    reasons.push(`the summary ${name ?? '(none)'} is not the next number after a name taken while the dialog was open`);
  }
  for (const f of files) {
    if (f.kind !== 'file' || !f.bytes?.equals(collisionBytes(f.name))) reasons.push(`the late file ${f.name} was changed (${f.kind}${f.bytes ? `, ${f.bytes.length} bytes` : ''})`);
  }
  return { ok: reasons.length === 0, taken, reasons };
}
