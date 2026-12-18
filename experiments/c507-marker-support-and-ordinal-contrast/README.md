# C507–C510: separate support, reference reuse and word-ordinal contrasts

These are secondary calculations on the frozen C239–C242 edition aggregates. They require the prior method bytes for provenance only. They do not reopen a transcription, read original letters or use a physical placement. The three versions concern the same manuscript, and the held quire parities are not independent manuscripts.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c239-line-structure/expected.jsonl ../c239-line-structure/replay.cjs | diff - expected.jsonl
```

## What changes when a face-matched comparison is required? (C507)

The raw first-character score difference is evaluated on every admitted marked row. Each same-quire or same-face comparison keeps only raw rows that have an eligible ordinary reference row with the same number of words. The face-supported marked rows are therefore a subset of raw rows. Reconstruct the mean among the remaining rows via (N × raw mean − n × face-supported actual mean)/(N−n). This uses printed rounded aggregates and reconstructs no individual score. The unit is a difference in learned character-profile log scores, not bits of deciphered text. No claim that the same-face and same-quire **supports** are nested is required.

For IT fold 1, the five face-supported marked rows have an unadjusted mean close to zero (+0.017543); the 48 others average +0.976329. The difference of **adjusted** means (face minus quire) decomposes algebraically into −0.868335 from the difference in actual means, minus +1.356191 from the difference in the reference means, giving −2.224526. Both the scored sample and the baseline vary between those summaries. They are not comparisons holding the same rows fixed, and this is not a causal decomposition. The archive reports the corresponding components everywhere the comparison exists; ZL fold 1 has no face support.

## An exact support-class count under shared references (C508)

The earlier replay uses every ordinary row with the same (face, word count) as a marked row. Within such a class of m supported marked rows and u ordinary rows there are m×u comparison pairs. Different classes share neither marked nor ordinary rows in one edition-fold. Enumerate positive integer pairs with sums M supported marked rows, U distinct ordinary rows and N total comparison uses, where the last coordinate sums m×u. The resulting possible numbers of observed classes and possible reuse counts are:

| Edition, fold | Compatible same-face classes | Marked rows that share at least one reference with another marked row |
| --- | ---: | ---: |
| ZL 1 | 0 | 0 |
| ZL 2 | 4–10 | 3–11 |
| IT 1 | 3–4 | 2–4 |
| IT 2 | 3–25 | 16–39 |
| RF 1 | 3 | 5 |
| RF 2 | 3–29 | 8–35 |

These are exact anonymous count ranges in the assumed support design. The same control row can be evaluated at **different word indices** for different marked rows, so class membership is neither outcome identity nor a statistical independence guarantee. Even disjoint classes can share a physical face or a writer.

## The small RF held comparison has only two possible class shapes (C509)

Its six marked rows, six distinct ordinary rows and eleven uses allow exactly two unordered class shapes: (1,2), (2,3), (3,1), or (1,3), (2,1), (3,2), with each ordered pair listing marked and ordinary rows. In either case five marked rows share their ordinary references with another marked row. Three or four distinct ordinary rows are reused. We reconstruct neither the faces nor the matched indices.

## Right-margin ordinal matching has one consistent observed gap, not a direction law (C510)

At a numeric line-locus gap of 2, each of the six edition-by-lower-quire-parity cells has more exact matches using the competing upper word indexed from the right. The observed right-minus-left differences are 4, 1, 3, 9, 4 and 13 in ZL odd/even, IT odd/even and RF odd/even. That direction cannot be reversed by reweighting these six fixed cell contrasts with strictly positive total nonnegative weight. It does not hold uniformly at gaps 1 or 3. One gap-3 cell has neither left nor right hit, even though opportunities exist. This follow-up identifies gap 2 after looking at the old results, and there may be overlap between editions, rows and positions. Therefore this isolates an observed conditional pattern and does not measure physical distance or establish writing direction. A hypothetical winner reclassification count treats each recorded hit separately and is not a count of independent or actual mistakes.
