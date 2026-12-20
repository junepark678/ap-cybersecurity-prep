# Council review: exam-4, Opus round 5

## Header

| Field | Value |
|---|---|
| Exam | `exam-4` |
| Stage | `opus` |
| Round | 5 |
| Reviewer model | `claude-opus-5-5` |
| Date | 2026-12-20 |
| `exam_hash` | `e202cfedb185ae1a90be83d6092b34eb0087c0e4f82de4b2a49902baca559e28` |
| `frq_hash` | `e291c654043f578ad28cae33e1e8f30ed6518f0e692d532f143e985e55e57fba` |
| Source commit | `bdc6fc26a2d5df5c713ae81d2d17438867c9b6d8` on `fix/319-exam4` (issue #319). The content commits are `5c00b613` and `df8a33b5`; `afc3d806` and `bdc6fc26` add only Astra's reports, hashes and ledger rounds. |
| Scope | `changed` (ruling R16): item `frq`. Criteria 1–9 and Overall. Criterion 8 covers `section-ii.pdf` pp. 5, 17, 18 and 19 and `scoring-guidelines.pdf` pp. 6, 7 and 8. |

At this build, `uv run apcy council next exam-4` returned:

- stage `opus` and scope `changed`, with the single item `frq`;
- criteria 1–9 and Overall;
- `criterion_8.scope: changed`, with the seven pages listed above;
- no removed pages and no unresolved findings.

`council status exam-4` shows Astra satisfied at this `exam_hash` (round 9), so the stage order of P5 holds. The compiled `build/exam-4/hashes.json` is byte-identical to `reviews/exam-4/hashes-astra-r9.json`. Its exam, manifest and FRQ hashes match `exams/exam-4/README.md`. All 60 Section I item hashes equal the hashes of my earlier Opus full solves, so only the FRQ changed.

### Build and solve order (P7–P11)

1. I checked out `bdc6fc26` on branch `review/e4-opus-r5`. I ran `make setup`, then compiled and rendered exam-4 in the Debian TeX container (`render-container.sh`). The render check reported 0 failures. I built the bundle with `uv run apcy council bundle exam-4 --stage opus`.
2. I read the whole of `section-ii.pdf` (pp. 1–19) from the bundle booklet. I wrote my own response to all 14 FRQ subparts, A(i) to E(iii), because a changed FRQ needs a full re-solve (P31).
3. I saved `build/review-bundle/exam-4/opus/solve-table.yaml` with my FRQ responses and `full_solve: true` (sha256 `958e38453c2cbcdd591a0cb43dc31885cee0608aee468db58433ccac2531e256`), and kept a copy in my scratchpad.
4. Only after that did I open these, and I changed no solve afterwards:
   - `scoring-guidelines.pdf`;
   - `exams/exam-4/frq.yaml`;
   - the drafter summary for #319;
   - Astra rounds 8 and 9;
   - my round 4 report;
   - the ledger.
5. `reviews/exam-4/disputes.md` does not exist. I have no open or disputed Opus findings on this exam.

## Solve table

Section I is out of scope. The 60 items keep my earlier Opus full solves at unchanged hashes (P34), and all of those agreed with the key.

| Part | Points | Before guidelines | After guidelines | My response (saved before the key) | Verdict | Findings |
|---|---|---|---|---|---|---|
| A(i) | 1 | 1/1 | 1/1 | Evil twin. Radio 02:b3:5e:72:1d:44 broadcasts Cairnpath-Field in S1 row 4 (or 7). S2 row 1 registers that name only for 02:54:c1:00:0a:01, and the crew installed no spare. | agree | - |
| A(ii) | 1 | 1/1 | 1/1 | Two different identifiers advertise Cairnpath-Field in the same snapshot, at 13:02:10 (rows 3 and 4) and 19:02:10 (rows 6 and 7). One radio changing channel keeps one identifier and appears once per scan. | agree | - |
| A(iii) | 1 | 1/1 | 1/1 | Rescan repeatedly through the stay, at regular intervals and each routine check, not only at setup and pack-up. Each time, compare every broadcast's name and identifier with S2 and flag an unregistered identifier, or two identifiers, for Cairnpath-Field. | agree | - |
| B(i) | 1 | 1/1 | 1/1 | Offline dictionary attack. S4 row 4 shows the candidates came from a published word list. Row 5 shows each digest was computed during the run, with no precomputed table. | agree | - |
| B(ii) | 1 | 1/1 | 1/1 | The guesses were compared with the copied file on outside equipment (rows 1 and 5) and never reached the laptop's sign-in, so there was nothing to log and no lockout. | agree | - |
| B(iii) | 1 | 1/1 | 1/1 | (a) a per-password salt answers the unsalted digests in row 2. (b) a 14-character minimum excludes the 6–8 letter words that row 3's policy allowed and row 6 matched. | agree | - |
| B(iv) | 1 | 1/1 | 1/1 | Store the SHA-256 digest, hash the typed password and compare. A one-way digest gives no password. Only the three passwords on the word list were matched; ealto, phan and lreed were not. | agree | - |
| C(i) | 1 | 1/1 | 1/1 | kfoss and ealto through the group (fieldops, r--). phan, lreed and camptech through others (r--). All five go beyond row 11, which allows the sole custodian. | agree | - |
| C(ii) | 1 | 1/1 | 1/1 | `chmod 600 survey.key` | agree | - |
| D(i) | 1 | 1/1 | 1/1 | survey.key is the private key matching the public key HQ encrypts with. Any reader can decrypt the assignments. | agree | - |
| D(ii) | 1 | 1/1 | 1/1 | Subject sarlen, object survey.key, operations read and write. Reason: Sol opens assignments and maintains the key (rows 11 and 13). Kenji's bearing and site checks need no key, so kfoss gets none. | agree | - |
| E(i) | 1 | 1/1 | 1/1 | S5 row 6 (TCP 4443 to 203.0.113.146, ALLOW). Rule 130 let it through. The port field differs: 4443 against the 443 in S6 row 7. | agree | - |
| E(ii) | 1 | 1/1 | 1/1 | Rule 130 keeps Allow, 10.54.20.15, 203.0.113.146, Outbound and TCP, and its port changes from 4443 to 443. Rules 110, 120 and 190 are unchanged. | agree | - |
| E(iii) | 1 | 1/1 | 1/1 | Yes, the clock stays synchronized. S5 rows 3 and 10 show UDP 123 to 10.54.0.1 allowed under rule 120. Row 9 to 10.54.0.2 fell to rule 190. Add no allow: S6 row 6 authorizes only 10.54.0.1, and all other outbound traffic must be denied. The clock setting could drop 10.54.0.2. | agree | - |
| **Total** | 14 | 14/14 | 14/14 | | | |

### Recomputation (P12)

I replayed the printed S6 table by first match for every S5 row:

- Rows 1 and 8 (UDP 53 to 10.54.0.1) are allowed by rule 110.
- Rows 3 and 10 (UDP 123 to 10.54.0.1) are allowed by rule 120.
- Rows 2, 4 and 5 (TCP 443 to .146) match no allow and are denied by rule 190.
- Row 6 (TCP 4443 to .146) is allowed by rule 130.
- Row 7 (TCP 21 to .150) and row 9 (UDP 123 to 10.54.0.2) are denied by rule 190.

Every ALLOW and BLOCK tag in S5 agrees with the table. Row 6 is the only permitted connection outside the three services. Both `frq.firewall-verdict` hooks match my replay: allow for E(i) and deny for E(iii).

I then applied each E(ii) example to the table:

- **Earn examples.** All three leave exactly UDP 53 and UDP 123 to 10.54.0.1 and TCP 443 to .146 ahead of the deny. Example 3's rule 105 restores DNS before rule 190.
- **No-earn examples.** Each of the four fails as labelled:
  - rule 130 kept, so 4443 still passes;
  - ALL ports;
  - the upload allow as rule 200, behind the deny;
  - rule 110 removed, so DNS is lost.

Finally, `chmod 600` on `-rw-r--r--` gives `rw-------`, and so do `go-r` and `u=rw,go=`. `640` leaves group read.

## Scores

| Criterion | Score | Findings that lowered it |
|---|---|---|
| 1 Item correctness | 100 | - |
| 2 Framework alignment and calibration | 100 | - |
| 3 Distractor quality and answer spotting | 100 | - |
| 4 Novelty and leakage | 100 | - |
| 5 Whole-exam construction | 100 | - |
| 6 FRQ and scoring guidelines | 100 | - |
| 7 Diversity inside the exam | 100 | - |
| 8 Presentation | 100 | - |
| 9 Other findings | 100 | - |
| **Overall** (minimum of 1–9) | **100** | - |

### Basis for each score

**C1 (100).**
- My saved responses earn every point under the guidelines, before and after reading them.
- The facts in S5, S6, the prompts and the model responses are true of the printed scenario.
- The S5 timeline holds together. The upload tries at 08:02:12, 08:03:12 and 08:05:12 are three failures "in the next three minutes". The fallback port try follows one second later. HQ received nothing because 4443 is not the upload service. The technician's lookup and clock check are rows 8–10.
- The addresses 10.54.0.1, 10.54.0.2, 203.0.113.146 and 203.0.113.150 all lie in exam-4's registered blocks.
- `apcy verify exams/exam-4` reports 11 script-verified and 49 conceptual items. `apcy frq check` reports 3 script-verified and 11 judgment-only points. E(ii) is rightly `kind: none`, because a valid answer can take several forms. Its examples are nonetheless replayed in `tests/test_exam_4_evidence.py`, which passes 31 tests.

**C2 (100).**
- All three subparts trace to LO 4.3.D ("Configure traffic rules for an individual host"):
  - EK 4.3.D.2 (ACL, first match) for the replay;
  - EK 4.3.D.3 (outbound restriction, block unneeded services) for E(i) and E(iii);
  - EK 4.3.D.4 (filter by address, port and protocol) for the port field and the destination test.
- All four EKs are `taught`.
- The table ends in an explicit rule 190 deny, so the open point on 4.3.D.2 (no stated default action) is never needed.
- Skills fit the tasks:
  - E(i) and E(iii) are 2.C. Each assesses what the rule set actually permits or blocks.
  - E(ii) is 2.D, putting a mitigation in place.
- The verbs Identify, Describe and Explain match what each prompt asks.
- The clean index files are unchanged since their certified commit `13f1685` (wall log).

**C3 (100).**
- The FRQ has no options. The no-earn rules name the plausible errors:
  - a blocked upload row, or rule 190 or the destination, in E(i);
  - a kept rule 130, an ALL widening or an allow behind the deny in E(ii);
  - a predicted outage or an allow for 10.54.0.2 in E(iii).
- No prompt cues its answer. E(i) does not name the field. E(iii) names row 9 but not the server that keeps time working.
- `apcy keys check --complete` is ok, and `apcy lint style` warns only on fixtures.

**C4 (100).**
- `apcy dupes` reports 385 items and 70 FRQ parts, with 0 failing, 0 waived, 0 reported and 0 leak candidates. I read both `build/dupes.md` and `build/leaks.md`.
- The Section I firewall-adjacent items ask different decisions:
  - Q15 asks which record shows past refusals;
  - Q19 compares stateful and stateless inbound policy;
  - Q38 sets an inbound source range (3.4.D).
- None of them gives away Part E, and Part E gives none of them away.
- Within the FRQ, E(i) names the faulty field and E(ii) then corrects it. This is the intended diagnosis-to-remedy step. E(ii) is still scored on the whole resulting table, and E(iii) needs neither of them.
- The fingerprints describe the parts as written:
  - E(i) locate / incorrect-service-port / cross-source-match / forward;
  - E(ii) construct / approved-destination-service / table-row / remedy;
  - E(iii) predict / unlisted-time-server-rejection / table-row / consequence.
- The E(iii) concept change is mirrored in `blueprints/exam-4.yaml` and `blueprints/frq-matrix.yaml`. The freeze test passes on the new hashes. The firewall failure `incorrect-service-port` appears only in exam-4's matrix row, and no stale reference to the old concept remains in tracked files.

**C5 (100).**
- I re-read Section II in full. I searched Section I's text at this build for any overlap with Part E. Section I is unchanged since my earlier full reads.
- Part E keeps 3 points, and the FRQ keeps the 3/4/2/2/3 split and 14 points, matching the plan.
- Section II now spans 19 pages and the scoring guidelines 8 (up from 7).
- `exams/exam-4/README.md` matches the build: the reading load is 6,448 words and the time estimate 4,048 s, both unchanged, and the hashes are correct. `tests/test_exam_readme.py exam-4` passes.
- The Section II reading load stays inside the 1,600–2,400 band. The prompts come to 555 words, the same as the drafter's count. My rough source count (1,265) is close to the drafter's 1,295.
- Gates:
  - `apcy blueprint check`: ok (5).
  - `apcy blueprint conform --complete exams/exam-4`: ok.
  - `apcy keys check --complete exams/exam-4`: ok.
  - `apcy validate exams/exam-4`: ok.
  - `apcy compile exams/exam-4 --check`: ok.
  - `apcy frq gate`: all FRQs pass.

**C6 (100).**
- Every scored behaviour is asked for in the printed prompt:
  - E(i) asks for the row, the rule and the field;
  - E(ii) asks for the rule number and fields, or the fields kept;
  - E(iii) now asks for supporting evidence (astra-r8-02).
- The cited evidence rows hold their evidence: S5 rows 3, 6, 9 and 10 and S6 rows 1–7.
- The model responses earn their points. Every earn and no-earn example falls on the stated side under my replay.
- The notes keep the three criteria independent. The E(iii) note pins rule 120 to its printed number even when E(ii) renumbers, and E(ii) scores the permitted set rather than surviving rule numbers (astra-r8-01).
- The C(ii) Write part is unchanged and verified by `frq.chmod-result`.

**C7 (100).**
- Part E now asks three different decisions:
  - E(i): find an over-permission;
  - E(ii): rebuild the table to the exact service set;
  - E(iii): predict a service outcome and judge that a denial is intended.
- E(iii) no longer repeats E(ii)'s repair, so the repeated-work run of the old chain is gone.
- Across the FRQ, each part uses a different source and decision kind:
  - A: wireless;
  - B: password;
  - C and D: permissions and custody;
  - E: firewall.

**C8 (100).**
- I viewed all seven scoped pages at 150 dpi (1241×1754 PNG):
  - `section-ii.pdf` p. 5: S5's ten wrapped events and both S6 tables, with row and rule numbers and the closing policy paragraph, fit with no clipping.
  - pp. 17–19: each shows its subpart heading, verb, point value, full prompt and ruled response area.
  - `scoring-guidelines.pdf` p. 6: D(ii) and E(i).
  - p. 7: E(ii), with three earn and four no-earn examples, evidence and scorer note.
  - p. 8: E(iii).
  - Labels, examples and notes stay with their criteria, clear of the footers.
- Against my round-4 inventory, exactly these seven pages changed digest. Scoring guidelines p. 8 is new, and no page was removed.
- The current 69-row `pages.json` equals Astra round 9's inventory. The counts are 22, 19, 1, 2, 16, 8 and 1.

**C9 (100).**
- Under step 4a, I did not run `make check`. No `verified-content` or `verified-guard` status is published yet on `bdc6fc26` or on the content commit `df8a33b5`; both status lists are empty. I therefore cite the drafter's result in the #319 summary: `make -k check` exit 0, pytest 5,006 passed and 29 skipped, with guard, study, content lint and council check passing. The orchestrator confirms the statuses before merge.
- `make setup` ran cleanly.
- Every `apcy` command in `exams/exam-4/README.md` passed:
  - validate, verify (11/49), blueprint conform, keys check and compile `--check` are all ok;
  - `tests/test_exam_readme.py exam-4` passes.
- `apcy registry check`, `apcy lint safety` and `apcy lint style` pass, and the style lint warns only on fixtures.
- Targeted tests pass: `tests/test_exam_4_evidence.py` (31) and `tests/test_blueprint_freeze.py` (1).
- Identifiers remain fictional. Content is defensive and introductory.

## Findings

No new findings. I have no earlier open or disputed Opus findings on exam-4: opus-r1-01 to opus-r1-03 were closed as `fixed` in round 2, and rounds 3 and 4 added none.

### Observations (no deduction)

- **E(ii) bare port edit.** The likeliest short answer is "Change rule 130's port to 443." It gives the rule number and the altered field, but it neither lists every field nor states which fields are kept, as the prompt asks. Under `e-ii-order` ("omits … fields of an added or altered rule") it earns 0. The prompt states the requirement, so I read the rule as decidable and take no deduction.
  - The notes' sentence "Rules the response does not mention stand as printed" concerns rules, not fields. A rater could still stretch it.
  - **Candidate:** add that bare form as a no-earn example, or add a note saying "only" or "keeps the rest" is enough. That would settle it.
- **Page proof.** `exams/exam-4/page-proof.md` has a "Later change" note for #53 but none for #319, whose scoring guidelines grew from 7 to 8 pages. The README points to the council reports for later page checks, and this report records the change, so nothing in the proof is now false. The drafter already lists it as a follow-up.

## Coverage

| Document | Pages | Read | Viewed at 150 dpi |
|---|---|---|---|
| `section-ii.pdf` | 19 | 1–19 (text); FRQ fully solved | 5, 17, 18, 19 |
| `scoring-guidelines.pdf` | 8 | 6–8 (Part E); A–D rules read in `frq.yaml` | 6, 7, 8 |
| `section-i.pdf` | 22 | extracted text searched in full for firewall, port, rule and time content (cross-section leakage); content unchanged and read in full in earlier Opus rounds | - |
| `answer-sheet.pdf`, `answer-key.pdf`, `explanations.pdf`, `score-worksheet.pdf` | 20 | digests unchanged since round 4; not re-viewed | - |

- **Records read after the solve:**
  - `exams/exam-4/frq.yaml`, in full;
  - the `blueprints/exam-4.yaml` and `frq-matrix.yaml` E(iii) entries;
  - `registry/scenarios.yaml` for exam-4;
  - Section I items Q15 and Q38;
  - `exams/exam-4/README.md` and `page-proof.md`;
  - `docs/drafting/README.md` (slot change);
  - the #319 summary;
  - Astra rounds 8 and 9;
  - my round 4 report;
  - the ledger.
- **Not opened:**
  - the course and exam description;
  - any discovery, screenshot or third-party material;
  - `audits/`, `bluebook-refs/` and `clones/`;
  - any later-stage report (`fable-r1.md` to `fable-r3.md`).
- **Not run:**
  - `make check` (step 4a), with the statuses still pending as above;
  - mutation or permutation sweeps;
  - the ENV-PDF `qualify-pdf.sh` step, for which the rendering container stood in.
- **Not re-solved:** the 60 unchanged Section I items, whose hashes equal those of my earlier full solves.

## Ledger entry

Appended to `reviews/exam-4/ledger.yaml`:
- `frq` at its current hash, with `full_solve: true`.
- Every score set to 100, with no findings.
- 69 `pages` rows copied from `build/exam-4/pdf/pages.json`.

The hashes file is `reviews/exam-4/hashes-opus-r5.json`, a byte copy of `build/exam-4/hashes.json`.
