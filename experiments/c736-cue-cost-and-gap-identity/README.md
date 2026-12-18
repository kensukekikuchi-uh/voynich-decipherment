# C736–C740: separate cue cost, scope, and normalization

Use only the frozen C433–C435 counts and method and C717's checked one-gap contrast. The historical H/F shared editorial dots are the reference endpoint, not a verified physical or linguistic boundary. Panels r1 and r2 come from one folio and r2 supplied the fixed cue earlier. No source token, coordinate, manuscript page or independent decision was recovered.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c433-matched-editorial-roles/expected.jsonl ../c433-matched-editorial-roles/replay.cjs ../c717-disagreement-and-common-controls/expected.jsonl | diff - expected.jsonl
```

## C736–C738: enrichment is not necessarily lower decision cost

Let theta be the cost of one missed cut divided by the cost of one spurious cut, both positive. With one unit for a spurious cut, the selected rule's cost is FP + theta times FN. All-negative costs theta times (TP+FN), and all-positive costs FP+TN. For a rule with nonzero TP and FN to beat both constants strictly on a panel, the required open interval is FP/TP < theta < TN/FN. A1 and A2 do not predict a cut and are indistinguishable from the all-negative rule here.

| Panel, all archived gaps | B1 lower cost than both constants | B2 lower cost than both constants |
| --- | --- | --- |
| r1 | (1/3, 25) | (1/2, 25/2) |
| r2 | (7, 53/4) | (7, 53/4) |
| Both panels separately | (7, 53/4) | (7, 25/2) |

At equal costs r1 has 4 errors for all-negative, 2 for B1 and 3 for B2. R2 has 5, 11 and 11 respectively. Thus an apparent cue improvement in one panel is not an improvement over the same constant in the other. Pooling both panels changes the inequality: B1 beats both constants for (2, 78/5), but that is not the interval that beats both separately. The panels are not independent validation samples. These are fixed old prediction comparisons, not a recommendation of any cost ratio for an independently known boundary condition.

## C739: strict and padding modes have the same scored editorial gaps here

The archived code fixes the pairwise row and fragment positions, slot parsing, excluded vocabulary and cue outside the normalization loop. Removing synchronization padding admits a superset of strict aligned word cells, since a cell accepted strictly has two matching pure strings without padding that are unchanged by the looser transformation. For each panel the counted number of admitted word cells is equal between modes. Therefore the two finite sets of admitted cells are equal, with unchanged accepted strings. The chunks, their scored interior gaps and the fixed cue predictions are then deterministic and identical. In particular C717's one disagreement between B1/B2 is the same unreported **editorial** character gap in both normalization arms of r1. No numerical location is recovered and an editorial character gap is not an independently registered physical mark.

## C740: trim the no-lookahead positions without changing the true/false positives

Every scored chunk contains at least one admitted word of at least four characters. Its last interior gap is the only one where two-character lookahead is impossible; it also cannot be an editorial word boundary because any next admitted word would supply at least four characters. Since the full B2 rule cannot call that last gap, and B1 drops only one true cut when restricted to B2 in r1 and nothing in r2, no end gap is a positive for either B rule. A is already all-negative. The common-callable denominator is therefore 29 gaps and 4 editorial cuts in r1, and 58 gaps and 5 cuts in r2. This removes only one and seven true negatives, respectively. The two rules both beat both constants on both callable panels only for theta in (7, 23/2), and still do not do so at equal costs. This is a denominator change, not a new accuracy result. The two modes and panels do not add independently read material.
