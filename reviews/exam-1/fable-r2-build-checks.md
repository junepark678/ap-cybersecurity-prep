# Exam 1 verification for Fable round 2

The [final review](fable-r2.md) raised a question about the README fixture
commands under criterion 9. Both commands passed in a detached checkout of
`25e9c95d112bc289ce706cc4668f38e135cf1b46` on 2026-12-19. The checkout
excluded the comparison archive. The clean-room guard passed before the build.

* The fixture test in [the README command suite](../../tools/verify_readme_commands.py)
  ran the build and check examples with the same external fixture and study
  proofs as the [Opus rehearsal](opus-r4-build-checks.md). Only review records
  changed between the two source commits. Both scans verified 173 ZIP members,
  172 PDFs and 3,724 decoded streams. All 12 scanner tests passed.
* The print test in the same suite ran offline in the PDF image. All seven
  rendered PDFs matched the review copies byte for byte. The original
  qualification run passed 42 checks and verified 74 files. The SHA-256 of
  its checksum manifest was
  `cd65d923675d1a999963ed95ec301a1f5e0236390f6807551982afd0c0b69e2b`.
* The guard, make and offline render logs matched the build evidence supplied
  to Fable. The full suite passed 4,425 tests with 24 skips and all 22 gates.
  All four files in the pre-key freeze matched their recorded digests.

The [independent Opus supplement](opus-r4-c9.md) also confirms the missing
README evidence for its own build. Its two local directory names have been
redacted. The supplements leave the original reports and scores intact.
The fixture ZIP contained no desktop installers. Nothing was published.
