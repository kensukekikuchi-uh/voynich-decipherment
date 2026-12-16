# C52-X | Recovering both ends of an unfamiliar word

**Wider context improves all 36 boundary predictions. It does not reliably recover the spans of unfamiliar words.** At each gap, extending the available context from one to three anonymous symbols on each side removed 259–1,213 errors per test branch. Yet among predicted interior spans whose spelling had not been seen as a complete training word, fewer than half were right in 35 of 36 branches. This is not a way of generating an unknown spelling: the anonymous character stream is given.

|Reference → target H|Boundary F1|Fewer wrong gap decisions vs one per side|Precision, unfamiliar spans|Recall, unfamiliar spans|
|:--|--:|--:|--:|--:|
|1 → 2|0.8396–0.8509|369–895|0.3846–0.4052|0.3957–0.4825|
|1 → 3|0.8010–0.8322|634–997|0.3827–0.4448|0.4290–0.5084|
|2 → 1|0.6993–0.8022|351–715|0.2165–0.4105|0.3086–0.4879|
|2 → 3|0.8555–0.8725|715–1,213|0.4742–0.5004|0.5180–0.5670|
|3 → 1|0.7419–0.8031|259–782|0.2495–0.3803|0.3478–0.4655|
|3 → 2|0.8720–0.8791|437–1,077|0.4071–0.4826|0.4650–0.5400|

These are ranges across two training parities and three transcriptions of the same manuscript. An H label is a transcription header category, not an independently proven identity. Reusing C50-B makes this a follow-up on the same data.

## What was held out

- Rebuild the [pinned inputs](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw), anonymization and mappings of C50-B. In each P0 line, work within maximal runs of pure lowercase tokens, splitting at graphic interruptions. Count individual ASCII characters, not inferred compound glyphs. Use ZL's H and B metadata for all editions. B values can repeat across quires.
- E is the reference H with B parity x, T the target H of that parity and Y the target of the opposite parity. Only E supplies word breaks. T and Y have no internal spaces, lengths of individual words, counts of words or character names available to the predictor. Rank by frequency, breaking ties by first occurrence. Assign T's ten most frequent symbols to distinct members of E's top sixteen by exact maximization of the C50-B adjacency score (F); V transposes T's matrix, U matches ranks. Use the first optimum in lexicographic order. The other characters collapse to one OTHER rank. The script verifies the C50-B inputs and all 36 fits and predictions by signature.
- For each mapping count reference contexts extending one, two or three characters on **each** side of a gap. If counts are b breaks and d continuations, set p1 = floor(65536(b+1)/(b+d+2)), then pw = floor((65536b+8p(w−1))/(b+d+8)) for w=2,3. Absent or truncated contexts inherit the shorter prediction. Apply the table to Y without retraining. Split only above 32768. Freeze and regenerate every prediction before scoring.
- A span is the interval between consecutive **internal** breaks in the same run. Ignore spans touching a run end. Both endpoints must match; no partial credit. For evaluation only, use the underlying letters of each predicted and each true span separately. Group a includes all spans. Group b excludes those spelled like any complete word of E or T, including words at the ends. Substring occurrence does not exclude a span. Group c also requires that each character is in T's top ten. A named hit requires both endpoints and all its ASCII names correct; OTHER cannot count as named.

## Tests fixed before the new scores

1. F at width 3 must beat V and U at width 3 and F at width 1 on both squared gap error and FP+FN, with boundary F1 ≥0.75. **32/36** passed; the four misses (IT211, RF211, ZL211 and ZL310) failed only on F1. Four of six directions passed in every edition and fold.
2. Additionally require ≥50 true and ≥50 predicted b spans, b precision and recall both ≥1/2, and strictly more exact b spans than all three comparisons. **1/36** passed, with precision the main bottleneck: recall alone reached half in 11 branches.
3. Additionally require ≥30 true and ≥30 predicted c spans, named hits covering at least half of each, representing ≥10 distinct spellings. **1/36** passed. RF231 gave 568 exact b spans out of 1,135 predicted and 1,034 true, just one more hit than miss among predictions. Its 130 named c hits covered 200 predictions and 230 true spans, with 103 different spellings. Neither additional test passed throughout any direction.

None meets the all-six-directions rule. The wider context predicts recorded segmentation; it does not validate the intended boundaries in the manuscript image, a phonetic reading or a translation.

## Offline replay

Python 3.12, NumPy 2.3, Bash, assertions enabled. Supply ZL3b-n.txt, structure/IT2a-n.txt, calendar/RF1b-er.txt under an external INPUTS directory. No download or output files are needed. From this directory:

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" | cmp - <(cat positions-toy.json train.json held.json)
```

The three compact sorted ASCII JSON lines with trailing LF replayed to SHA-256 9a5091adc0bb0d227fdfc85f1c1d9a86bcaeb74a0b75fb89e81961d1de731781. Branch names end in reference H, target H and training parity. Each held row is [truth digest, five evaluations in F3/V3/U3/F2/F1 order, three pass flags]. Each evaluation is [gap summary, a, b, c]. The gap summary is [TP,FP,FN,TN,65536-scale integer squared-error sum,perfect runs]. Each span row is [true,predicted,both,named hits,distinct named hit spellings].

An independent implementation matched the reference and label digests, all context, prediction and truth signatures, 1,080 gap and 2,700 span integers, 108 branch and 18 direction decisions. No raw texts, individual keys or per-position predictions are included.
