# C50-B | What survives if we remove the spaces as well as the character names?

**The ten anonymous units are often recovered, but the word breaks are not uniformly predictable.** In 28/36 runs all ten top units were named correctly; every run got at least eight. Even when all ten were right, for 1 → 3 boundary F1 stayed below 0.735. Only transfers to category 2 met the full criterion in all three editions and both folds. This is a within-manuscript test of transcription conventions, not a recovery of the original intended spacing, any sounds or a language.

Unlike C48-D, the target stream now hides every internal word break. It also uses a different partition and allows vocabulary overlap. We cannot compare its rates directly with C48-D. The manuscript and its transcriptions have been explored before. A branch is a computational condition, not a new physical witness.

|Reference → target H|Correct names out of ten|F1 range|Basic / extended passes (out of 6)|
|:--|--:|--:|--:|
|1 → 2|10|0.7642–0.7782|6 / 6|
|1 → 3|10|0.7242–0.7345|0 / 0|
|2 → 1|8–10|0.6272–0.7094|0 / 0|
|2 → 3|10|0.7301–0.7532|1 / 1|
|3 → 1|8–10|0.6479–0.7182|0 / 0|
|3 → 2|10|0.7693–0.7923|6 / 6|

All 36 forward predictions beat each of V, U, L, R and B on **both** squared error and number of wrong decisions. They beat the independent-odds predictor I on squared error in all 36 and wrong decisions in 33. I made fewer wrong decisions on all three odd-training 2 → 1 runs. The basic criterion failed only on the F1 threshold (23 runs). All 13 basic passes also passed the extended criterion and got ten correct names.

## Procedure

* Use the pinned [transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). Treat H=1,2,3 and B as [header labels](https://www.voynich.nu/extra/sp_transcr.html) from ZL for all three editions. B is not a globally unique paper ID. Work within one line of P0 at a time. Split at graphic interruptions and non-pure groups. Strip all internal boundaries in each maximal run of pure lowercase groups on the target side. Each ASCII character counts once, even in compound shapes. Do not score the outside edges. There are 16,006 to 35,080 scored gaps per run of the experiment; positive labels range from 2,599 to 6,008.
* For each edition and ordered pair of H labels use one B parity for learning on **both** sides. The other target parity is evaluation only. Retain the top 16 reference and top 10 target characters by count, with initial encounter as tiebreaker. Count adjacent characters **with no internal word breaks**, keeping only pairs whose two characters are in range. Dropping an incident edge never creates a new adjacency.
* Score each reference cell of count n with row and column totals r and c by floor(64 log2((n+1)^2/((r+16)(c+16)))). Weight by the target adjacency matrix and maximize the sum over all 16P10 injections F. V uses the transposed target matrix. U matches frequency ranks. Take the lexicographically earliest optimum after enumerating ties. The scoring step has no letter names.
* The reference alone supplies labeled boundaries. Recode all reference characters outside the selected ten as OTHER; likewise map every non-top-ten target symbol to OTHER. For each of the resulting 121 ordered pairs with g reference breaks and d nonbreaks, predict floor(65536(g+1)/(g+d+2)). Segment only above 32768. V and U change just the table. Under F, L and R condition only on the left and right respectively; B on neither. I multiplies the two one-sided add-one odds, divides by the global add-one odds, and quantizes its probability by the same floor.
* Freeze and reproduce all predictions before querying the hidden names and target labels. Basic success requires ≥8 correct names, boundary F1 ≥0.75 and strictly lower squared error **and** FP+FN than each of V/U/L/R/B. Extended success also requires strict wins on both metrics against I. A direction needs all three editions × both parities. Uniform transfer needs all six directions.

An independent implementation verified 18 input partitions, the 36 sets of eight input hashes, all optimum and prediction records, 252 held-out summaries, naming, truth signatures, and branch and direction decisions. The merged fit signatures, with rows sorted by branch, hash to 28617714587130eb7a09f0a2774396003c3cee92f82afb474d9436cb92d40056. The held branch dictionary alone hashes to 9f9cce33687450c48156fc2bd6815abbef214e80dcc8a2e57ba6ba3a408c27a6.

## Offline replay

Python 3.12, NumPy 2.3, Bash, assertions enabled. As for C48-D, provide ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt under the external INPUTS directory. The code checks their hashes; it neither downloads nor writes any files. From this directory:

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" | cmp - <(cat positions-toy.json train-ZL.json train-IT.json train-RF.json held.json)
```

The five lines replayed to SHA-256 ea20cf3e83dc33895d2a80e53f2430fcd646cc44b0ceae4d72194fe0c7b56853. Signatures use compact sorted ASCII JSON plus LF. A branch ID ends in reference H, target H, training parity. Each held row contains [F/V/U name counts, truth digest, metrics in F/V/U/L/R/B/I order, basic pass, extended pass]. Metrics are [TP, FP, FN, TN, integer squared-error sum on the 65536 scale, number of perfectly segmented sequences including singletons]. No plaintext, per-position predictions, raw transcriptions or individual keys are provided.
