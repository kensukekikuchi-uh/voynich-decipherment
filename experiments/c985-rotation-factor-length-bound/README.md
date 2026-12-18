# C985–C989: how long would some contributing words have to be under the old rotation null?

Only the static anonymous C832/C834/C835 proof is used: corrected `experiments/c832-nested-rotation-support/README.md` SHA-256 `e5d244f8ffe35a7fbcb2f9dfb4607b8f693514599e1584948befd53e31c4ccb9`; `expected.jsonl` SHA-256 `4910f397111bb9536675feb8f14bb461d24f4238e4d2870607c0f1dc96c568f1`. The old comparison independently rotates each distinct admitted literal word type, reusing the same rotation when the literal type occurs in both renderings. It is an artificial mechanism, not a null probability for whether a proposed language is right.

## C985: separate the Y and X factors

The one candidate pair with positive probability present at the lower training floor but not at the higher training floor has exact old probability p=9/1280. Let Q be the product of the lengths of the distinct held types containing the shared final-only Y, pooled across f68r H/V. The cited constraints are Q<=141, two or three contributing types of length at least three, and at most five types of length at least two; a possible one-letter type multiplies by one. Keeping all Y endings has probability 1/Q. Conditional on that, a Y-bearing type cannot end in X, and the relevant Y-free types supply factors (L-c)/L, where L is the type length and 1<=c<L counts X occurrences in that type. There is at least one such factor.

Their exact product is q=9Q/1280. Since the factors are at most one, **each** relevant factor is at least q. It is also at most 1-1/L. Thus every relevant Y-free type must have length at least ceil(1280/(1280-9Q)). For Q=141, this one-factor bound alone already requires every contributing type to have at least 117 characters in the normalized editorial representation.

## C986: what a single anonymous maximum length would tell us

For a hypothetical maximum M covering **all** admitted held types in the old two-rendering H/V cohort, both the Y factors and the relevant Y-free lengths are at most M. This means q<=1-1/M. If q>(1-1/M)^2, at most one factor can contribute. Then 1-q must have a reduced denominator at most M.

A fuller arithmetic check enumerates the allowed Y-length products, then enumerates only reduced positive factors (L-c)/L of denominator at most M and at least q. A reduced factor lifts to a length and count within M by taking its reduced denominator and its loss numerator. Reusing the same factor value for different types is allowed in this relaxation. The longest factor list worth testing has h satisfying (1-1/M)^h>=q. The search takes factors in a fixed nonincreasing order and computes the exact remaining rational; this explores every list in the **factor model**, not every set of historical words.

| Hypothetical maximum M | Upper Q from the one-factor screen | Upper Q after exact abstract factor search |
|---:|---:|---:|
| 5 | 90 | 80 |
| 8 | 108 | 80 |
| 12 | 128 | 128 |
| 20 | 128 | 128 |
| 32 | 133 | 128 |
| 64 | 140 | 140 |
| 116 | 140 | 140 |
| 117 | 140 | 140 |

The last column is an attained maximum of the arithmetic relaxation: each surviving product has a compatible list of abstract factors. It does not require them to arise from the actual same set of held words, satisfy every other X candidate’s contributions, or realize the old full position count.

## C987–C989: the very top of the old bound needs a particularly large length

At Q=141 the exact conditional product must be 1269/1280. The denominator cap M=363 is impossible in the arithmetic search, while M=364 is possible with factors 329/330, 351/352 and 363/364. Both caps allow at most three contributors under (1-1/M)^h>=q, so checking those lengths proves that **364 is the smallest maximum length for Q=141 in this relaxation**, not that such words exist in the manuscript or in the archived cohort. As a Y-length product, 141 itself can arise abstractly as 3*47 within those caps; this is not a recovered length multiset.

The existing anonymous archive does not report the maximum admitted held type length. A verified aggregate maximum would be useful precisely because it need not reveal any candidate identity or spelling; without it these are conditional bounds only. They could narrow the older rotation calculation, not validate a decipherment, a correct Y or X, a physical inventory, or a distribution of word lengths.

## Replay

`node replay.cjs | diff - expected.jsonl`

The source-free replay uses exact integer rational feasibility, not the earlier term generator or any manuscript input.
