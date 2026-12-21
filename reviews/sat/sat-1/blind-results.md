# SAT-1 sealed student results

The two primary lines are GPT-6.3 Astra and GPT-6.1 Terra. They received separate student-only packets. Each timer measured reveal to submission with a monotonic clock and rounded to whole seconds with a minimum of one. Both signed files were sealed before comparison. Times include model and tool latency. A signature attests to the information boundary and cannot independently prove it. All reviewers used the same provider.

Each table identifies a student item, pretest status (P), time in seconds, first and second ratings, any independent third rating and the resulting median. A dash means the two ratings agreed. The final column records the hash-matched two-pass editorial event. The individual responses, agreement and seals are in [the draft ledger](drafts.yaml). Both primary answers agreed with every current key. See [the two upper Math decisions](math-dissent.md) for earlier and supplemental dissent.

## r1

Module source `fb7ab645f87ced8424e42ced51d93d860cbaf34345e78a62f7e59b8d8ea2af8c`. Comparison `a5d38203d5df834adfeab9fb3a53a0051c50bdf8fb9ecacd31c166876a896a08`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `0630a9583db7a2fefb8621b7e01ca7d47ac887ef26b976804abf5569a6530958` | `6ce04f62432f2ab8b6424de7f869c8931f0361cc7181314344849596b7c1ba05` |
| gpt-terra | `8a1bce178133c1108d45e0ef2c9196205ca29eab4b2b208dc0b84806010246b6` | `43ba01b1505829c54fd54038366cc559fa520d010ac5eece02877337053f9792` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-r1-q01 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q02 |  | 3 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q03 |  | 2 | 6 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q04 | P | 2 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q05 |  | 3 | 3 | easy | easy | – | easy | sat-1-E011 |
| sat-1-r1-q06 |  | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q07 |  | 2 | 2 | easy | easy | – | easy | sat-1-E012 |
| sat-1-r1-q08 |  | 2 | 2 | medium | medium | – | medium | sat-1-E005 |
| sat-1-r1-q09 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q10 |  | 2 | 2 | easy | medium | medium | medium | sat-1-E013 |
| sat-1-r1-q11 |  | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q12 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E005 |
| sat-1-r1-q13 |  | 3 | 3 | medium | medium | – | medium | sat-1-E013 |
| sat-1-r1-q14 |  | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q15 |  | 2 | 2 | medium | medium | – | medium | sat-1-E011 |
| sat-1-r1-q16 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q17 |  | 2 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q18 | P | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q19 |  | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q20 |  | 3 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q21 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q22 |  | 2 | 3 | medium | medium | – | medium | sat-1-E012 |
| sat-1-r1-q23 |  | 2 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q24 |  | 2 | 2 | medium | medium | – | medium | sat-1-E005 |
| sat-1-r1-q25 |  | 3 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r1-q26 |  | 3 | 3 | easy | easy | – | easy | sat-1-E010 |
| sat-1-r1-q27 |  | 2 | 3 | medium | easy | medium | medium | sat-1-E010 |

## r2-lower

Module source `280926b52902aceb5e71422751061ca4ef6f493c932cdb110647f3cfce3807fe`. Comparison `53a0ef7457735241490f355207d87ffccd6681320c01a1b98d4b123eac8db11b`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `9ed25bb60d05d78a3ef5a4cc90de7275598113f3ab6488ae0dad597bb90bcdff` | `28a353984c1add7cc1df6833d0378e8d67e2ece363804840046c06571f97bcf1` |
| gpt-terra | `07c6c7f6ec14183f46eb8a883b87ec9a717a016ffd71e2290625dfec0bfd3bbc` | `3b04734d44b0883d06bbdaf1e9ff1e3fc068b6a24c93398015a82580c4285cf5` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-r2-lower-q01 |  | 4 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q02 |  | 3 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q03 |  | 2 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q04 |  | 3 | 3 | medium | medium | – | medium | sat-1-E005 |
| sat-1-r2-lower-q05 |  | 3 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q06 |  | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q07 |  | 3 | 4 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q08 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q09 |  | 3 | 4 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q10 | P | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q11 |  | 3 | 3 | medium | medium | – | medium | sat-1-E005 |
| sat-1-r2-lower-q12 |  | 3 | 3 | medium | medium | – | medium | sat-1-E005 |
| sat-1-r2-lower-q13 |  | 2 | 3 | easy | medium | easy | easy | sat-1-E005 |
| sat-1-r2-lower-q14 |  | 3 | 3 | easy | medium | easy | easy | sat-1-E005 |
| sat-1-r2-lower-q15 |  | 4 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q16 |  | 4 | 4 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q17 |  | 3 | 3 | medium | medium | – | medium | sat-1-E005 |
| sat-1-r2-lower-q18 |  | 4 | 3 | medium | medium | – | medium | sat-1-E005 |
| sat-1-r2-lower-q19 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q20 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q21 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q22 |  | 4 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q23 |  | 3 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q24 | P | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q25 |  | 3 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q26 |  | 3 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-lower-q27 |  | 3 | 3 | easy | easy | – | easy | sat-1-E005 |

## r2-upper

Module source `e92a78bf099b1faec7dc15863105c72735f2e55342681b6ba842d413476e7d94`. Comparison `b7fd14be33618d376c8945afdc022d3d836f8ba604417735d45cf31eb826ebfa`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `9b4e5924bceb57290b4d0ac74e2de9b922ede0f0a95f5bd5131e1bca286faa53` | `2c4435edf6c7cdbe378d944bc0234dbdaa1a29a641d6b48e5102301aed2a4ced` |
| gpt-terra | `f842ff0e2ca979a00bf9fc937b34bf9bb70760a30b55098e89d0a4626fac9456` | `5bd3cc092bb85a129bd7efd2ec09e88fdfec324aa6813a498d3dafc764a5ce35` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-r2-upper-q01 |  | 2 | 3 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-upper-q02 |  | 3 | 3 | medium | medium | – | medium | sat-1-E016 |
| sat-1-r2-upper-q03 |  | 3 | 3 | easy | easy | – | easy | sat-1-E016 |
| sat-1-r2-upper-q04 |  | 3 | 2 | easy | medium | medium | medium | sat-1-E005 |
| sat-1-r2-upper-q05 |  | 2 | 2 | medium | medium | – | medium | sat-1-E015 |
| sat-1-r2-upper-q06 |  | 3 | 3 | medium | medium | – | medium | sat-1-E017 |
| sat-1-r2-upper-q07 |  | 2 | 3 | easy | easy | – | easy | sat-1-E020 |
| sat-1-r2-upper-q08 |  | 3 | 3 | medium | medium | – | medium | sat-1-E017 |
| sat-1-r2-upper-q09 |  | 4 | 2 | medium | medium | – | medium | sat-1-E015 |
| sat-1-r2-upper-q10 | P | 3 | 3 | medium | medium | – | medium | sat-1-E015 |
| sat-1-r2-upper-q11 |  | 3 | 3 | medium | medium | – | medium | sat-1-E011 |
| sat-1-r2-upper-q12 |  | 4 | 3 | medium | medium | – | medium | sat-1-E017 |
| sat-1-r2-upper-q13 |  | 2 | 3 | medium | easy | medium | medium | sat-1-E016 |
| sat-1-r2-upper-q14 |  | 2 | 3 | medium | medium | – | medium | sat-1-E015 |
| sat-1-r2-upper-q15 |  | 2 | 2 | easy | easy | – | easy | sat-1-E005 |
| sat-1-r2-upper-q16 |  | 2 | 2 | medium | easy | medium | medium | sat-1-E017 |
| sat-1-r2-upper-q17 |  | 3 | 3 | easy | easy | – | easy | sat-1-E016 |
| sat-1-r2-upper-q18 |  | 2 | 4 | medium | easy | medium | medium | sat-1-E019 |
| sat-1-r2-upper-q19 |  | 2 | 2 | medium | medium | – | medium | sat-1-E012 |
| sat-1-r2-upper-q20 |  | 3 | 2 | medium | easy | medium | medium | sat-1-E005 |
| sat-1-r2-upper-q21 |  | 2 | 3 | medium | easy | medium | medium | sat-1-E013 |
| sat-1-r2-upper-q22 |  | 3 | 3 | easy | easy | – | easy | sat-1-E016 |
| sat-1-r2-upper-q23 |  | 3 | 2 | medium | medium | – | medium | sat-1-E016 |
| sat-1-r2-upper-q24 | P | 3 | 2 | medium | easy | easy | easy | sat-1-E013 |
| sat-1-r2-upper-q25 |  | 3 | 3 | medium | medium | – | medium | sat-1-E017 |
| sat-1-r2-upper-q26 |  | 3 | 3 | medium | medium | – | medium | sat-1-E020 |
| sat-1-r2-upper-q27 |  | 2 | 3 | easy | easy | – | easy | sat-1-E017 |

## m1

Module source `73cd870e863e87d682cc605988654dd7d412a93671851060a062ffba0af58662`. Comparison `a0e01fd9540f5ab55fadfbd75aa2d6bc9ee79c5eb01938f7f7277d3f8190f8bc`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `415d7819c13af24a8b17306943ab65cc540e318330e85cd5d40e241e318e8a1d` | `bd0cf5a93610c200b0c36726e6fd730f6be3045c4663cc6c6a7bb09f9393385b` |
| gpt-terra | `50ba90f5172b123ebce38d7a160df801718f3ee2e8913ea147def32a19bae8d2` | `d0b2dcf090ba4a69e9bfc25648da3afbea7ddd7aa88e3ab14d10e38bfbe53eb7` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-m1-q01 |  | 4 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m1-q02 |  | 4 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m1-q03 |  | 3 | 2 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m1-q04 |  | 4 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q05 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E006 |
| sat-1-m1-q06 |  | 3 | 2 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q07 |  | 3 | 2 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m1-q08 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q09 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q10 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q11 |  | 4 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m1-q12 |  | 4 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q13 |  | 3 | 4 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m1-q14 |  | 3 | 4 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q15 |  | 2 | 3 | medium | easy | medium | medium | sat-1-E006 |
| sat-1-m1-q16 |  | 3 | 3 | medium | medium | – | medium | sat-1-E008 |
| sat-1-m1-q17 |  | 4 | 4 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q18 | P | 3 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q19 |  | 3 | 3 | hard | medium | hard | hard | sat-1-E006 |
| sat-1-m1-q20 | P | 4 | 5 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m1-q21 |  | 4 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m1-q22 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |

## m2-lower

Module source `b461139dd73916bf284757b34e7bc7dc9ad255d9b1f3963adcc10d989195b233`. Comparison `d07286a3a4b8d4bef43381016cd2f844b47c1084bd12b568f741321d0e2e280e`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `67b700470c1a16e86e08692f852569f1719ba633828797cd30628fc9ee32f844` | `ef2cc6109c59761699d3922920bb07ddfe6d69c8cb2acba9adeac18539d769a3` |
| gpt-terra | `730ba018df1c5c8a37266c501f83d5fe4ffefb47cd6c60bf66dadd35523da0ad` | `724e538bfd5d8bd56636cdc0d71be109af6cdb04d1fdcbc1d6f4552899233a5c` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-m2-lower-q01 |  | 4 | 2 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q02 |  | 2 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q03 |  | 4 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q04 |  | 2 | 2 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q05 |  | 3 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q06 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E006 |
| sat-1-m2-lower-q07 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m2-lower-q08 |  | 3 | 2 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q09 |  | 3 | 3 | medium | easy | easy | easy | sat-1-E006 |
| sat-1-m2-lower-q10 |  | 3 | 2 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q11 |  | 4 | 5 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m2-lower-q12 |  | 2 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q13 | P | 3 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q14 | P | 4 | 3 | medium | easy | medium | medium | sat-1-E006 |
| sat-1-m2-lower-q15 |  | 3 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q16 |  | 3 | 2 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q17 |  | 3 | 3 | easy | easy | – | easy | sat-1-E006 |
| sat-1-m2-lower-q18 |  | 3 | 3 | medium | easy | easy | easy | sat-1-E006 |
| sat-1-m2-lower-q19 |  | 3 | 2 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m2-lower-q20 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m2-lower-q21 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |
| sat-1-m2-lower-q22 |  | 3 | 3 | medium | medium | – | medium | sat-1-E006 |

## m2-upper

Module source `87604fe693eb19a4a6b5e97eb5840ab5a8032ee84bcf984142484664499311ca`. Comparison `ba5c7e62cead93bdbc21891cb096bc01ab514f0b85195259ab5eb333c556b098`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `8485e456fe391dc59f784d1bbe2726dda10761704c76fe38be8019c7d519e656` | `20d1bbae2af863a775095accad2266e63c514515a8a787d4133486a50c1edc1c` |
| gpt-terra | `ef0614625020c3d6dd12b4c4e483abc021f74d9a8c671a0e3193731bdfde1fc1` | `5ddc56e87573beeebc4c94ab84c7f610336ac4fac78d1c885b39da443f900dd4` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-m2-upper-q01 |  | 3 | 2 | easy | easy | – | easy | sat-1-E018 |
| sat-1-m2-upper-q02 |  | 2 | 3 | easy | easy | – | easy | sat-1-E018 |
| sat-1-m2-upper-q03 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E018 |
| sat-1-m2-upper-q04 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E018 |
| sat-1-m2-upper-q05 |  | 3 | 2 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q06 |  | 4 | 3 | medium | easy | medium | medium | sat-1-E018 |
| sat-1-m2-upper-q07 |  | 5 | 4 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q08 |  | 3 | 3 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q09 |  | 3 | 3 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q10 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E018 |
| sat-1-m2-upper-q11 |  | 4 | 4 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q12 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E018 |
| sat-1-m2-upper-q13 | P | 3 | 3 | medium | easy | medium | medium | sat-1-E018 |
| sat-1-m2-upper-q14 | P | 3 | 4 | hard | medium | hard | hard | sat-1-E018 |
| sat-1-m2-upper-q15 |  | 3 | 3 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q16 |  | 4 | 3 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q17 |  | 3 | 3 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q18 |  | 4 | 3 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q19 |  | 2 | 2 | medium | medium | – | medium | sat-1-E018 |
| sat-1-m2-upper-q20 |  | 3 | 4 | hard | medium | hard | hard | sat-1-E018 |
| sat-1-m2-upper-q21 |  | 3 | 4 | hard | medium | hard | hard | sat-1-E018 |
| sat-1-m2-upper-q22 |  | 3 | 3 | medium | medium | – | medium | sat-1-E018 |

## Third readings

28 ratings disagreed. A separate model session received only the student material with no target or prior rating. An unchanged hash could retain its prior third rating. These ratings contribute no solve or timing.

| Item | Line | Code | Student packet SHA-256 | Reason |
|---|---|---|---|---|
| sat-1-r1-q10 | gpt-6.2-sol | P03 | `67ef28783832c9d160246728ff68ec060bf695bea5489d9033cd41c6674c5c33` | Students synthesize results across the rearing conditions and check that the main idea also accounts for the mixed-exposure case. |
| sat-1-r1-q12 | gpt-6-luna | P01 | `d5a6396c81b60530b58889cd6ef27f50c86017c2a68a4e56714eff98da566361` | Requires comparing the temperature-related change across species to identify evidence that the effect varies in size. |
| sat-1-r1-q27 | gpt-6.2-sol | P06 | `67ef28783832c9d160246728ff68ec060bf695bea5489d9033cd41c6674c5c33` | Students connect the ferry's limited capacity with the later increase in shipments to support a plausible causal inference. |
| sat-1-r2-lower-q13 | gpt-6-luna | P07 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | The steaming cider gives a direct clue about how recently the sister left. |
| sat-1-r2-lower-q14 | gpt-6.2-sol | P05 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | The final census detail directly supports the inference, and the birth records provide a clear check. |
| sat-1-r2-upper-q04 | gpt-6.2-sol | P05 | `8c59970345db0718973a7b59b259a926659d14c90818b32eab0d659cc4c7b6d8` | Requires distinguishing what the initial observation suggested from what the size-adjusted analysis showed. |
| sat-1-r2-upper-q13 | gpt-6.2-sol | P05 | `6f67e7899af1c2314e2071e9c83965a1d55c9dd6678ea6120fa152f28fa86063` | Requires drawing a restrained inference from two revisions while rejecting claims that go beyond the evidence. |
| sat-1-r2-upper-q16 | gpt-6.2-sol | P03 | `080a87aefdbe35adef62b3370502c9075d4d549ac4103fa0e9aff02874539868` | Students must identify where the descriptive aside ends and check the boundary between independent clauses. |
| sat-1-r2-upper-q18 | gpt-6.2-sol | P01 | `6f67e7899af1c2314e2071e9c83965a1d55c9dd6678ea6120fa152f28fa86063` | Requires checking both the placement of the colon and the grammatical parallelism of the two listed items. |
| sat-1-r2-upper-q20 | gpt-6.2-sol | P03 | `6f67e7899af1c2314e2071e9c83965a1d55c9dd6678ea6120fa152f28fa86063` | A long interruption separates the relative clause's subject from its verb, and the surrounding time frame helps determine the tense. |
| sat-1-r2-upper-q21 | gpt-6.2-sol | P01 | `a9aa8156d239989aedfb9c0cebd1b120bc676898b804f47c41bbdf4421b3d519` | Students must track two different antecedents and check agreement in both the comparison and the relative clause. |
| sat-1-r2-upper-q24 | gpt-6.2-sol | P04 | `6f67e7899af1c2314e2071e9c83965a1d55c9dd6678ea6120fa152f28fa86063` | Both evidence rules are explicit and can be applied directly to identify the logical transition. |
| sat-1-m1-q05 | gpt-6-luna | P02 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | Uses two plotted values to find a linear rate, then extends the relationship to a later time. |
| sat-1-m1-q15 | gpt-6-luna | P06 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | Finds the minimum of a quadratic by recognizing or calculating its vertex value. |
| sat-1-m1-q19 | gpt-6-luna | P09 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | Requires connecting the altitude in a right triangle to its segment lengths, then using the resulting side lengths in a trigonometric ratio. |
| sat-1-m2-lower-q06 | gpt-6.2-sol | P04 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires using the plotted points to find a constant rate and extending the relationship to the arrival time. |
| sat-1-m2-lower-q09 | gpt-6-luna | P08 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | Uses equality of corresponding angles and one linear equation. |
| sat-1-m2-lower-q14 | gpt-6.2-sol | P09 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires finding an unlabelled leg and identifying the two sides involved in the tangent ratio for the specified angle. |
| sat-1-m2-lower-q18 | gpt-6-luna | P03 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | A routine completing-the-square step identifies the constants in the requested form. |
| sat-1-m2-upper-q03 | gpt-6-luna | P05 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | Combines the rectangle dimensions with the midpoint and right-triangle information to find the remaining area. |
| sat-1-m2-upper-q04 | gpt-6.2-sol | P08 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires identifying the group from which the resident is selected and combining table entries to find that group's total. |
| sat-1-m2-upper-q06 | gpt-6.2-sol | P14 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires finding the hourly rate from the graph and using it to recover the fixed fee beyond the plotted segment. |
| sat-1-m2-upper-q10 | gpt-6.2-sol | P12 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires applying exponent rules in sequence while tracking both variables and the numerical coefficient. |
| sat-1-m2-upper-q12 | gpt-6.2-sol | P17 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires relating the interval's width to its margin of error and identifying the quantity the interval estimates. |
| sat-1-m2-upper-q13 | gpt-6-luna | P04 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | Requires composing the functions, solving the resulting quadratic condition, and combining its solutions. |
| sat-1-m2-upper-q14 | gpt-6.2-sol | P16 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires combining information from two nested right triangles to find a trigonometric ratio for the angle between their sloping sides. |
| sat-1-m2-upper-q20 | gpt-6.2-sol | P11 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires rewriting the circle equation and devising a way to turn the line-circle intersection into a chord length. |
| sat-1-m2-upper-q21 | gpt-6.2-sol | P10 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires reasoning about the feasible region and determining where the objective reaches its maximum under all three inequalities. |
