# C120-A | Can two transcriptions predict what a third one records?

**Only the IT/RF pair passed in both directions of the folio split.** In 760 comparable disagreements, the character model selected the spelling also recorded by ZL 530 times, selected the other spelling 227 times, and abstained three times. This is a prediction of an editorial choice, not a determination of what is in the image.

## Disagreements and holdout

Take the full W rows (P0) of [C107](../c107-budgets/), not just its 23-face subset. The same three files, checksums, provenance and normalization apply. Z, I and R denote ZL, IT and RF. In a key such as IR0, I and R are the only proposers and the remaining transcription Z is the answer file. The digit gives the parity of the numeric folio prefix used for training. Evaluate on the other parity, keeping recto, verso and panels together. Each answer file is withheld from that task's candidate construction, training and prediction; other tasks use it as a proposer. The files are neither distinct manuscripts nor independent votes.

On a held-out row, anchor each candidate word by the exact face, locus and two ordered neighboring words. Use sentinel values at line ends. Exclude single-word rows and impure neighbors. Each anchor must occur once in each proposer, counting impure centers when checking multiplicity. Require two pure centers, equal in length (at least two) and differing at exactly one character. No alignment search or reinterpretation of a letter is allowed. This is an editorial address, not a pixel registration; even a drawing break can serve as a transcription boundary. Only a unique answer at that address matching one of the proposed words is scorable. For example, among 1,196 IR candidates, 205 addresses were missing, 206 centers impure and 25 were other spellings. These 436 are not scored as wrong or right.

## Predictions

Pool all pure training word occurrences of the two proposers. V resets at every word with three start symbols, and scores each letter and a terminator, multiplying (count(context, next)+1)/(count(context)+27) using exactly the preceding three characters. Compare the two products as exact rational numbers. F uses word frequency; C uses F with V only as the tiebreak. All methods abstain on unresolved ties. Scores in each method column are agreements/disagreements/abstentions.

| Split | Candidates | Scorable | A/B in answer | V | F | C | Positive/nonzero folios | Pass |
|:--|--:|--:|--:|--:|--:|--:|--:|:--|
| ZI0 | 305 | 271 | 182/89 | 165/103/3 | 124/79/68 | 160/108/3 | 29/41 | no |
| ZI1 | 330 | 289 | 185/104 | 167/119/3 | 126/90/73 | 169/117/3 | 31/40 | no |
| ZR0 | 340 | 285 | 196/89 | 195/90/0 | 152/63/70 | 197/88/0 | 31/41 | no |
| ZR1 | 360 | 301 | 197/104 | 210/90/1 | 144/82/75 | 199/101/1 | 38/44 | yes |
| IR0 | 585 | 378 | 196/182 | 264/111/3 | 191/74/113 | 267/108/3 | 32/41 | yes |
| IR1 | 611 | 382 | 197/185 | 266/116/0 | 193/96/93 | 261/121/0 | 37/42 | yes |

Primary: V must pass on all scorable rows in both folds of each pair. In each fold require (1) at least 100 cases; (2) net agreements g = agreements minus disagreements, exceeding the absolute difference between answers A and B; (3) g greater than F's net agreements; (4) g still positive after the removal of any one folio; (5) nominal one-sided sign tail at most 1/200, using the signs of V's own net agreements by nonzero folio. This is **not** a test of the V versus F contrast. Conditions 2 and 3 value abstentions at half credit.

V beat F on all six splits, but always choosing ZL beat V by 15.5 and 16.5 points on ZI and by one point on ZR0. ZI0 also missed the sign threshold. When neither word was observed in training, IR0 passed on 106 cases but IR1 had only 87; this diagnostic cannot replace the primary result. No phonetic values, image readings, meaning or unbiased population rates follow.

## Offline verification

Use the same three local IVTFF inputs and environment as C107. Keep the SHA-pinned sibling necessary.py. From this directory run with assertions enabled:

```sh
sha256sum -c SHA256SUMS
python3 -I -B adjudicate.py --toys
python3 -I -B adjudicate.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B adjudicate.py "$IVTFF_DIR"
```

The main and independent computations regenerated all predictions before confirmation. All three aggregate records were byte-identical. The export combines the original stages with local reads. It has been checked on artificial cases and the recorded arithmetic in memory; the observed runs used the original input bytes in memory, not copies read by this packaged CLI.

The three compact, sorted-key ASCII JSON lines in expected.jsonl end in LF:

1. Prior inventory digest and, by split, training occurrences/types, held-out candidates/folios, training count and candidate digests.
2. Digests of positive context counts and all predictions, including both-unseen flags.
3. Response counts [missing, repeated, impure, other, A, B], response digest and summaries for all scorable, both-unseen, and F-tied positions. Each summary gives count, A, B, the V/F/C triples, g, positive and nonzero folio counts, sign numerator and denominator, minimum g after removing a folio, folio digest and the five checks in order.

No original words, images, individual positions or predictions are included.
