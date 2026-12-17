# C131-X | Eight common characters across the two posted examples

Can the same eight characters, each occurring **once in each item**, all have identical spellings across the items? At the unique best spacing of the rooster example (S=106), **not at widths of 1–12 letters**, despite sufficient room. An unrestricted upper width makes the same placement feasible. Requiring two or more letters per unmarked source character, however, rules out all 6,435 placements even without an upper limit.

| Allowed width | Placements fitting all gap lengths | Placements matching all eight pairs | Best S among matches |
|---|---:|---:|---:|
| 1–12 | 150 | 2 | 361 |
| 1 or more | 2,686 | 298 | 106 |
| 2–12 | 112 | 0 | — |
| 2 or more | 704 | 0 | — |
| 3–12 | 0 | 0 | — |
| 3 or more | 16 | 0 | — |
| 4–12 / 4 or more | 0 / 0 | 0 / 0 | — |

A placement is a choice of eight possible markers in the rooster target, not a recovered key. Even the 298 positive results need not use the same spellings as each other. Only 62 use exactly four canonical markers. Three settings with at most two large spacing errors all work at unrestricted width starting at one; none works with the upper bound twelve.

## What the constraint does and does not say

Use the [September rooster pair](https://voynich.ninja/thread-4746-page-84.html) in C128 and the [October bee-larva pair](https://voynich.ninja/thread-4746-page-104.html) in C129–130. Keep the five posted bee-larva markers fixed and allow the six marker forms in the rooster item. The two items share ten non-primary-marker characters. Exclude both characters with a within-item recurrence and treat all occurrences outside the eight specified cross-item pairs as unrelated. **None** of the within-item consistency checks from C128 or C130 is required here. The joint problem has 15 gaps, eight repeated types and 87 free occurrences. No word boundaries, injections or prefix conditions. Other characters may collide. No target letter may be inserted, omitted or reordered.

For each pair, branch over every shared nonempty substring that leaves enough and not too many letters in the residual spans. A free span of n occurrences admits exactly lengths nd through nW. Placing more constraints can only shrink a domain, so an empty domain is a certificate of failure. A success is checked by constructing complete segmentations in memory. This is a permissive existence test of two known examples, not a prediction of a third item, a unique encoding, a language identification, or a translation.

## Offline replay

Python 3 and NumPy, with the checked C128 and C126 siblings:

```sh
sha256sum -c SHA256SUMS
python -B cross_item.py --toys
python -B cross_item.py --aggregates
python -B cross_item.py LOCAL_TWO_LINES BLAR_44 BLAR_236
```

Use C126's two complete lines and C130's two files. No original material, spellings or solutions are included. The first two smoke checks passed in memory. Expected line 1: prior preflight digest, the two bee-input digests, paired-ID digest, singleton and paired counts, length-flag matrix digest and column sums. Line 2: digest of the ordered 6,435 × 8 score array (−1 length failure, 0 infeasible after length checks, 1 feasible), aggregate tables. C128 group labels apply to rooster placements. Each lists [choices, length accepted, feasible, minimum S or −1] in order d=1,2,3,4 and within each d, W=12 then 361 (no effective cap).

Registration `485a1a8021f862000e56877051d34c3b5c6a4355626609bb4ce35c3fcefe6203`. Primary checks: 480 synthetic cases against 5,485 partitions. Independent preflight and results matched byte for byte after correcting a displayed table extraction in a separate input-only supplement; all 3,668 length-feasible cases decided and 300 successful branches rechecked. Comparison SHA-256 `d29d4436053da1637b22db70570c4d5d52548eade32c15b6cb860f99e8293599`.
