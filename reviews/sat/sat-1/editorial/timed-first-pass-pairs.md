# SAT-1 first-pass timed returns: historical record

Four first-pass pairs were imported and compared from the sealed project return records. All first-pass returns are superseded pending fresh module solves. This is a historical record, not a current timing approval.

## Measurement method

Per-item elapsed time is measured with a monotonic clock from reveal of that item (`start_ns = monotonic_ns()`) until the answer is accepted/submitted (`end = monotonic_ns()` in `put`). The recorded duration is rounded to nearest whole second with a one-second minimum. Tool invocation and response latency during that reveal-to-submit interval is included; idle time between items is not. Epoch timestamps are recorded for audit but do not calculate elapsed duration.

## Module pairs

### Reading 1 (`r1`)

- Items: 27; source SHA-256: `faa2210753682616f0557f124ca9c11b282999bd16a7bd9c50d7cb7b5257e5a8`.
- Import return SHA-256: `f9237614c8db9aea7aab8b259afc135db56c37beddcb23ebed287842b9c178b4`; comparison return SHA-256: `62734c82d636f7f851a0fab3081fa5304d4abef6d74a9487de4b3345853a6f9e`.
- Import-verified canonical comparison SHA-256: `b677408514efc32fed5c84bcc1288ebea21edb68c8e7d3a6d883bd5a1907f987`.
- Sealed answer return SHA-256 values (Astra, Terra): `5dbf75a5d37bc210ed9ddec7957daf8fcaf91df2d99b299130812994e151f66f`, `b248cb5c0fd7e9690739cd5d60b6f9cef6f26f8f48c34aa6c5416f9f2fdf8a37`.
- Module total: 142 recorded seconds across both solvers (82 Astra; 60 Terra).
- Differing difficulty ratings: 4/27 (`sat-1-r1-q12, sat-1-r1-q13, sat-1-r1-q22, sat-1-r1-q27`)
- Verification: importing projection's `comparison_sha256` matches the canonical comparison report; both source hashes, both seals, item coverage and sealed answer hashes agree.

### Math 1 (`m1`)

- Items: 22; source SHA-256: `24a0099efb6d82fdc708f62a545d72ce303be8d4bcbd6e27cadd879ad0f768aa`.
- Import return SHA-256: `1b89fc4f1d2bc37b2c4d1d7fefc5e5842d87e1d93ba259f5c62b61301124ae88`; comparison return SHA-256: `d2844e5a81d683fac5147a1328eb08ac2e9f9efe452c39f066073ff11bdbcade`.
- Import-verified canonical comparison SHA-256: `4bdee9d0935d69c3fcf619f431f7692f820f01dd768aab9da6077b867f50129d`.
- Sealed answer return SHA-256 values (Astra, Terra): `c8188a8c38b6cff9247a04c7405bf0313b36941d18b83bc49214c47dd6f47e59`, `2a25fbe4fa3841ce95a4996320990414f8f7c4b18d70ad6321f8db3d164cddaf`.
- Module total: 153 recorded seconds across both solvers (76 Astra; 77 Terra).
- Differing difficulty ratings: 2/22 (`sat-1-m1-q06, sat-1-m1-q19`)
- Verification: importing projection's `comparison_sha256` matches the canonical comparison report; both source hashes, both seals, item coverage and sealed answer hashes agree.

### Reading 2 lower (`r2-lower`)

- Items: 27; source SHA-256: `eb534b411ffad896a17ccc49f8f6a2fa5816ae1d5dbbf9d3ca051ab95f901eea`.
- Import return SHA-256: `fc683fc12203cde123acc05b20cb85c1193d46a0f5dc48350a0508ac05f030ec`; comparison return SHA-256: `9891b76bf09b5f769e014af68fc2343bad59eedea4c206bfb152bf710ef02085`.
- Import-verified canonical comparison SHA-256: `e6a5b277d164c183e6d5926eeadf1270532c8ac5cb4d5f5d417b0b13e04a3ea5`.
- Sealed answer return SHA-256 values (Astra, Terra): `34e0e8b14c6711e645a69c4c7cef854ab2f3f325e78ce607d1ec877a5ce5c3a4`, `62372984f09edc4679e331cbbe14142e4c68ff2e4da09b35e3057e811a44e40b`.
- Module total: 182 recorded seconds across both solvers (116 Astra; 66 Terra).
- Differing difficulty ratings: 3/27 (`sat-1-r2-lower-q12, sat-1-r2-lower-q14, sat-1-r2-lower-q27`)
- Verification: importing projection's `comparison_sha256` matches the canonical comparison report; both source hashes, both seals, item coverage and sealed answer hashes agree.

### Math 2 upper (`m2-upper`)

- Items: 22; source SHA-256: `76e5624562f6a478996bd11856893054a3b75b0046175b964ca1a967653e1b4d`.
- Import return SHA-256: `c65a95ae47c80397e4cd579bc5147e2765596daf3f227450f3d289b52d85646c`; comparison return SHA-256: `7c7802ae58f3cfdf4ff79314144a55dc947cf58893cfb6f5b15f53a9b3dfc167`.
- Import-verified canonical comparison SHA-256: `8307f33fa3bcae9f328b2c212b04db861025f6de4ebb86ec47b9b1916b4ce513`.
- Sealed answer return SHA-256 values (Astra, Terra): `3928b28b18911276ef36873ea895da33cf7ccc697154fc6ad1b9d62f138b6a96`, `2f15333fb1277b078c552429b829cec6986c4e78ef155a1ac0aecd4d9c6ebcd5`.
- Module total: 141 recorded seconds across both solvers (77 Astra; 64 Terra).
- Differing difficulty ratings: 2/22 (`sat-1-m2-upper-q03, sat-1-m2-upper-q21`)
- Verification: importing projection's `comparison_sha256` matches the canonical comparison report; both source hashes, both seals, item coverage and sealed answer hashes agree.
