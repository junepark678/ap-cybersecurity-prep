# Study collection acceptance

### Study collection review (#65)

Both reviewers approved `6c353d403c98f8375ba8ba01e853d89cb01d2e6c`. Each independently reproduced 85 topic answers and 120 worksheet answers. The study tree has no unresolved accuracy finding.

- **F1 and F2** are deferred to [#176](https://github.com/junepark678/ap-cybersecurity-prep/issues/176) for a separate source edit and recheck. The guides distinguish the network meanings of MAC and IP, and the linked guide passages supply the context missing from some glossary sentences.
- **F3** is deferred until the next drill expansion. Objectives 2.1.B, 2.1.C, 2.1.F, 3.5.D and 5.6.A have indirect practice. All 24 topics have worksheets. Preserving the reviewed sets avoids displacing other objectives under the four-item limit.
- **F4** retains the stated comparison for each scenario. Unit 3 includes equality and the log sheet and drill use strict comparison. None of the scores equals the cutoff. Recheck the distinction if a tie is introduced.
- **F5** defers direct answer links on student worksheets to preserve separate student and key copies. The study index links both, and both reviewers completed a route in every unit.

## Evidence

The [Astra report](astra-65-report.md) and [Fable report](gate65-fable-report.md) record independent clean-room reviews. Their [Astra answers](astra-65-blind.json) and [Fable answers](gate65-fable-blind-answers.md) were sealed before key comparison. Each reviewer sampled one worksheet per kind. The samples need not use the same seeds.

Both runs passed `apcy study lint`, `apcy study coverage --require-full` and `apcy study run-examples`. The 79 checklist routes resolve, all 335 knowledge records are mapped and the worked examples agree with the guides. This decision covers the study sources at the reviewed commit. The print proof, comparison audit and eventual comparison against production exam questions have separate gates.
