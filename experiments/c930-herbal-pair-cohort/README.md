# C930–C933: does dropping one transcription reveal more strict herbal openings?

C268 froze the named-example exclusions, then scored the same fixed 14 written units against the fixed first P0 opening word under its prior rules. If that opening is impure, it is ineligible; no later word replaces it. Four of the 90 faces eligible in all three editions have a single division into units in each edition and the same normalized spelling. C656–C658 studied positive vote allocations **within** the common 90. This follow-up recomputes what is forced when either the denominator or the condition is changed. It does not fetch data, recover any new source word, or claim a semantic reading.

## Input pins

- `experiments/c268-outside-examples/README.md` SHA-256 `7b516da459a8f82600efcff16ed08197fd386d41248db616010d455dafc3b047`; `expected.jsonl` SHA-256 `1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d`.
- `experiments/c656-common-cohort-coverage/README.md` SHA-256 `d35e2d264f5bbeda4a0cfb191a3278e82bb40bf9db5d4c549f0f37c9fc14c285`; `expected.jsonl` SHA-256 `d762ff3c2725e266cd4d7b8eb1134728c28d76c7e33552da43908bf7da632a46`.

## C930: retain ZL and the strict rule

A strict pair must have a unique division in **both** editions and the same normalized spelling. ZL has only four one-division passes among all 91 admitted faces, and the archive's four triple strict passes use all four. Both ZL–IT and ZL–RF therefore return **the same four faces** when tested on whatever positions are eligible in those two editions. Each denominator is 90 or 91. It is impossible for both denominators to be 91: the sole ZL-admitted face outside the triple intersection cannot be eligible in both other editions. A rate change from 4/90 to 4/91 would be entirely due to the different denominator.

## C931: change the condition explicitly

If each edition need only have **some** complete division, with no same-spelling requirement, ZL has one additional possible face (with multiple divisions). The joint ZL-pair pass totals can be (4,4), (4,5), or (5,4). They cannot both be 5: the additional ZL face would then be a fifth triple pass, contrary to the archived counts. 

If the same normalized spelling is still required while allowing multiple divisions, the number of divisions is identical in the two editions because both use the same unit inventory. IT has no multiple-division pass. Therefore ZL–IT still has exactly four. ZL–RF could admit a fifth only by pairing the respective multiple-division passes with the same normalized spelling; the archives do not reveal whether they match. For the same reason any IT–RF pair that passes with a shared spelling and any complete division also meets the strict rule.

## C932–C933: drop ZL and switch to an independently specified IT/RF cohort

IT's 120 eligible faces include ten single-division passes. RF's 118 include eight single-division passes and one multiple-division pass. Their strict shared total is consistent with **4 through 8** using only the anonymous margins. The 90 triple-eligible faces contain four strict passes and at most one further IT/RF strict pass, because apart from the four there is just one double-positive position. Choosing an IT/RF comparison of size D, where 90 <= D <= 118, therefore gives the sharp anonymous ceiling **min(8, 5 + D - 90)**. The lower bound is always four. The table records how opportunity and pass counts move together:

| D | Possible number of strict IT/RF passes |
|---:|:---|
| 90 | 4–5 |
| 91 | 4–6 |
| 92 | 4–7 |
| 93–118 | 4–8 |

To attain the upper bound in an anonymous completion, put the double positive in IT/RF with a shared unique spelling, put the remaining common singleton positive in ZL with multiple divisions, and assign up to three remaining RF unique positives to distinct IT positive locations outside the common 90, as D permits. RF's one multiple-division pass can stay outside the common 90. For the lower bound, the same counts need no matching spellings beyond the four forced cases. Unfilled eligibility slots do not require equality. These constructions impose only the published margins and do not represent actual recurrence or pair membership.

If the three outside-example face rosters could be independently shown to be the same set of 121, inclusion-exclusion would narrow D to 117 or 118. Equal roster counts alone are not that identity check. D=90 through 118 is the range in the stated anonymous model without that assumption, not a set of observed sample sizes.

The replay enumerates permitted common-singleton/double-positive edition assignments and outside-availability margins. The 139 possible (D, strict count) pairs are possible anonymous outcomes, not frequencies or probabilities. The four forced faces are the already archived ones, not four new readings or independent folios. Ignoring a transcription does not change the semantic evidence, which remains unconfirmed.

## Replay

`node replay.cjs | diff - expected.jsonl`

The source-free replay only uses the pinned anonymous counts. No past source-dependent code, original transcription, images, spellings, or exact face IDs are read or emitted.
