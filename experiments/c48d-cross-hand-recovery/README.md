# C48-D | Can the same transcription units be recovered across hands without shared word types?

**Yes for many units, but not uniformly under the primary grouping.** Anonymize the ten most frequent units from one hand label. Give a decoder *only* two matrices of directed within-word and endpoint counts or scores, one from a different label. Fit a single table. After freezing and reproducing it, check the assignments against the known transcription labels. The word types for the two matrix inputs are disjoint by construction. Every evaluated word type is absent from both inputs.

This is a recovery experiment on a transcription, **not a decipherment**. The decoder sees the anonymous sequence when the table is applied. It never generates the missing words or predicts what they mean. All evaluation words use the selected ten units. Recovering all ten units automatically recovers every such type. The result concerns the portability of local patterns between header categories, not the truth of the paleographic attribution, historical reading direction or the sound or sense of any glyph.

## Result

|Units|Passing runs|All ten units correct|Passing directions|Eligible types per run|
|:--|--:|--:|--:|--:|
|G, primary|30/36|30/36|4/6|92–348|
|R, sensitivity|36/36|36/36|6/6|83–251|
|P, sensitivity|30/36|27/36|4/6|122–283|

Each run had a unique forward optimum and a unique reverse optimum. All ten true identities were among the 16 reference options in every run. The forward table strictly outperformed both alternatives on correct units and complete types in all 108 runs. These are overlapping partitions and different transcriptions of the **same** manuscript, not 108 independent replications.

The six G failures are precisely those where hand 1 is the anonymous side, fitted on odd-length words. Only nine of the ten units were correctly assigned in each, but the missed unit was used often enough to spoil most complete words. Here is the number of fully correct eligible types, not a percentage of all running text:

|Reference → anonymous, odd length on anonymous training side|ZL|IT|RF-er|
|:--|--:|--:|--:|
|2 → 1|58/144|65/173|57/166|
|3 → 1|53/140|56/163|51/164|

For comparison, the G runs in the other direction with hand 1 as reference recovered all ten as well as every eligible type for both parities in all three editions. For example, with reference 1 → anonymous 2 in ZL the counts were 159/159 and 128/128; neither control recovered any complete type in those two runs. In R, individual ASCII codes can be parts of a single transcribed compound. The excellent R recovery cannot determine what the genuine units of the script are.

## Fixed construction

* Use the three pinned [transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw), with ZL header H=1,2,3 applied by face in all editions. These are labels in the source [transcription system](https://www.voynich.nu/extra/sp_transcr.html), not a fresh handwriting judgment. Use pure lowercase P0 groups. Never join across excluded units.
* R is individual ASCII letters. G greedily joins ckh, cth, cph, cfh, ch and sh. P also joins iiin, iin, in, eee and ee, in that order. Length and reversal refer to units after splitting, not raw byte length.
* A branch ID, e.g. ZLG120, consists of edition, unit mode, reference H, anonymous H, and parity x (0 even, 1 odd). Use all six ordered pairs of distinct H values. Reference E uses lengths of parity 1−x; anonymous training T uses parity x, while anonymous testing Y uses 1−x. Retain repetitions in the count matrices. Rank units by frequency, ties by ASCII. Let J be the first 16 in E, K the first ten in T.
* Test once per distinct type of Y at least three units long, using only K and absent from E. No type in that set belongs to T. The comparison with E for exclusion uses the real transcription identities but is outside the decoder.
* The reference 17×17 count matrix N has a start row, 16 symbol rows, 16 symbol columns and an end column. Count symbol transitions within words and both endpoints. If either member is an out-of-list unit ignore the pair, without bridging the gap. Define Sᵢⱼ as the floor of 64 log₂[(Nᵢⱼ+1)² / ((rowᵢ+17)(colⱼ+17))], using integer comparisons. X is the analogous **count** matrix (11×11) for T.
* F maximizes the sum of X counts times the corresponding S scores over all 16P10 = 29,059,430,400 injections of ranks, with endpoint indices fixed. The solver transfers integer score portions between unary and pair terms without changing the value of any injection. A sum of optimistic row maxima bounds each unfinished branch. Only branches strictly below the incumbent can be discarded. Toy cases compare against exhaustive enumeration including ties.
* V reverses each T word for fitting but leaves S fixed. U pairs the same frequency ranks. In all three cases check the recovered symbol assignments against the true names, not the reversed spelling. First freeze all assignments, then reproduce the full fit before checking labels.
* Pass a run if it has at least 50 eligible types, the worst forward optimum gets at least eight units and at least half the eligible types entirely right, and both lower bounds strictly beat both control upper bounds. Require all three editions and both parities for each direction, and all six directions to claim uniform recovery in that unit mode.

A separate implementation reproduced all 108 denominator rows and input signatures, all 324 scores, multiplicities and optimum-set signatures, the 108 held record signatures and the 21 direction and unit-mode decisions. The three lines from a fresh replay of this script concatenate to SHA-256 f9b218652910608de50ea27e7854354934050392ff6ea8a88eea1410de789f6f.

## Offline replay

Python 3.12, NumPy 2.3, assertions enabled. The external INPUTS directory must provide ZL3b-n.txt, structure/IT2a-n.txt, calendar/RF1b-er.txt. Digests are checked on entry. No network or output files are used by the program. From this directory:

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" | cmp - <(cat counts.json fit.json held.json)
```

The comparison requires Bash. The three output lines contain the denominators [reference tokens, training tokens, test tokens, distinct test-only types, after length and alphabet filters, after reference exclusion], model signatures and [score, multiplicity] for F/V/U, then held signatures, summaries and verdicts. Each summary is [covered units, true forward score, true reverse score, recoverable whole types, F/V/U ranges, pass]. A range is [minimum correct units, maximum correct units, minimum fully correct types, maximum fully correct types]. Signatures are SHA-256 over compact sorted ASCII JSON plus LF. No raw transcriptions, words or individual assignments are included.
