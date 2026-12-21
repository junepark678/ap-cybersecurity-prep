# 0003: Versioned exam plan

- Status: accepted (2026-12-21), issue #337
- Applies to: versioned exam packages, attempts, exports and the shared exam engine
- Room: clean
- Authors: Claude Fable 5.2 and GPT-6.3 Astra answered independently; the orchestrator (Claude Opus 5.5) reconciled them.

## Summary

Freeze the existing v1 Cybersecurity package and persistence contract, add a v2 plan contract, and serve both through one engine. The v1 adapter is an in-memory legacy lens; legacy snapshots and exports continue to serialize as v1. Plans are finite ordered slots with explicit modules, skippable breaks and two-way routes. Stable semantic IDs distinguish content from repeated display labels. Routing uses isolated minimal keys after a source module locks, and commits durably before the selected module opens. The package contract supports offline files and the Linux x86-64 AppImage, keeps practice breaks skippable, embeds no Desmos or online assets, adds no symbolic algebra, and makes no official score claims. The study and release guardrails in #1 and the room protocol remain in force.

## 1. Version boundary and legacy lens

**Ruling.** Existing Cybersecurity packages stay `schema_version: 1`; their schemas, package data, storage keys, `apcy-attempt` v1 exports, five recorded exam hashes and `tools/apcy/package.py` hash recipe remain unchanged. Adapt v1 into the shared plan model in memory. Serialize those attempts and exports back as v1. Only v2 packages create v2 snapshots and exports.

**Reason.** Existing releases remain byte-comparable and have no migration write path to roll back. Compatibility costs two serializers behind one engine; #340 owns persistence, while #344 and #409 own compatibility evidence.

## 2. Stable identity and labels

**Ruling.** Use lowercase kebab-case IDs for program, edition, form, module and item. Catalogue identity is the program/edition/form tuple. `cyber/1` is the legacy lens identity; `exam-N` remains reserved for legacy forms. Module IDs are unique in a form; `I` and `II` are reserved for the lens. An item belongs to one module and its ID is `<form>-<module>-qNN`. State, annotations, eliminations and criteria use semantic item IDs in attempt/module scope. Display question numbers and labels are presentation values and may repeat across modules and branches. The lens preserves existing item IDs such as `exam-1-q07`; response-part IDs retain the existing section-II identity.

**Reason.** Today, state is keyed by numeric question number and phases hard-code I/II, so repeated labels collide unless identity is separated from display. #338 owns schemas and validation; #339 owns engine state identity; #341–#343 own display migration.

## 3. Content and profile

**Ruling.** The closed item-kind union is `choice`, `numeric`, `typed` and `paper`. Typed responses retain `ResponseDoc`; numeric input is stored verbatim and paper work has a completion flag. Profile owns option counts, taxonomy, counts, scoring and permitted policies. Scoring is the closed enum `cyber-70-30`, `raw-tallies` or `weighted-rubric`.

**Reason.** The typed kind preserves the current response representation while the closed set lets validators reject unsupported content and scoring. #338 owns the contract and #358/#371 own certified profile behavior.

## 4. Plan shape and reachability

**Ruling.** A plan is a linear sequence of `module`, `break` or `route` slots. A route immediately follows its source module and contains `lower` and `upper` alternatives. Cycles cannot be expressed. Every module and item must be reachable and used exactly once; alternatives are explicit and all route paths terminate. Breaks are always skippable. A module declares minutes, directions, review scope, `includes` of earlier modules, and tool policy.

**Reason.** The slot list expresses both fixed and adaptive forms without a general workflow language. The validator rejects orphan/unreachable modules, duplicate use and malformed paths before release. #338 owns validation and #339 owns transitions.

## 5. Module tools and reopening

**Ruling.** A module declares `tools.calculator: {mode, onEnter}` where mode is `off`, `scientific`, `graphing` or `switchable`, and `onEnter` is `keep` or `clear`; it also declares `reference: boolean`. A later module may list earlier module IDs in `includes`. Included prompts are read-only, under the including module's clock and tools.

**Reason.** Access follows the active module's policy. The spelling `off` is the reconciled v2 value. Whether BC uses `includes`, and its real calculator boundaries, remain unsettled pending certified spec issue #353. #350 owns resets; #338 owns schema validation and #339 access checks.

**In a sitting (#377).** `reference: true` draws the Reference button and nothing else draws it, so a Reading and Writing module, a break and every legacy Cybersecurity sitting have no Reference control, sheet or focus stop. Reference opens the sheet as a non-modal panel docked at the left of the content band, in its own layer and focus region; the band narrows by its width, so in a window of at least the frame's floor plus the sheet (1280 px) the calculator stays docked at the right and the question stays whole between them. In a narrower window the open sheet floats a docked calculator at the band's right, without Dock and without saving that place, so the 960 px floor and every header and footer control hold; it docks again when the sheet closes. A floating calculator never lies over the sheet: its layer starts at the sheet's edge, so a box over the sheet moves beside it and one clear of it keeps its place. Expiry and a confirmed finish withdraw the sheet with the calculator, ahead of any save. After expiry it stays withdrawn while a failed save waits for Retry; a confirmed finish whose save fails does not take effect, so the student stays on the part and its Reference and Calculator buttons come back, with Retry in view. Whether the sheet is open is the window's view of one part, like the calculator's place: it stays open from prompt to prompt, closes when the part ends, at a break, a pause or leaving, and is never saved, so it cannot cross attempts. The sheet's formulas, words and figures are the project's own (`app/src/text/reference.ts`, `app/src/assets/own/reference/`), and its list of rules is the certified one in [the SAT blueprint](../../specs/sat/blueprint.md#math-reference-content).

## 6. Routing data and score

**Ruling.** Ship plan, per-module questions, minimal route-key assets and per-module answer assets as separate classic-script assets. A route rule is `{kind: "min-correct", v: 1, threshold}`. Blanks count wrong and pretest items are excluded. Reject threshold 0 or a threshold greater than the source's scorable item count. Alternatives for one route must match in minutes, item count and tools. The profile selects one of the closed scoring values in §3. For Math student-produced responses, routing v1 compares against listed forms. #372 replaces it with the shared response grader.

**Reason.** Only routing needs keys before results, and the rule is deterministic and versioned. The Python validator in `tools/` is authoritative at compile time; the app loader mirrors the same rules defensively at load time. #338 owns both validators; #339 owns route evaluation; #371 owns certified thresholds in the [sat/1 profile](../../profiles/sat/README.md).

## 7. Durable route commit and access

**Ruling.** Lock the source module, persist `routePending`, load only its matching route keys, compute the route, then durably checkpoint the selected branch and rule version before opening the next module. Persist the branch and rule, with the correct and scorable counts for SAT local practice. If a crash leaves the source locked with no decision saved, restore evaluates those immutable responses and completes the pending commit. Once the decision is durable, restore uses it without evaluating again. Retry a failed key load while retaining the lock. Discard temporary routing keys and response copies at commit. Never inject an unselected branch's question or answer assets, and never put its item IDs in the attempt. Explanations load only at results and only for visited modules.

**Reason.** Durable ordering prevents a crash or retry from changing a student's path. Offline separation prevents accidental exposure but cannot guarantee secrecy. #339 owns transitions/access and #340 owns persistence. Existing v1 answer data already contains explanations in its answers package and is loaded under its legacy results flow; the new separation governs v2 assets.

## 8. Hashes and exact compatibility

**Ruling.** Preserve all v1 hashes exactly. A v2 hash is existing canonical JSON plus SHA-256 over the complete compiled semantic package, excluding its digest and administrative metadata; include resolved assets, profile and rule versions, every route alternative, keys and thresholds. Restore and import require exact identity and hash compatibility. Reject mismatches and unknown versions without replacing existing work.

**Reason.** A semantic hash makes changes to hidden branches and routing rules visible to compatibility checks. #338 owns hash construction; #340 owns snapshots/exports and rejection behavior; #344/#409 own proof. Legacy records remain v1 on write per §1.

## 9. Three required fixtures

**Ruling.** Maintain these synthetic contract fixtures:

- `exam-1`: legacy lens fixture with existing item IDs, 60 choices in 80 minutes, a 10-minute skippable break, 50-minute typed section, 14 decisions and `cyber-70-30`; retain its recorded hash.
- `fx-paper4`: four modules of 62/38/30/60 minutes, calculator `off`/`graphing`/`graphing`/`off`, with a break after module two; earlier paper prompts are included read-only in the final module while that module's disabled calculator policy applies.
- `fx-branch`: `r1 → r2-lower | r2-upper → break → m1 → m2-lower | m2-upper`; alternatives route by threshold 2 of 3 scored items. Two correct selects `upper`, one selects `lower`; blanks are wrong and pretest is excluded. All four paths cross the inter-section break; omit unvisited items from diagnostics.

These timings, routes and policies are synthetic and provisional; the real BC calculator policy remains unresolved until #353, and #366 certifies real formats.

**Reason.** The fixtures cover legacy, paper/reopening, and branching contracts without asserting unverified real exam structure. #338 owns fixtures and validation; #353/#366 own certification.

## 10. Rejection contract

**Ruling.** Reject duplicate IDs in scope, duplicate module/item use, orphan or unreachable modules/alternatives, cycles, skipped slots, incomplete/overlapping branches, threshold 0 or above scorable count, a route source containing `typed` or `paper`, alternatives with different minutes/item count/tools, an `includes` target that is a route alternative (`lower`/`upper`), a later module or an unknown module ID, unknown policies or calculator modes (including `cas`), `schema_version: 3`, keys inside question assets, mismatched keys or hashes, a snapshot in a branch without a committed route, and regressing locks. Import rejection preserves existing work. An invalid fixture form alone becomes unavailable.

**Reason.** These checks keep plans deterministic, prevent premature answer-key access and avoid destructive import behavior. #338 owns package validation; #339 owns runtime invariants; #340 owns safe import/restore.

## 11. Invariants, consumers and owners

**Ruling.** The following invariants govern implementation. The issue named in each row owns the rule; consumers must preserve it.

| Rule/invariant | Affected consumers | Owner |
|---|---|---|
| v1 bytes, hashes and exports remain v1; v2 exact identity/hash | package compiler, loader, persistence, import/export | #338, #340; evidence #344/#409 |
| IDs are semantic; labels may repeat | schemas, validator, compiler, engine, annotations, screens | #338, #339, #341–#343 |
| Closed kinds, profile scoring and valid linear reachability | validator, fixtures, engine | #338, #339; certification #358/#371 |
| Active module controls clock, review and tools; included prompts read-only | engine, timer, renderer | #338, #339, #350 |
| Route uses minimal keys only after lock; commit before transition; no rescore | loader, engine, persistence, restore | #338, #339, #340 |
| Unselected branch absent; explanations only at results for visited modules | asset loader, diagnostics, results | #338, #339, #341–#343 |
| Every rejection is deterministic and preserves prior work | validator, importer, recovery UI | #338, #340 |
| Synthetic fixtures test decisions and four paths, not certified real formats | fixture compiler and release gates | #338; #353/#366/#371 |

**Reason.** Naming consumers and owners makes the architectural constraints actionable across parallel implementation issues rather than leaving the ADR as a data-format description.

## 12. Supported and rejected walkthroughs

**Ruling.** Supported: an `exam-1` attempt saved at Section I question 12 resumes at `{module: I, index: 11}` with the same deadline and hash. Its next save remains a v1 snapshot/export.

Rejected: copy `fx-branch` and set threshold 5 when the source has 3 scored items. Validation rejects that form; only that form is unavailable, and existing saved work is retained.

**Reason.** The first case proves legacy position, timer, hash and write-back compatibility. The second exercises the threshold bound and failure containment. #338 owns the rejection; #340 owns persistence behavior.

## 13. Legacy assumptions and Cybersecurity effect

**Ruling.** The current implementation assumes exactly two sections (`I`/`II`), numeric question numbers as keys, a fixed legacy package shape, and a fixed legacy hash recipe. `ResponseDoc` is the typed response shape. Its generated package keeps answer keys, explanations, alignment and scoring under one `answers` object, while question-only data is separate. Legacy `exam-1` therefore remains fixed-section, uses existing IDs/numbers and 70/30 scoring under the lens; it does not gain branching or new serialized IDs. V2 removes the two-section assumption only for newly versioned plans.

**Reason.** At the pinned code, `SectionId`, `Phase`, and `SavedAttempt` encode I/II and number-keyed questions [session.ts:2,10-18,61-75]; `newAttempt` indexes choices by `q.number` [commands.ts:17-31]. The package builder emits fixed `section1`/`section2`, puts answers together, and hashes item, FRQ and selected manifest material [package.py:92-115,124-138,161-220]. The import path requires exact exam hash [engine/index.ts:155-164]. The existing Cybersecurity example consequently stays hash-stable and legacy-shaped. #338/#339 own the new contract and engine; #344/#409 own migration evidence.

## 14. Decision and assumption table

| Decision or unresolved assumption | Status | Evidence / consequence | Owner |
|---|---|---|---|
| Stable program/edition/form/module/item IDs; repeated labels | decided | §2; legacy number-keyed state is the collision risk | #338/#339 |
| Alternatives and finite linear slot plan | decided | §4; orphan, duplicate and invalid path rejection | #338/#339 |
| v1 legacy lens and v1 write-back | decided | §1; no migration write; old hashes remain fixed | #340, evidence #409 |
| `typed` and `ResponseDoc` | decided | §3; preserves existing typed response representation | #338/#341–#343 |
| `includes` read-only scope | decided | §5; governed by later module clock/tools | #338/#339 |
| `includes` target validation | decided | §10; reject route alternatives, later modules and unknown module IDs | #338 |
| BC use of `includes` | unresolved | Depends on certified BC contract; do not infer a route | #353 |
| Calculator/reference policies | decided for contract | §5 field shape; active module governs access | #338/#339/#350 |
| BC calculator boundaries | unresolved | Await certified BC specification | #353 |
| Minimal keys, threshold rule and durable commit | decided | §§6–7; crash restore cannot rescore | #338/#339/#340 |
| Real routing thresholds | unresolved | Synthetic 2/3 only in `fx-branch` | #371 |
| Whole semantic v2 hash | decided | §8; includes resolved assets and every alternative | #338 |
| Three fixtures and expected behaviors | decided | §§9,12; synthetic values remain provisional | #338/#353/#366 |
| Import/version/mismatch/route and unknown-policy rejection | decided | §10; rejection preserves existing work | #338/#340 |
| Existing Cybersecurity assumptions/effect | decided | §13; fixed I/II, numeric keys and 70/30 remain v1 | #338/#339 |
| Migration proof at each legacy phase | unresolved | Contract choice is v1 round-trip; empirical evidence remains pending | #344/#409 |
| Offline, skippable breaks, no Desmos/API/online assets, no symbolic algebra/official score claims | decided constraint | Summary; applies to every consumer and release artifact | #1 and room protocol; #338–#340 |

**Reason.** The table distinguishes binding contract decisions from evidence or certification still pending. Unresolved rows are not permission to choose implementation-specific real exam behavior.

## 15. Reconciliation of independent answers

| Ruling | Losing alternative | Reason |
|---|---|---|
| D1: legacy snapshots and exports round-trip as v1 | Fable: migrate on read and write v2 | No migration write path; preserves byte-comparable #409 baseline |
| D2: linear `module`/`break`/`route` slots | Astra: stage transitions `next`/`route`/`finish` | Same semantics; slots are simpler to write and validate |
| D3: item kind is `typed` | Fable: `text` | Keeps existing `ResponseDoc` |
| D4: earlier modules listed in `includes`, read-only | Astra: allowed earlier prompt IDs | Module reference is compact and explicitly scoped |
| D5: durable pending-route sequence, storing `{branch, rule}` | Fable: compute then store branch/rule without explicit pending checkpoint | Durable checkpoint and retry avoid crash ambiguity and rescore |
| D6: versioned `min-correct` rule and matching alternative minutes/count/tools | Astra: general k-of-n phrasing | Fable's explicit rule record is versioned and validator-ready |
| D7: profile uses closed scoring enum | Astra: profile-owned score provider | Closed values are bounded and testable |
| D8: canonical JSON/SHA-256 over full compiled semantic package | Fable: profile, plan, branches, keys and thresholds | Astra wording also captures resolved assets and rule versions |
| D9: `exam-1`, `fx-paper4`, `fx-branch` with reconciled values | Fable: `fx-mini`/`fx-paper4`/`fx-branch`; Astra: `fx-paper`/`fx-route` | Preserves required legacy fixture and uses the specified reconciled fixtures |
| D10: Fable tool field with calculator mode `off` and `reference` boolean | Astra: mode/reset policy plus reference availability | Keeps the explicit `onEnter` shape and adds reference access |

**Reason.** The orchestrator's D1–D10 rulings are binding wherever the independent proposals differ; this section records the discarded alternative and rationale for each.
