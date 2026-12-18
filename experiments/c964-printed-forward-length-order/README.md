# C964–C968: can the printed forward order be rescued by omitting a few whole words without changing lengths?

This analysis is limited to the one ten-word printed example summarized in the existing C329 and C947 records. It uses no word strings, actual length sequence, image, or historical reading. The archived exact comparison was at the level of recorded word lengths: the presented order had zero equal-length alignments, reversing its whole-word order had one, and allowing arbitrary equal-length positional bijections had 72.

## Pinned aggregates

- `experiments/c329-printed-example-distance/README.md` SHA-256 `6ce2edc77b734138c76ee5dfde9f1d99ef988423812ec8d1fa564b91c942dc0a`; `expected.jsonl` SHA-256 `d882408eaf293e941a2ef99f49582a9163a76dacfe261928c73e7604151e41ac`.
- `experiments/c947-positive-price-residual-controls/expected.jsonl` SHA-256 `cf84af426061cf497ef2c076d1e2ebb6e95a2ea4a978eae2a9005c0306ce3a0b`.

## C964–C965: retain lengths and original direction, omit complete paired words

In the archived length test, reverse alignment means the two length-class lists in their presented directions are A and reverse(A). The 72 arbitrary positional bijections of equal-length words imply the product of the factorials of the five length multiplicities is 72. The unique multiplicity partition of ten with that product is 3,3,2,1,1. Treat these as anonymous labels, not recovered lengths in order.

An increasing length-compatible partial alignment is a common subsequence. The minimum number of whole words to drop **from each list** in the printed forward directions is 10 minus the longest common subsequence length of A and reverse(A). A longest palindrome subsequence has the same length as that common-subsequence optimum. To see the upper bound direction, an alignment of length L corresponds to increasing indices i and decreasing indices j in A with equal letters (here length-class labels) at each pair. The pairs with i<j form a mirrored prefix of the alignment, the pairs with i>j a mirrored suffix, and there is at most one i=j pair in between. Mirroring the longer segment (and using the middle pair if present) constructs a palindrome of length at least L. The other direction follows because a palindrome subsequence is unchanged under reversal. This argues about lengths of optimal subsequences, not about whether every common subsequence is a palindrome.

A palindrome has at most one odd class count. Here four length classes have odd counts, so the fixed forward test needs at least **three omitted words from each side**, even without knowing the ordered class list. This is a condition on equal-length monotone pairing without boundary edits, not the number of historical words missing.

## C966: a free cyclic start is not a cost-free rescue of the printed direction

Allow rotating the matched lists relative to one another but not reversing a presented direction. A full match would require A to equal a rotation of its reverse. Such a match makes A invariant under a reflection of ten cyclic positions. A reflection has at most two fixed positions; every other position belongs to a pair, so at most two classes could occur an odd number of times. Four odd classes rule out a full forward match for any rotation. There is a related bound with omissions: the dropped class multiset must be the same on both sides, so dropping e words per list leaves at least 4-e odd classes completely untouched. Identify original position indices on both lists before the reversal. Within each untouched class the retained map is an order-reversing permutation of that class’s odd circular set and has a fixed position. A globally reversing partial correspondence cannot have three fixed positions, because their own circular order would be preserved. Hence e is at least two even with a free relative start. If the direction itself is reversed, the archived full length match is still available. This is a distinction between two explicitly specified ordering operations on a printed example, not a conclusion about physical writing direction.

## C967–C968: exhaustive finite bounds at the available anonymity

The replay enumerates all 50,400 ordered anonymous lists with multiplicities 3,3,2,1,1. It checks longest common subsequences against their reversals, then takes the best over rotations of the reversal while retaining the presented directions:

| Model | Length of a longest compatible partial pairing over anonymous orders | Range of minimum omissions per list across the orders |
|:---|:---|:---|
| Fixed original directions | 3 to 7 | 3 to 7 |
| Original directions, free relative start | 5 to 8 | 2 to 5 |

The histograms count labelled artificial class orders, not independent real examples or probabilities. A cyclic start can improve the compatible pairing length by up to three within these artificial cases. The actual archived order is not recovered, so no exact omission count for it follows. Removing words, moving boundaries and selecting a direction are distinct operations. No word content, historical interpretation, or reading is assigned.

## Replay

`node replay.cjs | diff - expected.jsonl`

The new replay generates anonymous class orders in memory and runs a finite longest-common-subsequence count. It does not acquire the example or run earlier code.
