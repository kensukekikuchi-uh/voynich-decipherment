# C55-W | Are word counts alone enough to recover the breaks?

**No, not with this estimator.** With only a number of breaks per reference sequence, the highest target boundary F1 was 0.178. In 13 of 36 conditions the method never placed a single break. In 26 of 36 it recovered no interior word exactly. There was no pass for a branch or a direction.

|H category, reference → target|Highest F1 across the six conditions|No predicted breaks|Most interior spans recovered in one condition|
|:--|--:|--:|--:|
|1 → 2|0.0698|3|10|
|1 → 3|0.0795|3|12|
|2 → 1|0.1778|1|52|
|2 → 3|0.0511|1|6|
|3 → 1|0.0923|3|11|
|3 → 2|0.0874|2|5|

The highest F1 was in RF211: 448 correct breaks, 917 extra and 3,225 missed. Only 52 of 706 predicted interior spans exactly matched one of the 2,904 true spans. This is an explicitly weak-supervision test. It changes both the information and estimator relative to C50-B. Its failure does not prove counts are uninformative, or that a better method could not use them.

## Fixed experiment

1. Repeat C50-B on its [frozen transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). In each P0 line split at graphic interruptions and non-pure groups. Within each maximal pure run concatenate individual lowercase ASCII characters. For reference H=a and target H=b, use the ZL header B parity x to select E from a and T from b; Y consists of b at parity 1−x. B is not globally unique across quires. These categories are metadata, not independent physical evidence.
2. Hide all internal break locations, word lengths and symbol names on both sides. Only E supplies counts, one per run. Rebuild the seven C50-B input digests that do not depend on its labeled table. Test that placing all E breaks first or last, and treating T and Y as all singletons or all single words leaves the receiver input identical. Retain the original unlabeled C50-B fit: exact 16P10 frequency-rank assignments F maximizing the forward adjacency score, V the transposed target score, and U frequency rank alone. Use first optima in lexicographic order.
3. For the regression only, take E runs of length n with strictly between zero and n−1 breaks. Group by n and keep lengths with at least two different counts. This leaves 450–1,057 ambiguous observations, covering 15,190–34,746 gaps per branch. The P control replaces the count by the next count cyclically in the same length class and original order. This changes 331–658 run counts per branch without changing any length-specific count distribution.
4. Under each mapping, collapse reference symbols outside the selected ten to OTHER. Each row of A contains the 121 directed adjacency counts in its run. Let c be the vector of total breaks. Solve (A' A + 8I)β = A'c, with no intercept or sign restrictions. At each Y gap use its single cell's floor(65536 β), clipped to [0,65536]. Place a break only above 32768. P uses the same mapping as F with rotated counts. Constant G uses total eligible breaks divided by total eligible gaps, also floored on the same scale.
5. Reproduce all fitted and predicted signatures before opening the target positions. Primary success requires F to beat V, U, P and G on both squared probability error and FP+FN, with F1 ≥0.60. Only three branches beat all controls on both errors, and none met the F1 floor. The second test additionally requires more exactly matching interior spans than all four controls, and span precision and recall each ≥1/2. As in C52-X, an interior span has two consecutive internal breaks as endpoints. A separate sensitivity test raises the primary F1 floor to 0.75. A direction needs both parities in all three editions; full transfer needs all six directions.

## Numerical checks and replay

The NumPy solve proposes a point on a rational grid; it cannot determine a discrete prediction on its own. Let M = A' A + 8I and r = A'c. For any integer vector u and positive integer d,

    ||u/d − β||∞ ≤ ||Mu − dr||₁ / (8d).

Indeed the smallest eigenvalue of M is at least eight. Compute the right side using exact integers and accept only an interval entirely within a single clipped floor. Unused columns are exactly zero. Any unresolved cases go through fraction-free elimination followed by exact rational back-substitution and residual checks. Synthetic cases include negative and above-one coefficients, empty columns and a threshold tie.

34c704a370c38cad1d7feef99eb2b4fe9d55a7a3b9e2af8a7c1c8b2b746b4544

Python 3.12, NumPy 2.3, Bash and assertions enabled. Supply ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt in an external INPUTS directory. The script does not write or download files. From this directory:

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" | cmp - <(cat positions-toy.json train-ZL.json train-IT.json train-RF.json held.json)
```

The five compact sorted ASCII JSON lines with LF replayed to SHA-256 11a4c7327c9dc83ae582cb9a3d4e1f701ca1cfd923981de28815e626a6c6a175. Branch IDs end in a,b,x. Each held record is [truth digest, F/V/U/P/G rows, three flags]. A row lists [TP,FP,FN,TN,integer squared error on the 65536 scale,perfect runs,true interior spans,predicted spans,exact spans]. No text, individual key or list of breaks is included.

The task predicts transcription conventions. It does not establish spacing in the source image, historical writing order, phonetic values, meaning or language.
