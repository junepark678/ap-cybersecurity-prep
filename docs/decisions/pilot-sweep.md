# What the Exam 1 reviews tell us to check on Exams 2–5

On 2026-12-19 Astra and Fable independently searched the four drafts at
`b2470af13ef0dad59889b7bb8d09e14319bb2515`. The merged tree at
`1d846acbb3c3aba24b571e7312bb33a322df4107` is identical. Each reviewer
examined 240 multiple-choice records and 56 written scoring criteria.
The [pilot ledger](../../reviews/exam-1/ledger.yaml) records 17 fixes and one
withdrawal. The [finding list](../../reviews/exam-1/finding-classes.md)
identifies the affected questions. This decision groups findings by the
test an author can use to find the same problem elsewhere.

## Classification

Action (a) adds an automated check. Action (b) sends specific records to the
authors for a decision and any necessary repair. Each row has one primary
action. The withdrawn answer challenge stays with the related wording issue
so that the original blind answer remains visible.

| Class | Pilot finding IDs | Action and test |
| --- | --- | --- |
| A · Skill can be bypassed | astra-r1-01, astra-r1-02, astra-r1-04, astra-r4-01 | (b) Hide the exhibit or the clause requiring the skill. Try to answer by matching a name or value. Then vary one decisive field. |
| B · Incomplete risk judgment | astra-r1-03 | (b) Identify both likelihood and impact. Explain how each affects the choice. |
| C · Missing condition | astra-r2-01 (withdrawn), opus-r1-01 | (b) State the population, access condition and time to which a rate applies. Test a plausible alternative reading. |
| D · Wording reveals the answer | astra-r1-06, astra-r1-07, opus-r1-02 | (b) Mask technical evidence. Record which choices ordinary language alone selects or eliminates. Check shared exhibits as well as stems. |
| E · Unsupported claim | astra-r1-05, astra-r2-02, astra-r2-03 | (b) Trace each disputed claim to a fact. Test a counterexample with a different actor, baseline or time interval. |
| F · Tags misdescribe the work | astra-r1-08, fable-r1-01, opus-r3-01 | (b) Map a minimum full-credit answer to the planned action and each listed objective. Check for both missing and surplus tags. |
| G · One error costs two points | fable-r1-02 | (b) Write both asymmetric partial answers and carry one mistaken fact through both scoring rules. Check any declared dependency under rule 4.10. |
| H · Visible answer pattern | astra-r1-09 | (a) Add the advisory check in [#259](https://github.com/junepark678/ap-cybersecurity-prep/issues/259). |

## Decisions where the searches differed

* A classification can be part of identifying risk. For 4.1.A with 1.A,
  ask what weakness matters and how it adds risk. A device label alone
  cannot demonstrate that reasoning. For a protection item, ask what the
  mechanism protects and from whom.
* A stem can hold likelihood or harm constant. When the question calls for
  a risk judgment, the student must still use that constraint with the
  other dimension. Test whether changing the fixed fact changes the
  justification. A question explicitly asking for impact alone has a
  different task.
* Fable found no confirmed overstatement using a word search. Astra found
  possible overstatements by reading the evidence. Check those claims by
  hand. A missing event in one log does not establish that it never occurred.
  Similar limits apply to term matching for objective tags and repeated
  wording in distractors. A word match cannot decide what earns credit.
* Shared sources alone are a poor test of scoring dependence. Astra found
  shared evidence rows in 31 of 36 adjacent within-part pairs. The useful
  test is whether one interpretation necessarily earns or loses both points.
* Both searches flagged Exam 4. The whole form had 15 of each letter, but
  filtering stems to the whole word “best” left five successive Ds at
  Q36, Q45, Q51, Q52 and Q53. The judgment flag gave a different sequence
  because Q37 intervened. Check both groups separately in number order.
  Warn once per maximal run of five or more, combining identical hits.
  Under [#276](https://github.com/junepark678/ap-cybersecurity-prep/issues/276),
  swapping C and D at Q42 and Q45 broke the run and preserved the counts.
  The [key tests](../../tests/test_drafted.py) recreate the original five Ds
  and the pilot's six Cs in memory as positive controls.
  Small groups such as four figures need human interpretation.
  Neither a warning nor an absent letter authorizes changing a frozen key.

## Batch comparisons

For [P20 and P21](../drafting/review-brief.md), compare the actual firewall
failure and also record the repair. P21 tests the failure mode. A shared
repair deserves a separate check for repeated reasoning even if the failure
labels differ. Compare Exam 1 D(ii) with Exam 2 B(ii) on those terms.
Compare Exam 1 A(i), Exam 3 Q25, Exam 4 B(i–ii) and Exam 5 Q32 using the
evidence that distinguishes online from offline attempts. Opposite answers
can still use the same decision.

Keep the ransomware and monitoring-budget comparisons in [#53](https://github.com/junepark678/ap-cybersecurity-prep/issues/53). Include
Exam 3 C(i) in the malware review if its classification is scored. The
[whole-exam supplement](../../reviews/exam-1/opus-r4-supplement.md) and
[Fable report](../../reviews/exam-1/fable-r2.md) explain the competing
readings. The batch reviewers must use the final records.

This sweep changes no review brief, scoring threshold or ledger schema.

## Author follow-ups

The checks below cover 83 distinct multiple-choice records and 19 written
checks. Each ticket names the evidence to test and the strongest alternative
reading. E2 Q07 means Exam 2 question 7. For written questions the letter
identifies the part. Brackets record which search raised a question or
offered counterevidence, with A for Astra, F for Fable and AF for both.
Outside brackets the letters refer to the classes above. Rule 1.7, premise
checks, correctness and batch comparisons receive separate labels.

The first commit adding the record determines its author group. The
cluster in each plan supplies a cross-check. The search used the original
pilot snapshot. For E3 Q03 use the current private rationale from [#258](https://github.com/junepark678/ap-cybersecurity-prep/pull/258).
That edit did not change the question about impact.

| Follow-up | Author | Checks | Items, classes and sources |
| --- | --- | ---: | --- |
| [#261](https://github.com/junepark678/ap-cybersecurity-prep/issues/261) | [#25](https://github.com/junepark678/ap-cybersecurity-prep/issues/25) | 2 | E3 Q60 course wording [F], E5 Q34 D [A] |
| [#262](https://github.com/junepark678/ap-cybersecurity-prep/issues/262) | [#26](https://github.com/junepark678/ap-cybersecurity-prep/issues/26) | 2 | E2 Q07 B [AF], E2 Q42 D [F] |
| [#263](https://github.com/junepark678/ap-cybersecurity-prep/issues/263) | [#27](https://github.com/junepark678/ap-cybersecurity-prep/issues/27) | 4 | E2 Q53 A [AF], E3 Q55 B [AF], E4 Q51 B [F], E5 Q02 A [F] |
| [#264](https://github.com/junepark678/ap-cybersecurity-prep/issues/264) | [#28](https://github.com/junepark678/ap-cybersecurity-prep/issues/28) | 7 | E2 Q02 A [F], E2 Q08 A [AF], E3 Q26 D [A], E3 Q48 A [AF], E4 Q49 D [F], E5 Q21 D [F], E5 Q39 B [AF] |
| [#265](https://github.com/junepark678/ap-cybersecurity-prep/issues/265) | [#29](https://github.com/junepark678/ap-cybersecurity-prep/issues/29) | 8 | E2 Q11 D/F [AF], E2 Q16 E [A], E2 Q47 A [F], E2 Q56 A/F [AF], E3 Q23 A [AF], E4 Q06 D [AF], E4 Q15 D [AF], E5 Q46 premise [F] |
| [#266](https://github.com/junepark678/ap-cybersecurity-prep/issues/266) | [#30](https://github.com/junepark678/ap-cybersecurity-prep/issues/30) | 9 | E2 Q21 A [A], E2 Q44 B [A], E2 Q55 A [AF], E2 Q57 D [F], E3 Q03 B [F], E4 Q37 B/E [AF], E4 Q48 A [AF], E5 Q05 A [F], E5 Q15 A [F] |
| [#267](https://github.com/junepark678/ap-cybersecurity-prep/issues/267) | [#31](https://github.com/junepark678/ap-cybersecurity-prep/issues/31) | 8 | E2 Q12 D [F], E3 Q01 D [A], E3 Q25 BC-2 [AF], E3 Q32 A [F], E4 Q03 A [AF], E4 Q22 D [F], E5 Q13 E [A], E5 Q32 BC-2 [AF] |
| [#268](https://github.com/junepark678/ap-cybersecurity-prep/issues/268) | [#32](https://github.com/junepark678/ap-cybersecurity-prep/issues/32) | 12 | E2 Q04 A [A], E2 Q13 F [F], E2 Q22 B [AF], E3 Q41 A [A], E3 Q59 D [F], E4 Q02 A [F], E4 Q13 D/F [AF], E4 Q20 A [AF], E4 Q23 D [F], E5 Q06 B [AF], E5 Q23 A [A], E5 Q42 A [AF] |
| [#269](https://github.com/junepark678/ap-cybersecurity-prep/issues/269) | [#33](https://github.com/junepark678/ap-cybersecurity-prep/issues/33) | 6 | E2 Q35 A [F], E2 Q46 A [F], E3 Q02 A [AF], E3 Q37 A [F], E3 Q38 A [AF], E5 Q59 A [F] |
| [#270](https://github.com/junepark678/ap-cybersecurity-prep/issues/270) | [#34](https://github.com/junepark678/ap-cybersecurity-prep/issues/34) | 17 | E2 Q18 D [AF], E2 Q19 F [AF], E2 Q31 D [F], E2 Q33 D [F], E2 Q48 D [F], E2 Q49 D [F], E2 Q50 A [F], E3 Q27 B [AF], E3 Q29 D [A], E3 Q42 D/E [AF], E4 Q26 D [F], E4 Q27 D [A], E4 Q53 F [F], E4 Q55 D/E [AF], E5 Q20 D [A], E5 Q35 D [F], E5 Q37 D [F] |
| [#271](https://github.com/junepark678/ap-cybersecurity-prep/issues/271) | [#35](https://github.com/junepark678/ap-cybersecurity-prep/issues/35) | 8 | E2 Q23 A [F], E2 Q40 C [F], E3 Q36 F [F], E3 Q51 correctness [F], E4 Q16 D [F], E4 Q17 B [AF], E5 Q44 C [F], E5 Q49 A [AF] |
| [#272](https://github.com/junepark678/ap-cybersecurity-prep/issues/272) | [#38](https://github.com/junepark678/ap-cybersecurity-prep/issues/38) | 4 | Exam 2 · A(i–ii) G/1.7 [F], B(i–ii) G [F], B(ii) BC-1 [AF], D(i) F [A] |
| [#273](https://github.com/junepark678/ap-cybersecurity-prep/issues/273) | [#39](https://github.com/junepark678/ap-cybersecurity-prep/issues/39) | 4 | Exam 3 · A(i–ii) G/1.7 [AF], B(ii) F [F], C(i) F [AF], D(i–iii) G [AF] |
| [#274](https://github.com/junepark678/ap-cybersecurity-prep/issues/274) | [#40](https://github.com/junepark678/ap-cybersecurity-prep/issues/40) | 5 | Exam 4 · A(i–ii) 1.7 [F], B(i–ii) G/1.7 [AF], B(i) F [F], B(i–ii) BC-2 [AF], E(i–ii) G [AF] |
| [#275](https://github.com/junepark678/ap-cybersecurity-prep/issues/275) | [#41](https://github.com/junepark678/ap-cybersecurity-prep/issues/41) | 6 | Exam 5 · A(i–ii) 1.7 [F], B(i) F [F], B(ii) F [A], C(i–ii) G [F], D(i–iii) G [AF], E(ii) F [A] |

The separate form review in [#276](https://github.com/junepark678/ap-cybersecurity-prep/issues/276) covers Exam 4's repeated Ds and missing
set C, Exam 3's configuration tables, Exam 5's late judgment answers and
Exam 2's set and document groups. It tests whether a student could exploit
the concentration. A small group with an absent letter need not change.

Issues [#259](https://github.com/junepark678/ap-cybersecurity-prep/issues/259) and [#261](https://github.com/junepark678/ap-cybersecurity-prep/issues/261) through [#276](https://github.com/junepark678/ap-cybersecurity-prep/issues/276) block the four council gates [#46](https://github.com/junepark678/ap-cybersecurity-prep/issues/46), [#48](https://github.com/junepark678/ap-cybersecurity-prep/issues/48),
[#50](https://github.com/junepark678/ap-cybersecurity-prep/issues/50) and [#52](https://github.com/junepark678/ap-cybersecurity-prep/issues/52). Authors should record a reason to keep or revise each item.
Any change to the frozen plan needs its own decision under [#24](https://github.com/junepark678/ap-cybersecurity-prep/issues/24). The
sweep itself makes no content changes or council decisions.
