# SAT-1 sealed student results

The two primary lines are GPT-6.3 Astra and GPT-6.1 Terra. They received separate student-only packets. Each timer measured reveal to submission with a monotonic clock and rounded to whole seconds with a minimum of one. Both signed files were sealed before comparison. Times include model and tool latency. A signature attests to the information boundary and cannot independently prove it. All reviewers used the same provider.

Each table identifies a student item, pretest status (P), time in seconds, first and second ratings, any independent third rating and the resulting median. A dash marks an original consensus. New readings for #517 use three votes from Astra, Terra and Sol. See [their reasons](direction-panel.json). The final column records the hash-matched two-pass editorial event. The individual responses, agreement and seals are in [the draft ledger](drafts.yaml). Both primary answers agreed with every current key. See [the upper Math history](math-dissent.md) for earlier and supplemental dissent.

## r1

Module source `c4f299d9f50809ab97249212a4625a8ad73a83b1d67d02c7964ff8011106eef7`. Comparison `1016978c3050b259870368e4d3ae0c7152a32c86d744e5089f014662dbfeb314`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `52d862f51ff42213d4e24e8e23e27b6f87addbd2a6bb3154a366f57434a901b5` | `8a0568aa2a05e0f0432f0154d634fa746b914825a0b72a36e3e36925e10a5a79` |
| gpt-terra | `879ba59893f5cdd821abd4be55903ab11b5ca6fd7cd9aee5812e2bc87bb55962` | `f8cd4da518141d39c0282b9371bf45be8d06cdf61934198dc810e5035ed58a22` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-r1-q01 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E028 |
| sat-1-r1-q02 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E029 |
| sat-1-r1-q03 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E030 |
| sat-1-r1-q04 | P | 3 | 2 | easy | medium | easy | easy | sat-1-E031 |
| sat-1-r1-q05 |  | 3 | 2 | easy | medium | easy | easy | sat-1-E032 |
| sat-1-r1-q06 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E098 |
| sat-1-r1-q07 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E099 |
| sat-1-r1-q08 |  | 3 | 2 | easy | medium | medium | medium | sat-1-E100 |
| sat-1-r1-q09 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E036 |
| sat-1-r1-q10 |  | 3 | 2 | medium | medium | medium | medium | sat-1-E037 |
| sat-1-r1-q11 |  | 3 | 2 | easy | easy | – | easy | sat-1-E108 |
| sat-1-r1-q12 |  | 3 | 2 | medium | medium | medium | medium | sat-1-E038 |
| sat-1-r1-q13 |  | 15 | 9 | medium | medium | medium | medium | sat-1-E101 |
| sat-1-r1-q14 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E040 |
| sat-1-r1-q15 |  | 3 | 2 | medium | medium | medium | medium | sat-1-E041 |
| sat-1-r1-q16 |  | 3 | 3 | easy | medium | medium | medium | sat-1-E062 |
| sat-1-r1-q17 |  | 3 | 2 | easy | medium | medium | medium | sat-1-E063 |
| sat-1-r1-q18 | P | 3 | 2 | medium | medium | easy | medium | sat-1-E064 |
| sat-1-r1-q19 |  | 3 | 3 | easy | easy | easy | easy | sat-1-E065 |
| sat-1-r1-q20 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E066 |
| sat-1-r1-q21 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E067 |
| sat-1-r1-q22 |  | 4 | 2 | medium | medium | medium | medium | sat-1-E068 |
| sat-1-r1-q23 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E189 |
| sat-1-r1-q24 |  | 5 | 4 | medium | medium | medium | medium | sat-1-E106 |
| sat-1-r1-q25 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E071 |
| sat-1-r1-q26 |  | 3 | 3 | easy | easy | medium | easy | sat-1-E072 |
| sat-1-r1-q27 |  | 3 | 2 | medium | medium | medium | medium | sat-1-E073 |

## r2-lower

Module source `55b319aa3848982e971c4a9f2f612dd4121d89e8593bed3684e72aa8f5f7452b`. Comparison `c06858842dff6b9279ca65b58f7394a8ce77b0ffd60ca9580abd37ba4c2563a1`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `7f53d6835ab0ff0ebea96660b6aa26461abdc0b688b19cd5baeb30e0131d91d7` | `27fbefd87d465f68e46f9e43a9ca8f5d73854dd4c91342c934317ea9766344c7` |
| gpt-terra | `e3163397a6afacb3a67b12f11395694cf88fb7cc58b8f8cdf309383c2d46736e` | `afcdadc7261384317857196a8ce68253274f9eef7eb71f7259a4f3ff9209ad6f` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-r2-lower-q01 |  | 3 | 3 | easy | easy | easy | easy | sat-1-E042 |
| sat-1-r2-lower-q02 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E043 |
| sat-1-r2-lower-q03 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E044 |
| sat-1-r2-lower-q04 |  | 3 | 2 | medium | medium | medium | medium | sat-1-E045 |
| sat-1-r2-lower-q05 |  | 3 | 4 | easy | easy | easy | easy | sat-1-E102 |
| sat-1-r2-lower-q06 |  | 2 | 2 | easy | easy | medium | easy | sat-1-E047 |
| sat-1-r2-lower-q07 |  | 2 | 2 | easy | easy | – | easy | sat-1-E109 |
| sat-1-r2-lower-q08 |  | 4 | 2 | easy | easy | – | easy | sat-1-E110 |
| sat-1-r2-lower-q09 |  | 3 | 3 | medium | medium | medium | medium | sat-1-E048 |
| sat-1-r2-lower-q10 | P | 3 | 3 | easy | easy | – | easy | sat-1-E111 |
| sat-1-r2-lower-q11 |  | 16 | 9 | medium | medium | medium | medium | sat-1-E049 |
| sat-1-r2-lower-q12 |  | 3 | 3 | medium | medium | medium | medium | sat-1-E050 |
| sat-1-r2-lower-q13 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E103 |
| sat-1-r2-lower-q14 |  | 2 | 2 | easy | medium | medium | medium | sat-1-E052 |
| sat-1-r2-lower-q15 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E074 |
| sat-1-r2-lower-q16 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E075 |
| sat-1-r2-lower-q17 |  | 2 | 3 | medium | medium | medium | medium | sat-1-E076 |
| sat-1-r2-lower-q18 |  | 3 | 2 | medium | medium | medium | medium | sat-1-E077 |
| sat-1-r2-lower-q19 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E078 |
| sat-1-r2-lower-q20 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E079 |
| sat-1-r2-lower-q21 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E080 |
| sat-1-r2-lower-q22 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E081 |
| sat-1-r2-lower-q23 |  | 3 | 2 | easy | easy | easy | easy | sat-1-E082 |
| sat-1-r2-lower-q24 | P | 2 | 2 | easy | easy | easy | easy | sat-1-E083 |
| sat-1-r2-lower-q25 |  | 2 | 2 | easy | easy | easy | easy | sat-1-E084 |
| sat-1-r2-lower-q26 |  | 2 | 3 | easy | easy | easy | easy | sat-1-E085 |
| sat-1-r2-lower-q27 |  | 3 | 2 | easy | medium | medium | medium | sat-1-E086 |

## r2-upper

Module source `10064f64dc19cdd17689b0a67bce485c28da2fe99e07e0d30a744813a5d68df8`. Comparison `0e5294afd31bfbfaeaffbb3cd65ee0edb085ec66327e260c3ad017b314dfa714`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `75f6d7a391307eaa9f2e2b71d6a6c6d425a35c47320031a4bc751a9c2c8b8363` | `f3f0e8f66bf771ca57da5ccfeb1df1c97360dba09eff99f3f23de1de3732c9cd` |
| gpt-terra | `a2eaf942ea72e900dc43c9d61373ab192b6106fea4d9f654438b1da2c7270f15` | `4d5d25d1a2d6e0884c05423a747108582f7ac9dcad0eec4490041d61d83c07eb` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-r2-upper-q01 |  | 3 | 3 | easy | easy | easy | easy | sat-1-E053 |
| sat-1-r2-upper-q02 |  | 3 | 3 | hard | medium | hard | hard | sat-1-E054 |
| sat-1-r2-upper-q03 |  | 5 | 2 | medium | medium | hard | medium | sat-1-E055 |
| sat-1-r2-upper-q04 |  | 3 | 3 | medium | hard | medium | medium | sat-1-E056 |
| sat-1-r2-upper-q05 |  | 30 | 2 | medium | medium | medium | medium | sat-1-E104 |
| sat-1-r2-upper-q06 |  | 3 | 3 | medium | medium | medium | medium | sat-1-E119 |
| sat-1-r2-upper-q07 |  | 5 | 3 | easy | easy | – | easy | sat-1-E113 |
| sat-1-r2-upper-q08 |  | 3 | 4 | medium | medium | – | medium | sat-1-E114 |
| sat-1-r2-upper-q09 |  | 3 | 3 | medium | medium | – | medium | sat-1-E120 |
| sat-1-r2-upper-q10 | P | 25 | 30 | medium | medium | – | medium | sat-1-E116 |
| sat-1-r2-upper-q11 |  | 92 | 38 | hard | medium | hard | hard | sat-1-E058 |
| sat-1-r2-upper-q12 |  | 30 | 5 | hard | hard | hard | hard | sat-1-E059 |
| sat-1-r2-upper-q13 |  | 4 | 2 | medium | medium | medium | medium | sat-1-E060 |
| sat-1-r2-upper-q14 |  | 5 | 23 | hard | hard | hard | hard | sat-1-E061 |
| sat-1-r2-upper-q15 |  | 3 | 3 | easy | medium | easy | easy | sat-1-E087 |
| sat-1-r2-upper-q16 |  | 30 | 28 | medium | medium | medium | medium | sat-1-E088 |
| sat-1-r2-upper-q17 |  | 3 | 3 | easy | medium | medium | medium | sat-1-E089 |
| sat-1-r2-upper-q18 |  | 6 | 28 | medium | medium | medium | medium | sat-1-E090 |
| sat-1-r2-upper-q19 |  | 3 | 30 | medium | medium | medium | medium | sat-1-E091 |
| sat-1-r2-upper-q20 |  | 3 | 3 | medium | medium | medium | medium | sat-1-E107 |
| sat-1-r2-upper-q21 |  | 16 | 2 | medium | medium | medium | medium | sat-1-E093 |
| sat-1-r2-upper-q22 |  | 14 | 3 | medium | medium | medium | medium | sat-1-E094 |
| sat-1-r2-upper-q23 |  | 3 | 3 | hard | hard | hard | hard | sat-1-E095 |
| sat-1-r2-upper-q24 | P | 4 | 2 | medium | medium | medium | medium | sat-1-E096 |
| sat-1-r2-upper-q25 |  | 11 | 29 | medium | medium | – | medium | sat-1-E117 |
| sat-1-r2-upper-q26 |  | 7 | 8 | medium | medium | – | medium | sat-1-E118 |
| sat-1-r2-upper-q27 |  | 26 | 3 | hard | medium | medium | medium | sat-1-E097 |

## m1

Module source `73cd870e863e87d682cc605988654dd7d412a93671851060a062ffba0af58662`. Comparison `a0e01fd9540f5ab55fadfbd75aa2d6bc9ee79c5eb01938f7f7277d3f8190f8bc`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `415d7819c13af24a8b17306943ab65cc540e318330e85cd5d40e241e318e8a1d` | `bd0cf5a93610c200b0c36726e6fd730f6be3045c4663cc6c6a7bb09f9393385b` |
| gpt-terra | `50ba90f5172b123ebce38d7a160df801718f3ee2e8913ea147def32a19bae8d2` | `d0b2dcf090ba4a69e9bfc25648da3afbea7ddd7aa88e3ab14d10e38bfbe53eb7` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-m1-q01 |  | 4 | 3 | easy | easy | – | easy | sat-1-E122 |
| sat-1-m1-q02 |  | 4 | 3 | easy | easy | – | easy | sat-1-E123 |
| sat-1-m1-q03 |  | 3 | 2 | easy | easy | – | easy | sat-1-E124 |
| sat-1-m1-q04 |  | 4 | 3 | medium | medium | – | medium | sat-1-E125 |
| sat-1-m1-q05 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E126 |
| sat-1-m1-q06 |  | 3 | 2 | medium | medium | – | medium | sat-1-E127 |
| sat-1-m1-q07 |  | 3 | 2 | easy | easy | – | easy | sat-1-E128 |
| sat-1-m1-q08 |  | 3 | 3 | medium | medium | – | medium | sat-1-E129 |
| sat-1-m1-q09 |  | 3 | 3 | medium | medium | – | medium | sat-1-E130 |
| sat-1-m1-q10 |  | 3 | 3 | medium | medium | – | medium | sat-1-E131 |
| sat-1-m1-q11 |  | 4 | 3 | easy | easy | – | easy | sat-1-E132 |
| sat-1-m1-q12 |  | 4 | 3 | medium | medium | – | medium | sat-1-E133 |
| sat-1-m1-q13 |  | 3 | 4 | easy | easy | – | easy | sat-1-E134 |
| sat-1-m1-q14 |  | 3 | 4 | medium | medium | – | medium | sat-1-E135 |
| sat-1-m1-q15 |  | 2 | 3 | medium | easy | medium | medium | sat-1-E136 |
| sat-1-m1-q16 |  | 3 | 3 | medium | medium | – | medium | sat-1-E137 |
| sat-1-m1-q17 |  | 4 | 4 | medium | medium | – | medium | sat-1-E138 |
| sat-1-m1-q18 | P | 3 | 3 | medium | medium | – | medium | sat-1-E139 |
| sat-1-m1-q19 |  | 3 | 3 | hard | medium | hard | hard | sat-1-E140 |
| sat-1-m1-q20 | P | 4 | 5 | medium | medium | – | medium | sat-1-E141 |
| sat-1-m1-q21 |  | 4 | 3 | easy | easy | – | easy | sat-1-E142 |
| sat-1-m1-q22 |  | 3 | 3 | medium | medium | – | medium | sat-1-E143 |

## m2-lower

Module source `b461139dd73916bf284757b34e7bc7dc9ad255d9b1f3963adcc10d989195b233`. Comparison `d07286a3a4b8d4bef43381016cd2f844b47c1084bd12b568f741321d0e2e280e`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `67b700470c1a16e86e08692f852569f1719ba633828797cd30628fc9ee32f844` | `ef2cc6109c59761699d3922920bb07ddfe6d69c8cb2acba9adeac18539d769a3` |
| gpt-terra | `730ba018df1c5c8a37266c501f83d5fe4ffefb47cd6c60bf66dadd35523da0ad` | `724e538bfd5d8bd56636cdc0d71be109af6cdb04d1fdcbc1d6f4552899233a5c` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-m2-lower-q01 |  | 4 | 2 | easy | easy | – | easy | sat-1-E144 |
| sat-1-m2-lower-q02 |  | 2 | 3 | easy | easy | – | easy | sat-1-E145 |
| sat-1-m2-lower-q03 |  | 4 | 3 | easy | easy | – | easy | sat-1-E146 |
| sat-1-m2-lower-q04 |  | 2 | 2 | easy | easy | – | easy | sat-1-E147 |
| sat-1-m2-lower-q05 |  | 3 | 3 | easy | easy | – | easy | sat-1-E148 |
| sat-1-m2-lower-q06 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E149 |
| sat-1-m2-lower-q07 |  | 3 | 3 | medium | medium | – | medium | sat-1-E150 |
| sat-1-m2-lower-q08 |  | 3 | 2 | easy | easy | – | easy | sat-1-E151 |
| sat-1-m2-lower-q09 |  | 3 | 3 | medium | easy | easy | easy | sat-1-E152 |
| sat-1-m2-lower-q10 |  | 3 | 2 | easy | easy | – | easy | sat-1-E153 |
| sat-1-m2-lower-q11 |  | 4 | 5 | medium | medium | – | medium | sat-1-E154 |
| sat-1-m2-lower-q12 |  | 2 | 3 | easy | easy | – | easy | sat-1-E155 |
| sat-1-m2-lower-q13 | P | 3 | 3 | easy | easy | – | easy | sat-1-E156 |
| sat-1-m2-lower-q14 | P | 4 | 3 | medium | easy | medium | medium | sat-1-E157 |
| sat-1-m2-lower-q15 |  | 3 | 3 | easy | easy | – | easy | sat-1-E158 |
| sat-1-m2-lower-q16 |  | 3 | 2 | easy | easy | – | easy | sat-1-E159 |
| sat-1-m2-lower-q17 |  | 3 | 3 | easy | easy | – | easy | sat-1-E160 |
| sat-1-m2-lower-q18 |  | 3 | 3 | medium | easy | easy | easy | sat-1-E161 |
| sat-1-m2-lower-q19 |  | 3 | 2 | medium | medium | – | medium | sat-1-E162 |
| sat-1-m2-lower-q20 |  | 3 | 3 | medium | medium | – | medium | sat-1-E163 |
| sat-1-m2-lower-q21 |  | 3 | 3 | medium | medium | – | medium | sat-1-E164 |
| sat-1-m2-lower-q22 |  | 3 | 3 | medium | medium | – | medium | sat-1-E165 |

## m2-upper

Module source `064beaeb9411793f0c6ced9fbac4465de14d1515fab6d83e0778486e13b0aec0`. Comparison `452a4e33da28ca4453ebc2843eadb249e2b31e01387a177f5d80b540e78687ee`.

| Line | Packet SHA-256 | Return SHA-256 |
|---|---|---|
| gpt-astra | `35f92acd86adb03e145ccfe6dac44667815e13d36c2abd5a604391e4f9ea8eb4` | `868bd2a0a6be624f48e015ddb21b158463c7ce5ee6468a227e955d0e0147ba87` |
| gpt-terra | `01c1105790b5e0b5d39b049edaea1d700906a5bdbbc0972af803f46d2a37fee6` | `60cef9d1a5b07f57d5116a9636c5331c44e1886ff6d55784e2232fc134bf09ca` |

| Item | P | Astra s | Terra s | Astra | Terra | Third | Median | Review |
|---|---|---:|---:|---|---|---|---|---|
| sat-1-m2-upper-q01 |  | 3 | 3 | easy | easy | – | easy | sat-1-E166 |
| sat-1-m2-upper-q02 |  | 2 | 3 | easy | easy | – | easy | sat-1-E167 |
| sat-1-m2-upper-q03 |  | 3 | 5 | medium | easy | medium | medium | sat-1-E168 |
| sat-1-m2-upper-q04 |  | 4 | 5 | medium | easy | medium | medium | sat-1-E169 |
| sat-1-m2-upper-q05 |  | 3 | 4 | medium | easy | medium | medium | sat-1-E170 |
| sat-1-m2-upper-q06 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E171 |
| sat-1-m2-upper-q07 |  | 4 | 4 | hard | medium | medium | medium | sat-1-E172 |
| sat-1-m2-upper-q08 |  | 4 | 4 | medium | medium | – | medium | sat-1-E173 |
| sat-1-m2-upper-q09 |  | 3 | 3 | medium | medium | – | medium | sat-1-E174 |
| sat-1-m2-upper-q10 |  | 3 | 4 | medium | easy | medium | medium | sat-1-E175 |
| sat-1-m2-upper-q11 |  | 4 | 4 | hard | medium | hard | hard | sat-1-E176 |
| sat-1-m2-upper-q12 |  | 3 | 3 | medium | easy | medium | medium | sat-1-E177 |
| sat-1-m2-upper-q13 | P | 3 | 3 | medium | easy | medium | medium | sat-1-E178 |
| sat-1-m2-upper-q14 | P | 4 | 3 | hard | medium | hard | hard | sat-1-E179 |
| sat-1-m2-upper-q15 |  | 3 | 3 | medium | medium | – | medium | sat-1-E180 |
| sat-1-m2-upper-q16 |  | 5 | 3 | medium | medium | – | medium | sat-1-E181 |
| sat-1-m2-upper-q17 |  | 5 | 4 | medium | medium | – | medium | sat-1-E182 |
| sat-1-m2-upper-q18 |  | 5 | 4 | medium | medium | – | medium | sat-1-E183 |
| sat-1-m2-upper-q19 |  | 4 | 5 | medium | medium | – | medium | sat-1-E184 |
| sat-1-m2-upper-q20 |  | 5 | 4 | hard | medium | hard | hard | sat-1-E185 |
| sat-1-m2-upper-q21 |  | 3 | 3 | hard | medium | hard | hard | sat-1-E186 |
| sat-1-m2-upper-q22 |  | 6 | 3 | medium | medium | – | medium | sat-1-E187 |

## Pilot third readings before #517

This is the historical record from the pilot. Current ratings for changed questions are in the Reading and Writing tables above.

33 ratings disagreed. A separate model session received only the student material with no target or prior rating. An unchanged hash could retain its prior third rating. These ratings contribute no solve or timing.

| Item | Line | Code | Student packet SHA-256 | Reason |
|---|---|---|---|---|
| sat-1-r1-q10 | gpt-6.2-sol | P03 | `67ef28783832c9d160246728ff68ec060bf695bea5489d9033cd41c6674c5c33` | Students synthesize results across the rearing conditions and check that the main idea also accounts for the mixed-exposure case. |
| sat-1-r1-q12 | gpt-6-luna | P01 | `d5a6396c81b60530b58889cd6ef27f50c86017c2a68a4e56714eff98da566361` | Requires comparing the temperature-related change across species to identify evidence that the effect varies in size. |
| sat-1-r1-q27 | gpt-6.2-sol | P06 | `67ef28783832c9d160246728ff68ec060bf695bea5489d9033cd41c6674c5c33` | Students connect the ferry's limited capacity with the later increase in shipments to support a plausible causal inference. |
| sat-1-r2-lower-q09 | gpt-6.2-sol | P01 | `bcdddd69ab3c3b0a8e7d7bd58627f26a7653707801d0aae400db17a8d5dc06bf` | Students connect the passage’s cause-and-effect details and distinguish the main idea from a supporting detail. |
| sat-1-r2-lower-q11 | gpt-6.2-sol | P02 | `bcdddd69ab3c3b0a8e7d7bd58627f26a7653707801d0aae400db17a8d5dc06bf` | The hypothesis identifies the relevant times, and students can read the two series directly at those points. |
| sat-1-r2-lower-q12 | gpt-6-luna | P01 | `cbb0eed84f43896d0c32f4614c941edf7ae8a0d3886d13aba32cbae06492d7dc` | Requires interpreting the inverse pH scale and selecting a comparison whose frog counts track acidity in the predicted direction. |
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
| sat-1-m2-upper-q05 | gpt-6-luna | P02 | `cbb0eed84f43896d0c32f4614c941edf7ae8a0d3886d13aba32cbae06492d7dc` | Requires setting the height to zero, solving a quadratic, and choosing the positive time. |
| sat-1-m2-upper-q06 | gpt-6.2-sol | P14 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires finding the hourly rate from the graph and using it to recover the fixed fee beyond the plotted segment. |
| sat-1-m2-upper-q07 | gpt-6.2-sol | P03 | `bcdddd69ab3c3b0a8e7d7bd58627f26a7653707801d0aae400db17a8d5dc06bf` | Students find the intersections on both branches, then use their midpoint and the vertex to determine a horizontal distance. |
| sat-1-m2-upper-q10 | gpt-6.2-sol | P12 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires applying exponent rules in sequence while tracking both variables and the numerical coefficient. |
| sat-1-m2-upper-q11 | gpt-6.2-sol | P04 | `bcdddd69ab3c3b0a8e7d7bd58627f26a7653707801d0aae400db17a8d5dc06bf` | Students must model the nitrogen mass in a weighted mixture while also accounting for the difference between the two fertilizer masses. |
| sat-1-m2-upper-q12 | gpt-6.2-sol | P17 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires relating the interval's width to its margin of error and identifying the quantity the interval estimates. |
| sat-1-m2-upper-q13 | gpt-6-luna | P04 | `71162df5622df6243efa3c1c56b9f4201a962dd94c546c4b677dd4bc57647ba0` | Requires composing the functions, solving the resulting quadratic condition, and combining its solutions. |
| sat-1-m2-upper-q14 | gpt-6.2-sol | P16 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires combining information from two nested right triangles to find a trigonometric ratio for the angle between their sloping sides. |
| sat-1-m2-upper-q20 | gpt-6.2-sol | P11 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires rewriting the circle equation and devising a way to turn the line-circle intersection into a chord length. |
| sat-1-m2-upper-q21 | gpt-6.2-sol | P10 | `54d5acc20a27ac3368d97e41497ca173a67ad25983dede4b4e244775defb91da` | Requires reasoning about the feasible region and determining where the objective reaches its maximum under all three inequalities. |
