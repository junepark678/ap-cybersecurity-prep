# Clean-room protocol

Owned by milestone A1 (clean specs and sanitization wall). This protocol governs the rooms used to develop project materials.

## Room clauses

**ROOM-CLEAN.** You are a clean-room agent. Work only from files inside this repository and from your own general knowledge. Do not open, search for, or fetch: the course and exam description PDF or any text extracted from it; any scratchpad discovery file; any folder of reference screenshots; any third-party exam-app clone repository or its code; the real exam app, its screenshots, its help pages or its published guides. Do not ask another agent to summarize those for you. If the repository's clean specs are not enough to do the work, stop and report the gap; do not fill it from outside sources. Use only artwork, icons and prose you create. Put no College Board, Bluebook or AP marks in app UI.

**ROOM-DIRTY-SANITIZER.** You are a dirty-room agent writing a clean spec. You may read the reference materials named in your brief. Your output crosses the wall, so it may contain only: codes and identifiers, numbers and measurements, command syntax, names of standard technologies, labels of controls that a user operates, and descriptions of layout, behaviour and flow in your own words. It may not contain copied sentences or near-paraphrases that track the source sentence by sentence, code, CSS, images, icons, logos, or instructional prose from any screen. You never edit anything outside the spec files your issue names.

**ROOM-DIRTY-AUDIT.** You are a dirty-room comparison agent. You may read both the repository and the reference materials named in your brief. You are read-only: you modify no product file, fix nothing and suggest no replacement wording. You never build, install or execute reference code. You write your report under `audits/` and nothing else. The report points to locations (our file path and line; the reference's page, question number, screen or file path) and gives similarity measurements. It quotes our text freely but never reproduces more than a short identifying fragment of the reference. Findings become new issues written in sanitized form (what to change and why, without the reference text).

Room status belongs to a session, not a person or repository. A session's allowed inputs are fixed by its assigned room.

Products are compared with originals only after they are built. These read-only comparisons are the C0 audits; auditors report findings and do not modify the products.

Reference captures supplied later belong in the dirty room only. Sanitizers update the clean specification from them, then the wall gate re-certifies it before clean-room sessions use the updated specification.

Certification is per file and per commit on `main`. Any change to a certified spec file, whether from a new capture, a gate finding, a review fix or a correction, reopens the gate for that file. Two independent certifiers re-certify the changed file at the `main` commit that contains the change. Until that certification passes, clean-room sessions must not read the changed file. They may keep using other certified files. After each certification, the orchestrator adds one row to `wall-log.md` per file and certified commit. The row names the file, the commit, the sanitizer session, both certifiers and the result. Earlier rows stay as history. Unchanged files keep their certification.

## Forbidden inputs for clean-room sessions

- The course and exam description PDF or text extracted from it.
- Scratchpad discovery files and reference screenshots.
- `bluebook-refs/` and third-party exam-app clone repositories or code.
- The real exam app, its screenshots, help pages, and published guides.

Use original artwork, icons, and prose. Application UI must not contain College Board, Bluebook, or AP marks.

## Constraints (verbatim)

```text
# User constraints (verbatim, in order received)
1. "make me prep material based on the CEB for AP Cybersecurity, and make a realistic-enough mock exam. use /kickoff and push to a private gh repo"
2. "replace luna for planning and PR management with sonnet btw"
3. "well ofc don't like copy the contents wholesale, i just want a practice exams etc"
4. "5 full exams btw, have drafting similar to the system used by /26finals-prac but have a subagent (opus 5.5) study that skill"
5. "have a few subagents make software that can mimic the actual exam software (basically it should look practically identical once i get into the exam, as much as practically practicable)"
6. "use the methodology described under 516 U.S. 233 so we don't violate copyright law, even if i choose to redistribute it in the future, and have agents afterwards conduct comparisons, but still don't actually modify anything."

# Orchestrator interpretation of (6) — clean-room protocol
- 516 U.S. 233 = Lotus Dev. Corp. v. Borland Int'l (1996), affirmed 4-4 without opinion; the reasoning is the First Circuit's (49 F.3d 807): a UI's command structure / method of operation is not copyrightable (17 U.S.C. 102(b)); expressive elements (code, artwork, icons, logos, prose) are.
- Dirty room: discovery agents that saw Bluebook screenshots, third-party clones, or CED text. They produce findings only.
- Sanitizer: writes a clean functional spec (layout, behaviors, flow, functional labels, measured values as facts) with no copied code, CSS, images, icons, logos, prose, or CED passages. Clean framework index = LO codes + own paraphrases.
- Clean room: implementers and question drafters get only the clean spec/index, and must not read scratchpad dirty files, ~/Downloads CED PDF, bluebook-refs/, or third-party clone repos. Own artwork/icons only; no College Board / Bluebook / AP marks in UI.
- Comparison agents (after building): read-only audits comparing outputs to originals (code similarity vs clones, visual/asset comparison, text overlap vs CED, question similarity vs CED samples). They report findings and modify nothing.
7. "just follow the first circuit precedent"
   -> Governing standard: Lotus Dev. Corp. v. Borland Int'l, 49 F.3d 807 (1st Cir. 1995), aff'd by an equally divided Court, 516 U.S. 233 (1996). Methods of operation (menu/command hierarchy, labels as the means of operating, layout and workflow by which a user operates the program) are not copyrightable under 102(b) and may be reproduced; literal code and expressive elements (artwork, icons, logos, screen graphics beyond the method of operation, prose, questions) are not copied. No other circuit's test is applied.
8. "practice exams should allow for skipping the break"
   -> The exam app's break screen offers a way to skip the 10-minute break and start Section II immediately (deliberate deviation from real Bluebook, where standard-time students cannot skip it).
9. "i don't want python. i want preact and something to package it into a desktop app" + "electron is fine but a better one is preferable" + "i want to piggyback off of native web frameworks" + "i don't want any python shipped. i like tauri" + "shipped to the end user"
   -> Final reading: nothing Python ships to the end user. The desktop app, its installers, its runtime and the study material contain and need no Python; build-time and development tooling (guard, gates, validators, study lint) may stay Python because it is not shipped. The exam app stays Preact. The desktop shell is Tauri 2 on the OS native webview (WebView2, WKWebView, WebKitGTK); Electron and bundled Chromium are out. CI must reject any shipped artifact that contains or requires Python.
```

The canonical checked-in copy for byte-for-byte verification is `constraints.txt`.
