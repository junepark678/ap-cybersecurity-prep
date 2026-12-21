# SAT-1 targeted copy edits

Scope: the four accepted rewrite findings from the #370 adjudication record. The original author remains Claude Sonnet 5.5 (`claude-sonnet-5-5`); each item’s provenance statement records the copy editor and scope. No item was added, and the key positions and frozen slot properties are unchanged.

| Item | Old item hash | New item hash | Edit |
| --- | --- | --- | --- |
| `sat-1-m2-lower-q14` | `898e1db114993f00fa4e6fe5bfe94a5cfa45b9346dfff6e19a9053a7161527b7` | `62bec81f391746e6218fb17ac0f8572a73848869e38658cf07a23be85313dd7b` | Changed 8–15–17 to 5–12–13; regenerated the figure, ratios, explanations, and named distractors. Key remains B. |
| `sat-1-m2-lower-q17` | `c6f1232fe315b6c7299315fa29a6d328fb9065bfcf94c01f63ac77b911109a83` | `5a862450d76a7f7d721840ea6ad5fe8435677eda7a6ca2023d4219c603e142a5` | Changed the parenthesized offset’s added constant from 4 to 6; recomputed the keyed value and all dependent values and explanations. Key remains C. |
| `sat-1-r2-upper-q18` | `5038dd774acf9d758d6763618fd3be2ed085ab8fda8f4214d55f4cbfaa622fe3` | `99744a37208573364443b28c9e94b9efec60cb40a05e04b356ba4429a6ee13b5` | Replaced the duplicated semicolon-plus-subordinator distractor with a comma separating “because” from its subject; updated the explanation and distractor support. Key remains D. |
| `sat-1-r2-upper-q22` | `2c0a108468a657cfe768286e3c3df3b6b0dd8e4c04559781a1cfeee7fe64f739` | `d78c7de71625bfabc435c12f387ee896f8fb3c704e3ea64f0c07192803165883` | Kept the moss passage and added a sentence distinguishing visible growth from dormancy. The final sentence now illustrates that distinction; revised transitions, rationale, support, and fingerprint. Key remains A. |

## Checks

- Refreshed `reviews/sat/sat-1/drafts.yaml` with `tests/sat_machine_sat1.py --ledger --write`.
- Machine derivations pass for all drafted SAT-1 Math items. q14 independently derives `AC = 12` and `tan A = 5/12`; q17 independently derives `c = -9`. Their existing parameter-driven checks now have mutation tests tied to the new source values and figure.
- `apcy blueprint sat items check sat-1`: 147 items pass.
- `apcy blueprint sat items figures sat-1`: 18 figures pass.
- `apcy blueprint sat items ledger sat-1`: 147 rows pass.
- Focused machine, item, figure, ledger and SAT duplicate tests: 795 passed.
- The SAT duplicate screen report was saved to `/home/june/.cache/apcy-sat1-copyedits/screen.json` (147-item inventory; 501 report rows).

Editor: gpt-6-luna (openai).
