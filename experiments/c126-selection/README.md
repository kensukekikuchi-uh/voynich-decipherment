# C126-A/B | Eight markers among fifteen, with reselection in every comparison

**There is an unusually close spacing fit under two narrowly defined comparisons. It is not the exact spacing claim.** In the [8 September 2026 public post by Jorge Stolfi, #834](https://voynich.ninja/thread-4746-page-84.html), the paired targets are the rooster entry and f105v.32. We could reconstruct both published input lines, all fifteen marked candidates and their six forms. We cannot identify the author's particular eight selections from that post alone.

## Keep the versions separate

* [9 June, #566](https://www.voynich.ninja/showthread.php?mode=threaded&pid=85461&tid=4746) gives nine measured distances totaling 323 letters and marker spellings totaling 39 letters. Counted as disjoint gaps and full markers this would make 362. The *expected* distances here correspond to one 74-character projection of the printed witness in [C124](../c124-witness/).
* [24 August, #801](https://www.voynich.ninja/thread-4746-post-90141.html) reports 371 letters and adds another kind of marker to the comparison.
* [4 September, #825](https://www.voynich.ninja/showthread.php?mode=threaded&pid=90752&tid=4746) gives nine gaps totaling 317. Adding 39 for the selected markers gives 356; even eight five-letter markers would bring that total only to 357.
* **8 September, #834** supplies 72 Han characters and 361 EVA letters. A 361-letter count is not sufficient to identify the same text as in February: the present normalized EVA digest differs from the one for the earlier displayed figure in [C100](../c100-cohort/). We treat the earlier distance lists as separate statements, not data to splice into this line. Differences might reflect transcription, selection or counting conventions. They need not indicate a copying error.
* The [8 September addendum](https://www.voynich.ninja/thread-4746-post-90898.html) discusses optional omissions. [18 September, #850](https://www.voynich.ninja/showthread.php?mode=threaded&pid=91256&tid=4746) discusses a logarithmic error and ranking rather than a fixed decision threshold. No nonpublic attachments were used. These tests are ours, not a recreation of unpublished code.

## Exact fivefold reading of #834

Remove only the eight **selected** marker spans. Other letters, including unselected spans, count. Compare the resulting nine EVA lengths with five times the nine Han lengths excluding the eight 主. A considers all 6,435 ordered selections of eight; B restricts the count of canonical daiin to four (1,050 choices). The gap totals vary because marker widths vary.

The smallest sum of squared errors was 106, attained once in each search. Minimizing separately gives absolute-error sum 20 and largest absolute error 7. No selection keeps all nine errors strictly below 5 in magnitude. Three A choices, including two B choices, leave at most two exceptions. **None** gives an initial −7 plus one +9 with all remaining errors at most 5 in magnitude. In particular a 46-letter gap cannot have residual +9 against five times an integer: 46−9=37. If one requires the 46 but not the +9, leaves the first error at −7 and keeps the remaining seven strictly within five, one A choice and no B choice survive. This is about literal counting at rate five. It does not resolve a change of rate, rounding or transcription.

## How distinctive is the observed ordering?

For each alternative, **choose the best eight again**. P permutes the seven interior Han lengths, fixing both ends and deduplicating repeated lengths. R moves the cut of the marked EVA ring to each permissible letter boundary, never through a marked span, preserving all original marks and adding none across the join. Each includes the observed case. The table compares the optimized *squared* error, smaller being better.

| Search | Comparison | Smaller | Same | Larger | As good or better |
|---|---|---:|---:|---:|---:|
| All | P | 2 | 2 | 2,516 | 4/2,520 |
| Four canonical | P | 1 | 2 | 2,517 | 3/2,520 |
| All | R | 7 | 2 | 296 | 9/305 |
| Four canonical | R | 7 | 2 | 296 | 9/305 |

These are conditional ranks, **not** historical probabilities. R changes the cut of a single series, not the whole pattern. P fixes the ends and every gap length. Neither charges for choosing the two outliers, six acceptable forms, text omissions, orientation or marker idea in the first place. In particular [the author describes the rooster case as a basis for choosing the marker](https://www.voynich.ninja/thread-4746-post-92683.html). No proof of a translation, language, key, or matching second entry follows.

## Recheck

The publicly indexed text of thread 4746 page 84, post #834 (08-09-2026 10:26 PM, edited 10:31 PM), contains a single Han line and one EVA line with bracketed markers. For local replay, supply these two lines without wrapping, UTF-8, Han then EVA, no commentary. The EVA label may be omitted. No whitespace is expected within either line. Keep the original codepoints and brackets. Use a copy you are entitled to consult; neither line is redistributed. If the post is unavailable or digests disagree, do not substitute a different version. Python 3 with NumPy; no networking or writing.

```sh
sha256sum -c SHA256SUMS
python -B choices.py --toys
python -B choices.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B choices.py LOCAL_TWO_LINES
```

The toy and stored-data checks were run in memory. A second source reading confirmed both normalized digests and the spacing profile before comparing implementations. All 6,435 squared, absolute and maximum errors were minimized separately; all rotated and permuted searches likewise. Independent full enumeration / dynamic programming and the primary array method agreed byte-for-byte. Synthetic board checks include endpoint cuts and unselected markers. An erroneous expected count of four instead of three in a five-row test fixture was corrected before the input freeze. Registration SHA-256 `0fc05e18050d32d51eb878ad800b7d66b5e58dd36a15e12e0d51c5cbafdfd566`; comparison digest `f751e43571ad1f6f0878aed8ce20632a9b868ffb3b7677e91a31d777aea49cae`.

The first expected line gives the two normalized SHA-256 digests without final LF, Han gap lengths, form counts in lexical order, candidate digest, all-matches flag, A/B search sizes, P and R totals. The second gives per A/B: [minimum and tie counts for squared sum / absolute sum / maximum, counts for the six literal conditions in the code, digest of selected-gap residual arrays, P and R digests of minimum triples, P and R histograms in smaller / same / larger order]. Aggregate digests use compact key-sorted ASCII JSON and a final LF. No plaintext, individual positions or selected correspondence is included.
