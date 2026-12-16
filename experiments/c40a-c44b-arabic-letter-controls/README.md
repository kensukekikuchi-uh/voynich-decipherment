# C40-A and C44-B | Does a high dictionary rank survive a stronger comparison?

**No manuscript branch passed either screen.** The instructive case is the mechanically reduced Arabic model with forward P segmentation. Its dictionary count looked unusually high if one shuffled the ten *outputs of the key*. That shuffling also breaks the adjacent-letter statistics the optimizer had just fitted. Keeping the key and those counts intact instead gives ordinary-looking ranks:

|Edition|Eligible|Dictionary hits|Shuffled keys at least as good, of 4,095|Fixed-pair mean, front / back|Fixed-pair inclusive upper fraction, front / back|
|:--|--:|--:|--:|--:|--:|
|ZL|410|50|0|46.52 / 48.17|.1330 / .2774|
|IT|456|58|1|54.26 / 55.75|.1100 / .2415|
|RF-er|456|57|0|57.37 / 53.43|.6228 / .0865|

Even before this follow-up, all three rates were below 15%, and the ZL key agreed with each other edition on only seven assignments. These are not three independent witnesses. The second comparison was designed after seeing the first screen. Neither kind of rank is a probability that a language is right. Nothing here reads, translates or excludes Arabic as such.

## C40-A: decode without the test lexicon

Use just pure lowercase groups in P0 text. Train on faces with an odd B value in the ZL headers and test on the even ones. Never let a directed character pair cross a word. R uses individual ASCII characters, G combines ckh/cth/cph/cfh/ch/sh, P further combines iiin/iin/in/eee/ee (greedy in that order). A minus sign reverses the units of each word **after** segmentation. Choose the ten most frequent training units of each branch, breaking ties by ASCII. Test once per distinct held-out type absent in training that is at least three units long and uses only the selected ten units. Other types are outside the assessment, not decoded words.

Training text for the letter model: books 1–3 of the Latin *Canon* in [Arabic and Latin Corpus 0.4.0](https://doi.org/10.5281/zenodo.21065898) (Hasse, Bornholdt, Büttner & Galynina, eds.; the XML header identifies the Latin witness as Venice 1507). Dictionary: 18,405 distinct normalized words of book 4. The replay fixes the XML treatment of corrected readings, notes and line joins, removes combining marks, normalizes j/v and expands the two specified ligatures. The recoded controls are the [Macer text](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) (odd vs even chapters) and Latin *Canon* book 5 (alternating 256-word blocks). Both use an invertible affine alphabet permutation kept out of key estimation.

L denotes Latin. A uses the Arabic *Canon* in the same distribution, with a 31-letter alphabet after decomposing characters, removing combining marks and the elongation stroke. D is the **same material** reduced to 19 units, merging selected letters and applying three further replacements only before word end. It is a mechanical variant inspired by [Al-Shaibani & Ahmad, Fig. 4](https://aclanthology.org/2025.cl-2.5.pdf#page=9), not a reproduction of a historical script. Process words in logical order. Use books 1–3 for fitting letter statistics, 4 as the dictionary, 5 as a recoded control (A5ar, D5ar). Also use all seven books of the Arabic *Colliget* of Averroes as a second recoded control (AR, DR). For each control stream, code letter index c as (7c+3) modulo the alphabet size. Use zero-based even 256-word blocks for key estimation, odd for held-out assessment. These are simulations, not historical encryption.

For an alphabet of q letters, count adjacent pairs N inside training words, including each word's two edges. Write R,C for its row and column totals. The integer score for an ordered pair is

    floor(64 log2((N[i,j]+1)^2 / ((R[i]+q+1)(C[j]+q+1))))

The decoder adds this over known training pairs. It omits pairs touching an unselected unit, never joins across it. It maximizes over all injections of the ten units into q letters, recording all tied solutions. Integer transfers put the two-endpoint objective into unary scores plus nonpositive residual pair scores. Dropping the latter and bounding the former gives a safe upper bound for branch-and-bound. All 72 optima were unique. The replay recomputes them before dictionary use; 20 L rows repeat C38-L, not new evidence.

A branch passes F if it has at least 50 eligible types, at least 15% dictionary hits and (number of SHA-ordered control permutations matching or beating the observed count + 1)/4096 at most .005. A true positive must also recover at least eight letters and at least half of eligible plaintext types. The decoder must detect both same-mode positives and reject all cross-language negatives. A and D are never cross-language negatives for each other. For a manuscript flag the three editions must all pass F and each pair agree on at least eight mappings of shared units.

|Decoder|Calibration|Correct letters|Correct eligible words|Dictionary hits|
|:--|:--|--:|--:|--:|
|L|Macer|10|162/162|69|
|L|Latin book 5|10|295/295|186|
|A|Arabic book 5|10|154/154|84|
|A|Arabic Colliget|9|126/211|43|
|D|Reduced book 5|10|704/704|402|
|D|Reduced Colliget|10|1,208/1,208|493|

## C44-B: hold the key and all directed adjacent counts fixed

Keep the same key. Within each second-letter stratum of eligible types, order first letters by descending row size, breaking ties by ASCII. Pair neighboring rows, fixing a leftover row. Keep any suffix occurring in both paired rows, and any that would create a training word if switched. Among the remaining n distinct suffixes keep the row counts k and n−k. All binomial(n,k) reassignments have weight one. This preserves distinctness, absence from training, lengths as a multiset, and every directed adjacent count including both edges. Repeat from the back by reversing the words for rearrangement and restoring their orientation before lookup.

Count hits by integer polynomial convolution, conditioning on k in each row pair. In each direction require more hits than the exact mean, an inclusive upper fraction at most .005 and at least eight row pairs on which the score varies. Require both directions, successful controls and all three transcriptions before flagging any manuscript setting. This is a diagnostic over a specified family of rearrangements, not a claim of historical exchangeability.

Both screens detected 6/6 same-mode recodings, rejected 8/8 cross-language settings, passed 0/54 manuscript branches and flagged 0/18 pooled settings. The fixed-count screen did not inherit the first screen's 15% rule. It failed without it.

### Checks

The independent implementation initially consumed its one-pass iterator for AR and DR on the training split; this left empty holdouts. The invalid result was retained separately and never counted. A 517-word test reproduced the defect. Correcting the split and rerunning the six affected held rows changed no fitted key. All 72 optimum records, held distributions and joint decisions then agreed with the primary implementation. A second independent count verified both rearrangement directions, all 144 exact distributions, ties, tails and decisions.

## Reproduce offline

Use Python 3.12 and NumPy 2.3 with assertions enabled. Supply the three matching [transcription files](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) in an external directory with paths ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt. Supply the external Macer JSON and the original alcorpus_0.4.0.zip separately. All file and normalized textual digests are checked. Run from this directory; there are no network calls, corpus files, recovered keys, or image files in this packet.

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" "$MACER_JSON" "$ALCORPUS_ZIP" | cmp proof.json -
```

The five elements of proof.json are C40 control decisions [positive, negative, both], C40 pooled flags, C44 decisions [positive, negative, pooled flags], C40 rows and C44 rows. The C40 rows contain [eligible, hits, sum across permuted keys, ties, inclusive upper count, correct letters, correct words]; null denotes no matched truth. The C44 rows contain [hits, minimum, maximum, floor(mean × 10^6), floor(inclusive upper fraction × 10^12), movable row pairs, score-varying row pairs, directional pass]. Zero after flooring need not mean zero probability. All decisions use integers before display rounding. Set SHOW_COUNTS=1 for two extra JSON lines with additional checks, exact numerators and denominators, and distribution digests, not for the cmp pipeline.
