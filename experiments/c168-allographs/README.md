# C168-L | Recurring pairs without any recurring word-pair rule

On three synthetic runs an independent uniform draw of meaningless base IDs with one **line-dependent spelling bit** produces a split-half correlation of **0.434–0.443** for pairs sharing a line. Keeping the line class during shuffling reduces this to **−0.005 to 0.001**. The latter comparison also changes which pairs qualify, so it is not a same-pair attribution.

This is a method check motivated by Xin Zhang and Victor S. Sheng, [arXiv:2610.34499v2, §5.1](https://arxiv.org/html/2610.34499v2). Their reported values were 0.071 and 0.053 on two manuscript transcriptions and 0.139–0.411 on 28 plain-text samples. We use those numbers for scale, **not** as decision thresholds for natural language. We examine only one statistic, not their joint test. We neither recreate the manuscript layout nor run their code.

## Design and results

Generate 37,554 slots in 189 full pages of 18 lines, plus 12 lines of a last page. Each line has 11 slots. For every slot independently draw a base in 0–149 and a uniform integer in 0–7. In the marked versions append a bit matching line parity with probability p/8 and taking the opposite value otherwise. The unmarked version B uses the original 150 IDs. To exclude near-copy filtering as a cause, represent each ID by the three decimal digits of its base and, when marked, its bit, repeating every digit three times. The toy check verifies disjoint one-deletion neighborhoods for distinct IDs of each system. No base depends on any other, no actual words are used and there is no joint choice of a word pair. The positions do have a shared systematic influence on spelling.

For each run, keep the ends of each line fixed and shuffle the interiors 20 times either within pages (O), or within each line parity separately on each page (P). Use alternating ten-page blocks as halves. For an unordered pair of distinct IDs count lines containing both, at most once per line. Retain pairs whose shuffled mean e reaches one in each half. In each half regress (observed−e)/sqrt(e+1/2) on the sum of the two IDs' effects by unweighted least squares on these pairs. Compare the two residual rankings by Spearman correlation. This specifies our implementation where the article does not fix all choices. Random streams and Fisher–Yates details are fixed in the script.

|Bit matches line class|O: run 1|O: run 2|O: run 3|
|---|---:|---:|---:|
|B: no bit|−0.011520|0.011790|−0.006339|
|4/8|−0.000737|−0.001012|0.000129|
|5/8|0.009115|0.010346|0.011614|
|6/8|0.121340|0.113052|0.118973|
|7/8|0.436148|0.442632|0.434359|

At 7/8 the P values are 0.000171, −0.004887 and −0.001717. Eligible edge counts change from 42,861 / 43,160 / 43,168 (O) to 25,311 / 25,317 / 25,312 (P). The preregistered check passes in all three runs: 7/O ≥ 0.139, and the absolute 7/P, 4/O, B/O values are each below 0.053. This is a counterexample to reading a high score alone as evidence for stable lexical relations. It is not evidence that this mechanism explains any manuscript.

## Numerical safeguards

Write the normal matrix as the signless graph Laplacian Q. Within each 150-ID block the smallest degree is at least d. A complete block has least eigenvalue 148. Removing missing edges costs at most twice the largest missing degree, and cross-block edges add positive semidefinite terms, so λ_min(Q) ≥ 2d−150. With z scaled by 10^13 and truncated toward zero by integer square roots, each incident edge contributes less than one unit of possible error to the normal-equation residual. A numerical solve supplies only a candidate. The exact residual bound multiplied by ceil(sqrt(number of IDs)) and divided by the eigenvalue lower bound encloses each coefficient error. Propagate these bounds through the doubled centered ranks (allowing for ties), product sums and squared sums. Emit a signed millionth only if integer comparisons certify unique rounding. All 30 comparisons were certified.

## Replay

Run locally in this directory with Python 3.10+ and NumPy. No network or file writes by the experiment. No sequences, individual ranks or permutations stored.

```sh
python -I -B allographs.py --toys
python -I -B allographs.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -I -B allographs.py --exact
```

`expected.jsonl` line 1: per run, five ID-stream hashes then two hashes of all 20 source-index arrays (little-endian uint16). Line 2: [rows, overall flag]. Each row is [run, p or 0 for B, 0 for O or 1 for P, SHA256 of all i<j count quadruples [observed0, sum0, observed1, sum1], retained pair count, d, signed millionths]. JSON hashes use compact ASCII with one trailing LF. `--aggregates` checks the pinned bytes, layout and decision, not the source counts. `--exact` recreates them. Independent calculation matched both lines byte for byte. The study plan was frozen before the run (SHA256 211881246367f4efb9b549e21ade103891f6b7b0fc15af683cf75c76936933a6).
