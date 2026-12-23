# ROOM-CLEAN #412 offline repeat — integrated notices

**Revision:** `7ef8eb5399d71746cd1a052c64b32c868e9567c5`

**Verdict:** PASS for the reviewed web bundle and supplied sealed desktop evidence. No actionable notice, digest, production-instruction, or relative README-link findings.

## Evidence and counts

- Candidate manifest: 320 shipped web files. All 320 files in the prepared release bundle match their declared SHA-256; zero missing, mismatched, or extra files.
- Independent `native-m2/web/dist-release`: 320 files; all match the candidate manifest byte-for-byte.
- Sealed desktop evidence identifies the same revision and AppImage target. Its `embeddedAssets` map has 281 entries, all contained in and matching the full 320-file web input: one `app.js` and 280 exam assets. The embedded map is a subset, not a complete inventory of the web input; it does not attest to fonts, CSS, HTML, or the web notice file.
- AppImage verification evidence reports zero differences for installed native files. The packaged AppImage exists and its recorded digest is present. The native payload was not extracted or independently inspected; payload-level notice completeness is therefore not newly established by this review.
- The release bundle contains four font-family OFL notices and one generated web runtime notice file. The generated notice file digest matches in both web bundles. Source notice documentation lists the reviewed runtime packages and app fonts; the integrated review also records print-font and native notice coverage.
- Relative links in root and app READMEs resolve: 44 links checked, zero broken. The app guide labels the AppImage as internal and distribution approval pending, while describing the release build command and requirements.

## Commands

Read-only local checks used Python `pathlib`, `json`, `hashlib`, and `re` to compare every candidate digest with the prepared and independent web bundles, compare embedded asset digests and set inclusion, count web/font notice files, and resolve relative Markdown links in `README.md` and `app/README.md`. Inspected `docs/verification/integrated-notices.md`, `NOTICE.md`, `README.md`, and `app/README.md`. No installs, builds, network, app launches, or product edits.

## Gaps

The sealed evidence supports the AppImage-level hashes, inventory, and recorded zero-difference comparison, but this repeat did not inspect extracted native payload bytes or individually re-audit every native package notice. Embedded evidence covers 281 assets, whereas the full shipped web input contains 320 files.

**Signed:** Codex review sub-agent
**Date:** 2026-12-24
