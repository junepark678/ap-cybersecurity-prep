# Keyed review of sat-4-m2-upper-q09

Review date 2026-12-23 UTC. Reviewer model `gpt-6.2-sol`, family `openai`, line `gpt-sol`. Possible prior editorial exposure. This is an independent offline keyed review with no new solve credit.

## Original item

Git source `7f46fac1:items/sat/sat-4/sat-4-m2-upper-q09.yaml` (revision 1).

> A rectangular panel has a perimeter of (44) centimeters and a width of (7) centimeters. What is its area, in square centimeters?

- A. 49
- B. 77
- C. 105
- D. 112

## Adjudication

**Revise for presentation.** Remove the literal parentheses around 44 and 7 in both the stem and its parameter binding. They read as stray formatting and the original YAML confirms they are part of the item text. The quantities and units are clear. Half the perimeter is 22 cm, so the missing side is 15 cm and the unique area is 105 square centimeters (C).

**Skill assignment.** Retain M-GT-01 (area and volume). Deriving a rectangle side from the perimeter serves the requested area calculation. Both solvers rated the item easy against the medium plan (90 seconds). The direct computation supports the easy estimate, but two model timings cannot establish student difficulty. The presentation edit alone will not increase the difficulty.

Superseded `item_hash` for the recommended revision is `f548bed9ae0935322c54127aefc5eb2c074e09fe801e399e4c047f939efc0d7c`.

## Sealed solver evidence

Both solvers agreed with the author key **C**. No key dissent. Both solvers are from the author's model family, OpenAI.

- gpt-6.3-astra (family `openai`, line `gpt-astra`) chose **C**, rated it easy, and recorded 5 seconds (measured). Length plus width equals 44/2 = 22, so the length is 15. The area is 15 × 7 = 105. Flagged other. “The parentheses around 44 and 7 appear unnecessary and look like stray formatting.”
  - Answer SHA-256 `292a9148af1c100cc58a756f3003ff679c15c051ac75cb61879f0029be6cedbd`
  - Packet SHA-256 `9bb518595271cf177166e4cbc6d0b47dfdb41c69d9884cdf9670fef8e7fad787`
  - Git directory `3e629cf9:reviews/sat/sat-4/timed/m2-upper/df61018cca2bbfcc1402f10f6032fcaa5c54bd69f60ce578339fed162a4e4783/gpt-astra/`
- gpt-6.1-terra (family `openai`, line `gpt-terra`) chose **C**, rated it easy, and recorded 3 seconds (measured). Length plus width is 22, so length is 15 and area is 15×7=105. Reported no issues.
  - Answer SHA-256 `377b738b768055b2f67cf72e0116e31322aab58649ce7f9f3af0e56f3ca690d2`
  - Packet SHA-256 `deef9ea16c8172d32fe0880505d8a94de5ea27ef668cda2fbeae04777e0b7d2f`
  - Git directory `3e629cf9:reviews/sat/sat-4/timed/m2-upper/df61018cca2bbfcc1402f10f6032fcaa5c54bd69f60ce578339fed162a4e4783/gpt-terra/`

Recomputed SHA-256 over the committed answer bytes and matched both seals and comparison rows. The answer headers match the seals' packet identifiers and solver models. The sealed source SHA-256 recorded in the comparison is `df61018cca2bbfcc1402f10f6032fcaa5c54bd69f60ce578339fed162a4e4783`. The question above comes from the specified item revision and matches the solver feedback and answer choices. Packet bytes were outside the supplied records, so the packet digests were checked for agreement across records.
