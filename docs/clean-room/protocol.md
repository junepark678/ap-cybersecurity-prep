# Clean-room protocol

Owned by milestone A0.1 (repository foundation). This protocol governs the rooms used to develop project materials.

## Room clauses

1. **Dirty room:** discovery agents may inspect source references and report factual findings only. They do not implement or draft project materials.
2. **Sanitizer:** sanitizers convert permitted factual findings into a clean functional specification and framework index, using original prose and excluding expressive source material.
3. **Clean room:** implementers and drafters work only from repository specifications and their general knowledge. They do not access source material, discovery notes, screenshots, or third-party clones.

Room status belongs to a session, not a person or repository. A session's allowed inputs are fixed by its assigned room.

Products are compared with originals only after they are built. These read-only comparisons are the C0 audits; auditors report findings and do not modify the products.

Reference captures supplied later belong in the dirty room only. Sanitizers update the clean specification from them, then the wall gate re-certifies it before clean-room sessions use the updated specification.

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
```

The canonical checked-in copy for byte-for-byte verification is `constraints.txt`.
