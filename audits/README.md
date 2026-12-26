# Audits

Owned by milestone C0 (comparison audits). Store read-only comparison audit reports here.

## rc-1 reports

Fable and Astra audited release candidate `rc-1` (`b06755f`) independently, one report each per audit. The orchestrator replaced only the private path prefixes in these files: the scratch folder with `<scratch>`, the private artifact folder with `<artifacts>`, and the course description's local path with `<course-description.pdf>`. The SHA-256 of each original file, as the auditor pushed it, is below.

| Report | Original SHA-256 |
|---|---|
| `audits/code/fable-rc1.md` | `f503157f7a0a00dcf2ef1efc5de282b272f25a94fe575494a5a04335f6bbe7f4` |
| `audits/code/astra-rc1.md` | `da83b747633f26d9865b395a8f6b4d183ab0f4ee9b36f0c12096007eb36af38e` |
| `audits/visual/fable-rc1.md` | `11ec0e73b119acdf9520fda408b8ac255838be4928bf8530cebe85125ceda7db` |
| `audits/visual/astra-rc1.md` | `b8c792a38f285f6504b63bbf094349095881794161042157e53dc7f1e97f3720` |
| `audits/text/fable-rc1.md` | `aed3cdbf8db0ac20d4c96d06446aa811e579a95f0f4d6aac9dfe990f598664a0` |
| `audits/text/astra-rc1.md` | `fe2998c08ba81be75a119cf22fff701a5de14f03669527f43cb132dbe4f8d1d4` |
| `audits/questions/fable-rc1.md` | `f4d28378128bb9ad9e0730f712b5301a1150773638320bc8a5482a08442355ad` |
| `audits/questions/fable-rc1-items.csv` | `ed9201e756c85eab77e595f54c7e13bc3c8a636a860081416646398519d88b5c` |
| `audits/questions/astra-rc1.md` | `ec7d6a965e7d7c8068d0d2203955f05cd256a2889780e7506a193615ddae0c8f` |

## rc-2 delta re-audit reports

Fable and Astra re-audited, independently, only what changed after `rc-1`: the code, app strings and study text at `integrate/rc2` `d598909` (#100, #101, #102), and the questions and drills at `dc11b1d7` (#103). As for rc-1, the orchestrator replaced only the private path prefixes with `<scratch>`, `<artifacts>` and `<course-description.pdf>`. The SHA-256 of each original file, as the auditor pushed it, is below.

| Report | Original SHA-256 |
|---|---|
| `audits/code/fable-rc2.md` | `e4290c8a0bc714a415a71e5269094f0136e41d19e031612ecbbc7bcb91e616db` |
| `audits/text/fable-rc2.md` | `21c172b65876c826a3afa3b81d4362c47ec9513269dc4fefaa1e2ad3bcf00f2b` |
| `audits/visual/fable-rc2.md` | `5e9f162a34e757859a8d4eb466ff0241dc380180ebd2b78367d001a9c06c51e6` |
| `audits/code/astra-rc2.md` | `6d0dd1e2d2f9891947de079aca64e301ccbb450c14297d37009fa2702ebbe08d` |
| `audits/text/astra-rc2.md` | `709caa85cc18d3359cd0c86c5abaa0f1bd853ac696c6284da98785c4b367fccc` |
| `audits/visual/astra-rc2.md` | `7d273cde25db23951cebb384ae9967c2a2f03aea41d60a33b6ad60d398dab637` |
| `audits/questions/astra-rc2-items.csv` | `d77f11dfcad1e73f33b40e26351a03a69aabda5b6b1bcafa4462de5e9c139c94` |
| `audits/questions/astra-rc2.md` | `d556fd273a02f388e800325d812c2a08e71d0002d996ba919259a8e4979ada14` |
| `audits/questions/fable-rc2-items.csv` | `dd614e7ddb5e222fdd9a52cdcd6d70a70157932bc8ff0106728becbfd59cf264` |
| `audits/questions/fable-rc2.md` | `d65721858badb921bfcdaf6d834bc27473e87a0600fbcd7f8abda138bdafa9c4` |

## #331 re-check sections and the summary

After the #317 follow-up (#331), both text auditors re-checked the rebuilt lines at `8de68421` and appended a section headed "Re-check after #331 (8de68421)" to their own rc-2 text report. Astra's is in `audits/text/astra-rc2.md` at `ea135ad`, and Fable's is in `audits/text/fable-rc2.md` at `33fc156`. Both merged unchanged, and neither needed any path replaced.

`audits/SUMMARY.md` (#104) summarizes every audit for the repository owner: counts, findings, changes, acceptances, what was re-run for `rc-2`, and the environments. `audits/acceptance/` holds the two auditors' confirmations of it.

## Trainer comparison (#558)

`audits/trainer/` holds the comparison of the practice material with the published references and with our own mock forms, at `c96878dc3c298c4d7594a329d25be78f9b3fa260`: one report and one row table for each of the four programs, and [a summary](trainer/README.md) with the ruling on every finding, the second search, the sessions and the SHA-256 of each file as its auditor pushed it.
