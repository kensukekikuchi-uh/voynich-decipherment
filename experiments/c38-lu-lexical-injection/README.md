# C38-L / C39-U | Can a fixed ten-symbol cipher recover unseen medical Latin words?

**The paired tests distinguish a poor decoder from an unattainable vocabulary threshold.** A decoder trained on adjacent letters recovered ten of ten symbols in each of two encrypted Latin controls. The same objective gave at most 18/456 (3.95%) dictionary matches on the manuscript tests. Even choosing the injection *after* inspecting all the held-out answers could not reach 15% on **any** of the 18 branches. The second test rules out an explanation based solely on failure of the first optimizer.

Two independently written solvers agreed on all 20 L score / optimum-set digests, the held-word evaluations and all 20 U candidate-list digests. A separate count of pruned injections verified the full-space coverage for all 18 impossibility certificates. Independent computation is not independent data.

This is a result about the given segmentation, ten-symbol injections, dictionary and denominator, not evidence against Latin as a language. No match is a translation. The three editions are transcriptions of the same manuscript. The two controls are deterministic recodings, not historical ciphers; the Avicenna control is from a different book of the same work as the dictionary. The second test is a follow-up on the first test's material and reuses its threshold. There is no replication on a new manuscript.

## Design

Use just pure lowercase groups in P0 text. Train on faces with an odd B value in the ZL headers and test on the even ones. Never let a directed character pair cross a word. R uses individual ASCII characters, G combines ckh/cth/cph/cfh/ch/sh, P further combines iiin/iin/in/eee/ee (greedy in that order). A minus sign reverses the units of each word **after** segmentation. Choose the ten most frequent training units of each branch, breaking ties by ASCII. Test once per distinct held-out type absent in training that is at least three units long and uses only the selected ten units. Other types are outside the assessment, not decoded words.

Training text for the letter model: books 1–3 of the Latin *Canon* in [Arabic and Latin Corpus 0.4.0](https://doi.org/10.5281/zenodo.21065898) (Hasse, Bornholdt, Büttner & Galynina, eds.; the XML header identifies the Latin witness as Venice 1507). Dictionary: 18,405 distinct normalized words of book 4. The replay fixes the XML treatment of corrected readings, notes and line joins, removes combining marks, normalizes j/v and expands the two specified ligatures. The recoded controls are the [Macer text](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) (odd vs even chapters) and Latin *Canon* book 5 (alternating 256-word blocks). Both use an invertible affine alphabet permutation kept out of key estimation.

### L: Blind key estimation

Let N count directed adjacent pairs including word edges, in the 25 × 25 source table. Let R and C be its row and column margins. For a training pair mapped to positions i,j, score the following exact integer:

    floor(64 log2((N[i,j]+1)^2 / ((R[i]+25)(C[j]+25))))

Compute by integer powers and comparisons. Sum over every training occurrence with known endpoints, including edges; pairs touching unselected symbols are omitted rather than spliced out. Maximize over **all 24P10 = 7,117,005,772,800 injections**, separately for each branch. There was one maximizer per branch. A sum of unary scores plus pair terms is reparametrized by integer vector transfers, preserving all valid scores and leaving unassigned pair residuals nonpositive. Dropping them and taking row maxima bounds every completion. Retain all tied maxima and verify their direct scores. Planted cases plus 96,384 exhaustive tiny assignments check the bound.

Using only the fixed key, count exact book-4 hits. Compare with 4,095 SHA-ordered permutations of its same ten outputs (ties included). This is a deterministic reference, **not** a calibrated p-value. The screening thresholds require at least 50 eligible types, 15% hits and adjusted rank (tail + 1)/4,096 ≤ .005. Controls must also recover eight or more correct letters and half or more of the held-out types correctly. Manuscript screening additionally requires the three transcriptions to pass under the same mode/order, with at least eight agreed assignments per pair. The controls recovered 162/162 and 295/295 eligible types, with 69 and 186 book-4 hits. No alternative permutation matched the controls' observed hit count. The best manuscript adjusted rank was 24/4,096.

### U: Could *any* common injection meet the lexical threshold?

For each test type, take all dictionary entries with exactly its equality pattern. Impose a single common key on those choices. This is deliberately more permissive than prediction: choose the key knowing the dictionary and test set. An upper bound at a partial key counts all source types still compatible with at least one target on their assigned letters, ignoring conflicts outside each type. At depth ten this count is exact. Each source type loses one unit when its first incompatible prefix is seen, never again. Packed integer lanes evaluate all next assignments at once; the total type count fits in a lane, so there is no cross-lane carry or borrow. At each rejected prefix of length d count 24−d permute 10−d ruled-out injections. Their disjoint sum equals 24P10 for every negative branch. Toy tests include 9,414 small keys and 14,464 partial projections. For controls, the known inverse alone proves existence.

|Branch|Held types|Could match with a fresh key per type (+/−)|Hits required|Hits with estimated key (+/−)|
|:--|--:|--:|--:|--:|
|ZL R|338|273/277|51|9/7|
|ZL G|493|439/444|74|13/8|
|ZL P|410|400/401|62|12/8|
|IT R|409|331/348|62|11/8|
|IT G|569|504/514|86|14/15|
|IT P|456|446/445|69|13/12|
|RF R|412|322/332|62|8/9|
|RF G|572|495/505|86|14/10|
|RF P|456|443/444|69|18/13|

For example, 400 of the 410 ZL P+ types admit at least one word *individually*, yet no single injection gives even 62 simultaneous hits. These are threshold certificates, not estimates of the maximum number below threshold.

## Reproduce offline

Use Python 3.12 and NumPy 2.3 with assertions enabled. Supply the three matching [transcription files](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) in an external directory with paths ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt. Supply the external Macer JSON and the original alcorpus_0.4.0.zip separately. All file and normalized textual digests are checked. Run from this directory; there are no network calls, corpus files, recovered keys, or image files in this packet.

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" "$MACER_JSON" "$ALCORPUS_ZIP" | cmp proof.jsonl -
```

The first JSON line is the L integer optimum, tie count and sorted solution-list hash per branch. The second contains L lexical bounds, ranks, calibration and agreement. The low/high vectors are [hits, summed permuted hits, tied permutations, permutations ≥ observed, correct letters, exact type recoveries]; the final two positions are null without a known truth. The third line is [U branches, joint screens]. Each U branch records [eligible, threshold, locally possible, candidate pairs, option-list digest, threshold met, witness score and digest or null, excluded-key count, search nodes by depth, cuts by depth, internal prefix entries]. Work counts are diagnostics. Empty coverage on a control with a direct witness is not a negative. Digests of study objects use sorted compact ASCII JSON with one terminal LF.

The study does not test every lexicon, homophones, missing letters, abbreviations, context-dependent values, different segmentation, or values on the omitted symbols. The results apply only to this defined subset.
