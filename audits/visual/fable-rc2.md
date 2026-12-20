# rc-2 delta re-audit: app strings (Fable, dirty room) (#101)

Room: ROOM-DIRTY-AUDIT. Read-only comparison of the user-visible strings that
changed between the base and the audited commit with the reference materials.
Nothing in the product was changed. Whether any similarity below is lawful is
the owner's decision; this report gives facts, measurements and classes only.

Our text is quoted freely. Reference text appears only as shared fragments of
at most 12 words. No reference image was copied anywhere, and none is in this
report.

## Result in brief

| Severity | Count | Classes |
|---|--:|---|
| blocking | 0 | – |
| should-review | 0 | – |
| note | 2 | generic text unchanged in class; reference corpus rebuilt |

- Five strings changed, all in `app/src/text/catalogue.ts`. **None is classed
  too close.** Four are original and one is generic.
- **rc-1 finding F-01 (blocking, autosave caption) is resolved.** Content
  overlap with the reference caption fell from 1.00 to 0.00 and the ratio from
  0.86 to 0.26. The old caption's noun, verb and adverb are gone from the
  caption and from the two spec statements of its function.
- Mark search over every changed file: no hit.

## 1. Header

### 1.1 What was audited

| Item | Value |
|---|---|
| Repository | `junepark678/ap-cybersecurity-prep` |
| Audited commit | `d598909801a5a26adf756d07d6b09a9ea52c7618` (`integrate/rc2`) |
| Base | `7d99232099c106c4e770f6740fe7d392dbb2a47d` |
| Branch of this report | `audit/rc2-fable`, created at the audited commit |
| Scope | every changed string in `git diff 7d99232 d598909 -- app/src`. One file changed there, `app/src/text/catalogue.ts` (5 lines). The four documents that quote the caption were also read: `docs/app/editor.md:58`, `specs/ui/decisions.md:191`, `specs/ui/flow-tools-section-2.md:291`, `specs/ui/requirements-flow.yaml:2149–2150`. |
| Fix issues checked | #316 (caption, merged as `cadeab5d`); #325 (four catalogue sentences, merged as `61a2bda7`) |
| Audit date | 2026-12-20 |

### 1.2 HEAD before and after

| Check | Value |
|---|---|
| `git rev-parse HEAD` before the audit | `d598909801a5a26adf756d07d6b09a9ea52c7618` |
| `git rev-parse HEAD` after the audit, before my commit | `d598909801a5a26adf756d07d6b09a9ea52c7618` |

HEAD did not change during the audit. The only commit on top of it adds the
three rc-2 reports.

### 1.3 References used

All references are outside the repository and were read in place.

| Reference | Path | Notes |
|---|---|---|
| Reference screenshots, 31 PNG files | `<D>/bluebook-refs/` | six captures that show sentences near the changed strings were viewed again: `official-quickstart-all-finished`, `official-ap-proctor-guide-submit-answers-home`, `ap-csp-unscheduled-break-modal`, `ap-csp-unscheduled-break`, `ap-csp-directions-open`, `official-quickstart-mc-question-timer-tools` |
| Discovery note, screens | `<D>/discovery-bluebook-ui.md` (405 lines, SHA-256 `be2fb27b…f46d78`) | read in full |
| Discovery note, flow | `<D>/discovery-bluebook-flow.md` (155 lines, SHA-256 `80a12cfb…c5f1aa`) | read in full |

`<D>` is `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad`.
No clone source was used for this area.

### 1.4 Method and parameters

The method is the text method of my rc-1 report (`audits/visual/fable-rc1.md`,
section 1.4), applied to the changed strings.

- **Strings.** Both versions of `catalogue.ts` were parsed: 587 strings each,
  5 keys changed, none added and none removed.
- **Reference corpus.** 276 reference strings: every quoted string in the two
  discovery notes plus my transcriptions of the sentences in the captures. The
  corpus stayed in scratch. See note `fable-rc2-B02` on how it differs from the
  rc-1 corpus.
- **Per string, against its nearest reference string:**
  - *run*: the longest run of consecutive words shared with a reference string;
  - *content*: Jaccard overlap of stemmed content words (stop words removed,
    numbers normalised), against reference strings of five or more words;
  - *ratio*: `difflib.SequenceMatcher` ratio on the normalised word strings.
  Normalisation: lower case, punctuation removed, curly quotes folded.
- **Classes.** *too close*: identical to a reference sentence of five or more
  words; or a shared run of six or more words holding at least two content
  words; or content overlap of 0.80 or more with a reference sentence of five
  or more words. *generic*: a shared run of four or more words, content overlap
  of 0.50 or more, ratio of 0.60 or more, or identity with a short reference
  label, where the overlap is stock functional phrasing. *original*: anything
  else. "Too close" is blocking.
- **Mark search.** Case-insensitive `College Board`, `CollegeBoard`,
  `Bluebook`, `BigFuture`, `Advanced Placement`, `apcentral`, `apstudents`;
  case-sensitive and word-bounded `AP`, `APCSP`, `SAT`, `PSAT`, `CEEB`.

## 2. Expression table: every changed string

Reference locations are line numbers in the two discovery notes; each such
line describes a caption or sentence on a named screen.

| Key and line | Before | After | Class | Run | Content | Ratio | Nearest reference | Reading |
|---|---|---|---|--:|--:|--:|---|---|
| `saveCaption`, `catalogue.ts:26` | "Your response saves automatically." | "We keep your work as you type." | **original** (was too close) | 2 ("your work") | 0.14 against a six-word sentence elsewhere in the flow; **0.00 against the reference's autosave caption** (was 1.00) | 0.55 (was 0.86) | flow note line 61 (the autosave caption); nearest by run and ratio, screens note line 28 | Different subject, verb and object, and a time clause the reference caption does not have. No content word is shared with the reference caption. |
| `completionSaved`, `catalogue.ts:173` | "Your answers are saved on this device." | "Saved your answers to this device." | **generic** (unchanged class) | 2 ("to this") | 0.50 against an 11-word sentence (was 0.50) | 0.54 (was 0.62) | flow note line 53 (what the finish screen says about where answers are held) | The three shared stems are "answer", "device" and "save", the plain words for this fact. The reference sentence is twice as long and says more. The word order changed and the ratio fell below the generic threshold; the content overlap stays exactly at it. Note `fable-rc2-B01`. |
| `attemptClockRunning`, `catalogue.ts:238` | "Its clock keeps running while you are away." | "Time left on this attempt is still counting down." | **original** (unchanged class) | 2 ("on this") | 0.11 (was 0.10) | 0.44 (was 0.47) | flow note line 40; screens note line 260 | The three-word phrase the old string shared with a note line ("clock keeps running") is gone. |
| `helpToolsBody`, `catalogue.ts:494`, second sentence | "The option eliminator lets you cross out choices you have ruled out." | "Use the option eliminator to put a line through any answer choice." | **original** (was generic) | 2 ("use the"; "option eliminator" as a tool name) | 0.18 (was 0.33) | 0.50 (was 0.61) | screens note line 137 (the tool's label and what it does) | Only the tool's name is shared. The verb phrase for what the tool does is ours. |
| `helpToolsBody`, whole string | three sentences | three sentences | **generic** (unchanged class) | 4 ("on the review page") | 0.17 | 0.37 | screens note line 194 | The class comes from the unchanged first sentence, which shares a four-word place phrase. The first and third sentences did not change. |
| `exitClock`, `catalogue.ts:584` | "The section clock keeps running while you are away, so the time you spend away comes off this section." (as at the base) | "If you leave now, the time until you resume will count against this section’s limit." | **original** (unchanged class) | 2 ("if you") | 0.21 (was 0.17) | 0.52 (was 0.45) | flow note line 41; screens note line 195 (the unscheduled-break warning) | Same fact as the reference's break warning, stated in our own sentence. Shared stems: "section", "time", "until". Below every threshold. |

Class counts over all prose strings in the catalogue, same corpus on both
sides: 234 original, 36 generic and 1 too close at the base; **235 original,
36 generic and 0 too close** at the audited commit.

## 3. rc-1 caption finding (F-01)

**Resolved.**

| Check | rc-1 | rc-2 |
|---|---|---|
| Caption text, `catalogue.ts:26` | "Your response saves automatically." | "We keep your work as you type." |
| Content overlap with the reference caption (six words, flow note line 61) | 1.00 | 0.00 |
| Ratio against the reference caption | 0.86 | 0.26 (0.55 is the highest against any reference string) |
| Longest shared run with the reference caption | 2 | 1 ("your") |
| Class | too close | original |
| Position, colour role and function | same as the reference | unchanged; a caption above the typed-response toolbar that reassures about saving is a function, and its place follows the clean spec |

Reasons:

1. The new caption shares no content word with the reference caption; the
   only shared word is "your". The
   subject is the app, the verb is "keep", the object is "your work", and the
   time clause is new.
2. The old wording appears nowhere in the tree outside `audits/` and
   `reviews/` (`git grep` for the old caption and for its first two words with
   the verb: no hit).
3. The four documents that fix or quote the caption now quote the new one:
   `docs/app/editor.md:58`, `specs/ui/decisions.md:191` (DEC-58),
   `specs/ui/flow-tools-section-2.md:291` (UI-FRQ-06),
   `specs/ui/requirements-flow.yaml:2150`.
4. The statements of the caption's function were reworded as rc-1 asked. DEC-58
   now says the caption is there "to tell students their edits are kept without
   any extra action", and UI-FRQ-06 says it "reassures students that their work
   is kept without any extra action". Neither carries the old verb or adverb.
   DEC-58 still uses "response" once, as the product's own noun for a typed
   answer in the sentence about when to write to storage; that is not the
   caption or its function.

## 4. Mark search over the changed files

| Where searched | Terms | Result |
|---|---|---|
| `app/src/text/catalogue.ts` | all | none |
| The other eight changed files under `app/` (`desktop-smoke/png-writer.mjs`, `png-writer.d.mts`, `fake-app.mjs`, `support.test.mjs`; `e2e/flow-coverage.spec.ts`; `scripts/desktop-alpine/matrix/probe.mjs`; `scripts/e2e-harness.test.ts`; `scripts/sweep.test.ts`) | all | none |
| `docs/app/editor.md`, `specs/ui/decisions.md`, `specs/ui/flow-tools-section-2.md`, `specs/ui/requirements-flow.yaml` (whole files) | all | none |
| Added lines of the whole delta under `app/`, `specs/ui/`, `docs/app/`, `study/` and `specs/framework/` | all | one hit, "(AP)" as the abbreviation of "access point" in `specs/framework/unit-1.yaml:168`; not a use of the mark, and the same abbreviation was listed at rc-1 |

No owner name, product name or mark was added by the delta.

## 5. Findings

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| fable-rc2-B01 | note | generic, text | `app/src/text/catalogue.ts:173` `completionSaved` | flow note line 53, the finish screen's sentence about where answers are held | content overlap 0.50 with an 11-word reference sentence (the generic threshold is 0.50); ratio 0.54; run 2 | The reworded sentence is still classed generic, for the same reason as before: it shares the three plain words for the fact that answers are stored on the device. That is stock functional phrasing and was classed generic at rc-1, not too close. The rewording was asked for by the code audit (#325), where it is resolved (`audits/code/fable-rc2.md`). No change is needed for this audit. |
| fable-rc2-B02 | note | method | – | – | rc-1 corpus: 120 strings, classes 242 / 28 / 1. Rebuilt corpus: 276 strings, classes at the base 234 / 36 / 1. | My rc-1 reference corpus was not kept, so it was rebuilt from the same notes and captures and is larger. It reproduces the rc-1 measurement of the old caption exactly (content 1.00 against a six-word sentence, ratio 0.86, run 2). Because it is larger, a few more unchanged strings reach the generic class than at rc-1; none reaches too close. Before and after figures in this report use the rebuilt corpus on both sides. |

## 6. Status of the filed rc-1 finding in this area

| rc-1 finding | Status at rc-2 |
|---|---|
| F-01 (blocking), autosave caption too close | **resolved** |

The other rc-1 findings in this area (F-02 to F-14) were not filed for a fix
that touches `app/src`, and nothing in the delta changes the screens, icons or
labels they concern. They were not re-examined.

## 7. What I could not do

- No screens were rendered or compared for rc-2. The delta changes five
  strings and no layout, style or artwork file under `app/src`, so the screen
  and icon tables of rc-1 were not repeated.
- No release bundle or AppImage was built or unpacked for rc-2. The mark search
  covers changed source files and added lines, not built artifacts.
- The rc-1 reference corpus could not be reused (note `fable-rc2-B02`).
- The other auditor's reports were not read.
