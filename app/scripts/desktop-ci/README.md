# Linux desktop verification

The [Alpine build](../desktop-alpine/README.md) is the local desktop gate.
From the repository root run `tools/desktop-linux.sh` and
`tools/desktop-linux.sh smoke`. The matrix records both AppImage digests,
screenshots, process mappings and the export evidence in the build cache.
`check-smoke.mjs` requires all 46 checks in the development smoke report.

Run `tools/desktop-linux.sh evidence "$DESKTOP"` to produce the local release
intake directory from the sealed release AppImage and its matching matrix run.

The optional Desktop workflow runs the same Linux entry point, and has an
independent Node-only job for helper and config checks. Distribution uses the
[local native verification and release trials](../../../docs/app/native-verification.md).
