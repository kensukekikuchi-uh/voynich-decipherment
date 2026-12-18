# C405: how would more labels affect the conditional anchor plan?

If the four initial f75r plaintext word bags were correctly known and the same fixed one-to-one letter map held across all compared sources, the additional held f68 categories could provide redundant candidate word bags. Their actual correct plaintext bags are unknown, and the assumption of a shared key is not tested here.

Run `node replay.cjs F75R F68R1 F68R2 F68R3` with the already-held historical files [f75r](https://voynich.nu/q13/f075r_tr.txt), [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt), [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt). The replay verifies normalized whole-file SHA-256 digests as in C395 and has no network or write behavior. Only the S numbering category in f68r1 and f68r2, and only all numbered records in category X in f68r3, are used. A category is a historical file field, not a visual identification. The accepted L/P types in f75r are unchanged from C402–403.

In each f68 panel keep one whole complete word, ending in `=`, present in both historical H/V at the same number with the same normalized letters. Remove simple editorial comments and synchronization padding `!` within an otherwise eligible letter sequence; do not guess a missing or uncertain letter. The H and V records are versions of the same physical manuscript, not two independent semantic readings.

| Historical category | Same-number H/V positions | Both individually readable | Same shared word (distinct types) | Eligible additional types fully within the 11 active symbols |
| --- | ---: | ---: | ---: | ---: |
| f68r1 S | 29 | 28 | 20 | 3 |
| f68r2 S | 24 | 22 | 15 | 5 |
| f68r3 X (all numbers) | 12 | 8 | 5 | 0 |

The categories give 40 distinct normalized types, two already in the unfiltered f75r additional-word candidate list. After excluding the original training types, candidates with never-exposed letters, and duplicate literal types across pages, the combined pool has 27 fully exposed types (versus 20 from f75r alone). The four ambiguous character pairs have sorted separation supports 2, 4, 12 and 13 (versus 1, 2, 7 and 7 in f75r alone).

In this conditional combined pool, **two** additional bags suffice to distinguish the 12 compatible active maps (two minimal sets of distinct normalized manuscript word types). To remain distinct after any one further known-position bag is missing requires **five** bags (52 minimal sets of distinct normalized manuscript word types). No subset can guarantee correction of one position-unknown wrong additional bag, because at least one symbol pair has support count two in the entire pool. These are hypothetical information requirements, not found word meanings, evidence of actual shared key, or reliability across separate hands or leaves. The three f68 files are parts of the same physical folio, and potential additions should not be described as independent observations. No individual words, source symbols, coordinates or fitted maps are provided.
