# C615–C617: an estimable class contrast need not supply a check on the model

The only inputs are the existing C257–C258 metadata-based design and the synthetic support additions in C590. Illustration classes, hands and Currier labels are archive fields, not known subjects or languages. The original strict held comparison had no fitted word classifier. No scalar word feature, cell mean, position ID, raw writing, or image is measured here.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c257-illustration-support/expected.jsonl ../c257-illustration-support/replay.cjs ../c590-redundant-support-and-reuse/expected.jsonl ../c590-redundant-support-and-reuse/replay.cjs | diff - expected.jsonl
```

## C615: separate face-level residual freedom from between-cell checks

The design gives 194 eligible indexed faces, six illustration classes, 21 cells defined by quire/hand/Currier, and 26 occupied class-cell combinations. A cell cannot contain three different classes: every pair within the cell would be in the direct pair-support graph, and its simple version contains no triangles. Thus five cells contain two classes and the other sixteen cells contain one. With two connected components, the additive class-plus-cell design has rank 6 + 21 − 2 = 25. If one scalar were measured for every face, its algebraic residual dimension would be 194 − 25 = 169. But 168 of those degrees of freedom are within a class-cell combination, and only **one** is a between-occupied-means restriction checking the assumed additive structure. These are linear dimensions, not independent samples or evidence that arithmetic error bars are valid.

## C616: retain a contrast but lose the only observable additivity check

For the scalar additive model, the two direct H/T differences within the two matched cells in quires A and H must agree. This is the sole independent restriction among the 26 cell/class means. The other supported class pairs occur on bridges of the class graph and do not generate additional independent cycles. Dropping A or H leaves the H/T contrast obtainable from the remaining direct support, but destroys the only cycle and thus the only between-occupied-means additivity check. Losing estimability and losing a way to check fit are separate.

This is a conditional test of exact expectations, not a claim that particular manuscripts should have exactly equal sample estimates or that one should attribute a discrepancy to a named hand. No actual differences across the two cells were scored.

## C617: distinguish checking capacity from the number of added comparisons

In a graph of materially supported pairwise differences, once all six classes connect, five independent differences determine the class contrasts; each further edge gives one independent algebraic cycle restriction on the full set of observed edge differences. Count these restrictions in the C590 illustrative new graphs under the same block-removal criteria:

| Illustrative design | Deletions checked (including none) | Minimum surviving cycle restrictions | Distribution across deletion scenarios |
| --- | ---: | ---: | --- |
| One known block loss | 8 | 1 | One restriction in 1 case; two in 6; three in 1 |
| One unknown block error: inspect all up-to-two block removals for distinguishability | 37 | 1 | One in 1; two in 12; three in 17; four in 6; five in 1 |

In these examples no single block has a cycle on its own, so any surviving cycle uses at least two blocks. An algebraically independent cycle is not an independent manuscript, nor does this prove that the hypothesized extra contrasts exist or that measured departures are reliable. It describes what would become checkable **if** matching cells and valid feature means were available.
