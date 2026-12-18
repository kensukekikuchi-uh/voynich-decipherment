# C453–C455: four-word recurrence depends on how starts are sampled and observed
The known comparison's single exact nonoverlapping repeat spans **43 words**, but every checked f75r arm has capacity for at most **11–16 consecutive admitted words in one eligible run**, depending on the arm. Equal total counts of four-word starts therefore do not match continuous exposure. Separately, choosing the same number of dispersed starts in the known text gives much lower detection opportunity than its contiguous groups. This does not supply a real manuscript detection probability or a negative result for its language or formulae.

Run `node replay.cjs ../c404-four-word-recurrence/expected.jsonl | diff - expected.jsonl`, after `sha256sum -c SHA256SUMS`, using the exact audited C404/C406/C407 JSONL. The program accepts only its expected digest. We read no underlying corpora; the calculation does not identify any chapter or start coordinates of the published repeat.

## What an aggregate exposure slope reveals (C453)
In the fixed 77-chapter Latin comparison, C406 counts exactly one eligible pair of equal four-word windows within a chapter and at least four starts apart. For the same edition and filters, C407 counts exactly 22, 41, 57 and 76 positive groups of K consecutive starts at K = 61, 80, 96 and 115. Total starts are counted before pairing. Write N for the number of starts in the containing normalized chapter, and i and j (i < j) for the sole exact pair in theoretical zero-based start indices. A containing group's possible start lies between max(0,j−K+1) and min(i,N−K), inclusive. Whenever the count is positive it equals:
 
```
K − (j−i) − max(0,K−1−j) − max(0,K−(N−i))
```

The two penalties are nondecreasing in K, and any positive penalty at the larger K strictly increases over the compared interval. The observed count increases by the full change in K, so both penalties vanish for these widths. Hence j−i=39 start positions and the covered word span (from first window start to last window end) is 43. The inequalities j≥114 and N−i≥115 imply N≥190, a compatible chapter-capacity lower bound, not its actual length. No underlying chapters or absolute starts are reconstructed.

For f75r, order the m admitted four-word starts of a single recorded fragment, including nonconsecutive starts. Any two starts at least four ranks apart have a numerical start difference of at least four and yield a same-row disjoint pair. There are choose(m−3,2) such pairs (zero for m < 5). The aggregate sameDisjoint stratum also counts other pairs, so its entire count bounds m. This in particular bounds the length of any continuous admitted run:

| f75r historical arm | Same-row disjoint pairs | Admitted starts per fragment at most | Consecutive admitted words at most |
| --- | ---: | ---: | ---: |
| Strict H | 12 | 8 | 11 |
| Strict V | 16 | 9 | 12 |
| Padding sensitivity H | 27 | 10 | 13 |
| Padding sensitivity V | 54 | 13 | 16 |

This does not say that every other place in the page is unreadable. It does not rule out pairs of individually eligible windows on opposite sides of rejected cells, fragment boundaries or row boundaries; neither individual window crosses its own eligibility barrier. It says that a span identical in its **fully continuous eligible exposure** to the known reference example is not available in these existing f75r arms. The detector did compare some non-contiguous eligible locations; this analysis does not recode those as missing.

## Two reference sampling mechanisms with equal K (C454)
C407's groups overlap within chapters. In a separate mathematical contrast, sample K distinct starts uniformly without replacement from all N=13,670 normalized comparison starts. Continue to count only the known same-chapter nonoverlapping pairs. Write p_j = (K)_j / (N)_j for the probability of including j specified distinct starts. The exact repeat inclusion probability is p_2. The expected number of eligible nonoverlap location pairs is 1,525,966 p_2; this is not a detection probability. Within one uninterrupted width-K group there are instead choose(K−3,2) eligible location pairs.

For one-slot variants, there are 36 distinct position pairs across 12 chapters. The probability of including at least one is at most 36p_2, because that is the expected number of selected variant pairs. Among the choose(36,2) = 630 different pair combinations, at most 300 can be from the same chapter: concentrate 25 of the 36 pairs in one of the 12 chapters and put one in each other chapter. At least 330 combinations therefore cannot share a start. A combination with a shared start jointly occurs with probability p_3, whereas one with four distinct starts jointly occurs with probability p_4. The second-order Bonferroni lower bound is 36p_2 − 300p_3 − 330p_4 for the checked widths, without assuming independence of pair inclusion.

The exact fractions are in `expected.jsonl`; the variant-bound percentages below are rounded outwards.

| K | Exact occurrence in old contiguous-reference groups | Exact occurrence in dispersed mathematical sample | At least one variant in dispersed mathematical sample, bounded |
| ---: | ---: | ---: | ---: |
| 61 | 22 / 9,186 | 0.001959% | 0.067966%–0.070515% |
| 80 | 41 / 7,871 | 0.003382% | 0.115936%–0.121763% |
| 96 | 57 / 6,855 | 0.004881% | 0.165562%–0.175709% |
| 115 | 76 / 5,743 | 0.007016% | 0.235021%–0.252581% |

## Missing-start sensitivity in the checked f75r windows (C455)
Every admitted pair of four-word starts was compared in C404, and the exact-match count was zero in each arm. Thus the E admitted windows each have a different literal type under that arm's transcription and normalization. There are U additional unscored starts among T=E+U slot opportunities. Even granting arbitrary, unknown type assignments to these U starts, any single literal type occurs at most U+1 times in this finite slot pool. An unscored window can equal at most one of the E distinct admitted windows; at most choose(U,2) equal pairs can also lie wholly among the U unscored windows. The total exact-repeat ceiling is therefore choose(U+1,2).

| f75r arm | Slot opportunities T | Unscored U | Potential occurrences of one exact type, at most | Potential exact-repeat location pairs, at most / all slot pairs |
| --- | ---: | ---: | ---: | ---: |
| Strict H | 121 | 60 | 61 | 1,830 / 7,260 |
| Strict V | 144 | 64 | 65 | 2,080 / 10,296 |
| Padding sensitivity H | 121 | 25 | 26 | 325 / 7,260 |
| Padding sensitivity V | 144 | 29 | 30 | 435 / 10,296 |

These are conservative ceiling calculations, not observed counts, frequency estimates, or probability bounds. Arbitrary type assignments may violate surviving letters, the shared words of overlapping windows, or actual manuscript content. The ceiling does not assert a physically possible transcription attaining it. The two historical versions do not supply independent unseen texts and their counts are not pooled.

The known-edition sampling comparisons neither sample the actual manuscript, test a transcription label's meaning, rule out recurrence outside the admissible material, nor provide a p value. No raw passages, literal variants, labels or actual coordinates are released.
