# C1008–C1012: anonymous length information encoded in exact artificial-rotation denominators

The sole source is the C324 archived reduction in `experiments/c323-positional-proxy/README.md` SHA-256 `dfe8bbc4fdcf5d26b7d2d267ad39e957e97c3c77b5c0c622043734a0acc95f88`, and `expected.jsonl` SHA-256 `b8b0775e51a37b072b22ccf45c2f7d1fda4726f2778a9a7a98d19843a206f439`. These expected counts were computed for artificial rotations on 77 pooled literal word types in f68r H and V. An identical literal type receives one shared rotation across versions. No original text, actual length list or identity is reopened.

## C1008–C1009: use reduced denominators without assuming independent hypotheses

For one candidate pair the artificial survival probability multiplies one term per relevant pooled type: each term counts allowed offsets for that type over its length L. Its reduced denominator divides the product of such lengths. A sum of these probabilities, without any assumption of independence between candidate-pair successes, has reduced denominator dividing the least common multiple of the individual denominators. That least common multiple divides the product of lengths in the union of relevant types, each literal type counted once.

The two archived expected counts are already reduced. The lower training floor expectation has denominator 2^30 * 3^8 * 7. The stricter floor's is 2^30 * 3^8 * 5 * 7. The two pair sets are nested with the same rotation mechanism and six versus five positive terms, so the difference is exactly the one removed positive term, 9/1280, with denominator 2^8 * 5. Consequently the floor-five expectation requires at least one relevant pooled type whose length is a multiple of seven. The removed pair specifically requires at least one relevant type whose length is a multiple of five. These two types might coincide unless the maximum length is below 35. In particular the actual maximum is at least seven **under the stated rotation-input definition**, but no exact maximum is obtained. The conditional factor examples at M=5 in C985 were a relaxation of other marginal constraints, not models of this entire expectation.

In addition, at least one floor-five term has a reduced denominator with a factor 2^30, and some term has a factor 3^8; they need not be the same term. These statements follow from an LCM, not from identifying a candidate or expression in the manuscript.

## C1010: a lower bound on total length, not a list of lengths

Iterating ab-1 >= (a-1)+(b-1) over the prime factors of L shows that L-1 is at least the sum of (p-1) times the exponent of p in L. Counting just 2, 3, 5 and 7 and combining the required floor-five denominator exponents gives at least 30 + 2*8 + 4 + 6 = **56 slots beyond one per pooled type**. Since the original admitted union has 77 distinct literal types, their total length is at least **133 letter positions in this representation**. The actual positions, individual lengths, and printed words are not reconstructed.

If the entire admission alphabet is fixed to the 26 lowercase ASCII characters, there is a further conditional bound. The six positive terms share one final role and distinct nonfinal roles. None of those six nonfinal characters can occur as a one-letter type, because its only rotation would be a forbidden terminal occurrence. At most 20 singleton types then remain available, and at least 57 of the 77 types have length at least two. Apply L-2 >= sum((p-2)·v_p(L)) to the latter, using ab-2 >= (a-2)+(b-2) for integer factors at least two. Adding the needed exponents of 3, 5 and 7 gives at least 77+57+8+3+5 = **150** characters if that alphabet condition is imposed. This is not an observed word-list length.

## C1011–C1012: conditional type support if an independent length cap is later known

For a hypothetical maximum M, enumerate integer lengths from 2 through M and their contributions to the needed prime powers. The replay solves the minimum number of lengths whose product contains the required powers, clipping the counted exponents at the required values. Each selected length may appear more than once because distinct word types can have the same length. This is exactly the following arithmetic relaxation, not a reconstruction of the probabilities or the words:

| Hypothetical maximum M | At least this many pooled types needed just to cover the floor-five denominator |
|---:|---:|
| 7 | 21 |
| 8 | 18 |
| 12 | 15 |
| 20 | 12 |
| 32 | 10 |
| 64 | 9 |
| 117 | 8 |

The abstract witness lists in the replay meet the divisor requirement only. They need not realize any of the actual numerator, positional rules, or number of candidates with positive probability. Likewise, at least one term individually needs enough factors to supply 2^30 and another may be needed to supply 3^8; the replay includes those separate simple lower bounds under the same hypothetical caps.

No first-letter or last-letter value, actual word, independent identity, or manuscript reading is inferred. This is information about the already frozen artificial calculation on editorial word types, not a significance test or evidence for any language.

## Replay

`node replay.cjs | diff - expected.jsonl`

The standalone source-free replay reduces fractions with exact integers and computes shortest anonymous factor covers. No earlier replay or text is loaded.
