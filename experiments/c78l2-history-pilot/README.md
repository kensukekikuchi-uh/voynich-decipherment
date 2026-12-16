# C78-L2 | Pilot lower bound for all many-to-one keys at order three

**Undecided.** Even after eight rounds, the rigorous bound for one model/target remains below the cost of the direct model. No key attaining the bound has been found or asserted. A lower bound below the comparator is neither a matching key nor evidence in favor of a language.

| Quantity | Integer units | Bits per scored position |
| --- | ---: | ---: |
| Initial lower bound | 2,289,197,031 | 2.1234 |
| Final lower bound | 2,387,192,305 | 2.2143 |
| Direct manuscript comparator | 3,149,012,472 | 2.9210 |

The remaining gap is 761,820,167 integer units, about 0.70665 bit per position. Of the increase of 97,995,274, selective row refinement adds 30,437,853 and message redistribution adds 67,557,421. There are 1,310 distinct input histories and 16,937,935 local entries. Only 20,945 entries receive the tighter treatment. The rest retain valid bounds; none is deleted.

## Scope

This is a diagnostic on **one** previously studied branch, GZLG+ U of C61-L. The [G reference](https://hdl.handle.net/21.11113/4gssq.0) is Grimmelshausen's *Simplicissimus*, Borcherdt edition, [TextGrid metadata](https://textgridrep.de/browse/4gss0.0), first three books, 92,845 retained words. [ZL3b-n.txt](https://github.com/tobrien6/voynich-manuscript-research/blob/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw/ZL3b-n.txt) supplies ZL P0 words, G grouped units in forward order, training on odd B, evaluating even B. U contains the 2,400 held word occurrences of length at least two not in training and using only the 30 training symbols; 16,450 positions including one terminal event per word. Neither the other branches nor a natural-language prior is adjudicated.

## Why this covers every table

Every one of the 26^30 functions from input units to letters is allowed. Each English-alphabet output letter may have multiple source aliases with nonnegative shares totaling at most one. A single share applies to all occurrences of the same unit. Even these shares can be chosen knowing U. The best split at a fixed mapping is proportional to the U counts w of the units in that letter bucket, by nonnegativity of relative entropy. Zero-weight units do not affect the likelihood. No unused probability is reassigned. Terminal events take no alias share.

The order-three model pads the start of each word with three sentinels. It smooths the unigram with add-one and each further order with eight pseudo-events from the suffix distribution. Both models include a terminal symbol; the direct model additionally has an unknown class. It charges the ceiling of 65,536 times the negative binary log probability at each event. For the external model we bound even the unrounded continuous cost in the same units.

1. Group observations by their three-unit history. Each group gets a tensor over the distinct units in that history; repeated units share a coordinate. One entry fixes their letters and thus a **single** common reference row for all successors. Denote the output probabilities by q/Q, with q sorted descending on letters only and S the corresponding prefix sums. Any i distinct successor probabilities sum to at most S_i/Q by the alias constraint. Sort nonterminal counts c decreasing, with d positive counts and total C. A first bound uses c_i times the floor cost for i Q/S_i, by rearrangement and the ceiling on the i-th largest probability. A second uses the empirical entropy plus the cost of the total mass deficit at S_d/Q. Take the larger and add the terminal cost with a floor.
2. Tighten at most two previously unrefined entries per tensor per round, selected by current value then lexicographic index. Use the pooled-prefix relaxation from C64/C66/C70: join adjacent blocks while their count-to-capacity ratios fail to decrease, treating positive counts over zero capacity as infinite. The optimum relaxed probability of a member is proportional to its count within its final block. Split the gap from that optimum into a nonnegative scalar log remainder and a sum of nonnegative capacity slacks. Bound the former using the possible bucket masses of each successor; bound the latter at each block end by the sum of positive shortfalls relative to the last capacity in that block. The latter inequality follows by removing the shortfall coordinates and bounding the remaining mass by the shorter sorted prefix. The code uses the C66 integer rounding toward the minimum and rational bounds on 1/ln(2). Known masses in a history count once per distinct unit. Unknown successor letters are minimized independently. Only positive improvements over the original cheap bound are added.
3. For one input unit at a time, find each incident tensor's minimum for each possible fixed letter. Redistribute their sum evenly by integer quotient and remainder, in history order. This changes each original slice by its new assigned value minus its previous minimum; for every full assignment the shifts sum to zero. Tensors stay nonnegative. Every receiving tensor is minimized at a letter with the smallest total because its assigned value is nondecreasing in that total. Thus the sum of factor minima cannot fall. Sweep once per round, alternating directions and beginning in increasing input-rank order.

This is not a search that declares unexplored choices impossible. Shared-letter consistency across all histories and the global alias constraints remain relaxed. There is no claim about the correct language or the meaning of any word.

## Replay

Python 3 with NumPy, assertions on, one CPU. Supply authorized copies of the two files above, not a tree of unrelated transcriptions. In this directory, Bash:

```bash
set -o pipefail
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B bound78.py "$ZL_FILE" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

No network or file writes. Three compact JSON lines: [toy checks, input digests and sizes], the C61 direct U comparator [order-one cost, order-three cost, wordwise digest, null], and [initial sum, eight rounds of (post-refinement sum, post-redistribution sum, number refined, index digest), last sum, exceeds comparator]. The staged experiment recorded exposure before direct-model reproduction and froze both before computing this bound. The bundled version verifies those receipts automatically. The assembled replay reproduced all 1,271 output bytes on verified sources provided in memory. The small-domain tests compared exact rational likelihoods, every full assignment and conservation under updates.

Rule, pretest, direct replay, bound, independent comparison SHA-256:
```
66a4cdd95444bada678e7f00ddf2f6269dfa0ec28fd48ed9e7cb43b51e3eabad
a82d0a6414d585b5fcfa04e4c6e654eb32ec9454f41c306eb71964acd373f7df
3fa87b6a958a4a86ba887fb0aad0f9010f1718b2762e15b14de381a20933525e
d0b62fea5c13479a64be9aa75236b2bc6a10b8a12b226bbeea5fe866cd842596
0957ab87df6917a9259f214f58d89d6ca92acc3d6aa6b8e276ea95d5c56a2621
```
