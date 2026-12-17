# C122-C | Is the spelling context useful beyond an editor preference?

**The combination improved on spelling context alone in all six splits. It did not meet the joint test.** On two splits the frequency of the particular letter disagreement alone beat the combined rule. Even the IT/RF pair, where the combination had positive margins against all four controls after dropping any one folio, missed the required consistency of the folio signs.

## Setup

Use the same inputs, disjoint parity split, anchored pairs and answer definition as [C120-A](../c120-adjudication/). This is a follow-up on known data. Here the answer transcription on the **training** folios supplies additional labels. No answer from the evaluated folios enters that fold's training. Since each fold supplies training for the other, the procedure is cross-fitted, not an evaluation on a new manuscript.

Let A and B be the two proposals. On the training folios, take the uniquely comparable cases in which the third file records one of them. Count its choices a0 and b0 overall. Count a and b for the exact ordered pair of differing characters. Do not pool with the reverse pair. Use global odds r=(a0+1)/(b0+1) and local odds t=(a+1)/(b+1); when no labeled example exists for the pair, set t=r. Let v be the ratio of the two C120 add-one, order-three spelling probabilities, computed separately from only the two proposers' pooled training words.

Compare six positive rational numbers with 1: V=v, G=r, T=t, U=r·v, **P=t·v**, H=t⁴·v. A ratio greater than 1 picks A, less than 1 picks B, equality abstains. These are fixed scoring rules, not calibrated posterior probabilities.

## Results

Each correct choice earns one point, each tie half. Signed differences in the final two columns use **twice** this scale. H was specified as a diagnostic, not a replacement for P.

| Split | n | V | G | T | U | P | H | 2(P−V) | 2(P−T) |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| ZI0 | 271 | 166.5 | 182 | 183 | 172 | 184 | 184 | 35 | 2 |
| ZI1 | 289 | 168.5 | 185 | 191.5 | 180 | 183 | 191 | 29 | -17 |
| ZR0 | 285 | 195 | 196 | 217.5 | 194 | 216 | 224 | 42 | -3 |
| ZR1 | 301 | 210.5 | 197 | 219.5 | 210 | 220 | 235 | 19 | 1 |
| IR0 | 378 | 265.5 | 196 | 266 | 263 | 281 | 289 | 31 | 30 |
| IR1 | 382 | 266 | 197 | 262.5 | 264 | 278 | 282 | 24 | 31 |

All six primary populations had at least 100 comparisons. The primary rule also required P to beat each constant side; beat each of V, G, T and U in total and after removing any one folio; and beat each in a nominal one-sided sign test at 1/200 by folio. For instance, P scored 281/378 and 278/382 on IR. The corresponding P−V upper tails were 0.02164 and 0.02452, and P−T tails 0.09247 and 0.01754. No split passed every condition. These agreement tests do not establish the correctness of a transcription, independence of editors, or an underlying linguistic interpretation.

## Offline verification

Keep the pinned sibling C120 and its C107 dependency. Use the three local files and environment of C120:

```sh
sha256sum -c SHA256SUMS
python3 -I -B preference.py --toys
python3 -I -B preference.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B preference.py "$IVTFF_DIR"
```

The two implementations reproduced C120, fixed all new predictions, then regenerated the inputs and predictions before checking C120's held-out results and scoring. All three new records matched byte for byte. Artificial checks include 15,625 exact odds cases and 100 grouped sign examples. The combined offline code was checked in memory on the toys and stored arithmetic; the research runs used the same verified input bytes in memory, not external local files supplied to this CLI. Do not disable assertions.

The three compact, sorted-key ASCII JSON records in expected.jsonl end in LF:

1. Prior C120 inventory and prediction hashes.
2. Per split: a0, b0, observed directed letter pair count, teacher digest and prediction digest.
3. Per split: all comparable, training-supported letter pairs, and both words unseen. For each: n, A and B answer counts, six [agreement, disagreement, abstention] triples, five comparisons (P−V, P−G, P−T, P−U, T−G), and the four primary checks. Each comparison gives the doubled point margin, positive/nonzero folio counts, fair-sign upper numerator and denominator, minimum margin after dropping one folio, and a digest of ordered folio margins.

No individual letter mappings, predictions, original words or images are included.
