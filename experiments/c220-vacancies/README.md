# C220-V | Does separating empty slots from extra labels save a two-part zodiac index?

This is a sensitivity analysis, not a reconstruction of the diagrams. A simple ten-row by thirty-column grid with one omitted observation failed the singleton check in [C219](../c219-coordinates/). But one missing position and two missing positions plus an off-grid label are different physical hypotheses. The [public account of f70v2](https://www.voynich.nu/q10/index.html) places 29 labels by figures and one by a more central star. The account motivates the distinction, not the assumption that the central label is a non-grid item or that the catalogue and the 299-entry list count the same things.

## Test

On a full grid each row (sign) and column (nominal position) has its own code; code collisions on each axis are permitted. Whole spellings agree if and only if both codes agree. Remove exactly v distinct cells and add v−1 labels. The coordinates, spelling names and order are not observed in this test. The profile targets are as in C219:

* A: 348 possible multiplicity profiles for 299 labels, 238 singletons, largest frequency five.
* B: 52 profiles after additional rank and weighted-count restrictions in [C212](../c212-ranks/).
* C: two more restrictive alternatives under C212's provisional interpretation of the correction to the companion list. These alternatives are **conditional** on a single addition and the inherited counts, not proven historical data.

Under rule S at most one cell per physical row may be vacant. R adds the condition that vacancies are in the same physical column and D that they are all in different physical columns. Neither counts distinct *code classes* instead of physical columns. F makes no restriction beyond distinct cells. Under U the extra labels may repeat spellings among themselves and from the occupied grid; X requires every extra to occur just once in the final list.

## Results

For S-U, the primary comparison, here are the numbers of compatible target profiles, not the numbers of arrangements and not probabilities.

|Family|v=1|2|3|4|5|6|7|8|9|10|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|A|0|1|5|18|37|81|129|179|221|272|
|B|0|0|1|4|8|15|23|30|37|48|
|C|0|0|0|0|0|0|0|0|1|2|

At least two vacancies and one extra are needed for A, three and two for B, nine and eight for C. No B or C profile fits S-X at any tested number of vacancies. Thus under S a fit to B or C must have **at least one extra label that occurs more than once in the final list**. This alone does not show that it repeats a grid spelling. R-U and D-U cannot fit C even with ten vacancies: under this interpretation vacancies in both matching and differing nominal positions are needed. F-U is an exact cross-check of C219, not new evidence. The rest of the output is provided for the full set of controls.

## Exhaustiveness

Let each remaining grid spelling of size n need one different target spelling with capacity >=n. Test componentwise dominance in cumulative counts by multiplicity (layers): at each j the number of grid types with at least j occurrences cannot exceed the number of target types meeting that threshold. This is sufficient by matching descending ranks. For U the spare capacities, including wholly unused target types, can absorb the v-1 additional labels. For X remove v-1 final singleton types; the remaining capacities must match exactly since total counts agree.
F-U minimum vacancies equal sum_j max(0,P_j−T_j) with P the full grid layers and T the 299 target layers. Every vacancy reduces just one layer; sorting both sides and removing each type's excess attains the sum. Any higher v also works, since one can put the deleted observation back as an external label. The minimum is one plus the former C219 substitution count: one omission free, each remaining excess token can be substituted, and every such replacement is equivalent to another deletion and one addition. F-X is possible iff every trimmed target layer is bounded by the original layer. 
It is sufficient to enumerate all partitions of the row and column counts into class sizes. For the other three laws, enumerate a slot or no slot independently for each physical row whose row code also occurs on another row. Remove cells and decrement layers of their shared types, respecting repeated or distinct column requirements on physical columns. On a singleton row, each vacancy costs a single layer at j equal to the multiplicity of that column code, independent of other singleton rows' choices. Under S any available multiplicity may be used repeatedly; under D the number of uses cannot exceed remaining physical columns of that multiplicity; under R repeat only one physical column, including any already used. These allocations are both necessary and realizable by distributing the choices over different singleton rows. 
Pruning: adding an observation cannot decrease the number of tokens belonging to repeated types, and deleting one decreases it by at most two. At most 61 + 2v tokens of the full grid can lie in repeats. We extend this check to v=11 only to verify the C219 maximal cost. Small grids with all unique or all identical codes and fully empty post-deletion grids are included in synthetic tests, with arbitrary v−1 extras exactly as above.

## Reproduction

Node.js 18+; no network. Run in this directory with the sibling aggregate files from [C210](../c210-hands/), C212 and C219:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

The toy suite covers 15 small shapes, 4,494 direct deletion cases, 102 shape/profile combinations and 2,008 binary checks. Pruning reduces the inventory in 17 cases. Tests and full replay were run in V8 with the inputs in memory. A separate implementation with a different allocation argument reproduced the compact output, including all profile-mask digests, byte for byte.

The output is one compact JSON array with LF. Each record gives [vacancy law, addition law, family, profile count, counts for v from 1 to 10, number fitting at least one v, SHA-256]. The digest is over compact JSON with LF of the integer-lexicographic rows [f1,f2,f3,f4,f5,mask], where fk counts spellings of multiplicity k and bit v−1 marks feasibility at v. No individual label, reading, image or position is included.
