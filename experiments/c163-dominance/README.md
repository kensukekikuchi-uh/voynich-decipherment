# C163-P | Can the two millet layouts pick out the supplied source counts?

**No.** With the four markers fixed in both printed targets, one and the same alternative distribution of source characters never makes any of the five spacing errors worse, and makes at least one strictly smaller in **each** target. It differs from the reported source by moving just one of the 21 ordinary character slots. The original layout is therefore not even optimal under this narrow, coordinatewise criterion.

Source: J. Stolfi, [post 854, 18 September 2026](https://www.voynich.ninja/thread-4746-post-91270.html), also [quoted here](https://voynich.ninja/thread-4746-page-87.html). The [earlier target check](../c132-millet/) is different: this test holds the printed strings' numerical lengths fixed and does not try to recover either target from a transcription.

## Problem

The source supplies counts (4, 2, 6, 2, 7) outside four markers. A has gap lengths (18, 12, 34, 10, 41), B (17, 12, 34, 14, 53). Keep marker placements, total source length, target-specific rates and all other observations fixed. Try all C(20,4) = **4,845** positive ordered compositions of 21 into five parts. Many would not be viable texts. Only inverse identifiability from lengths is at issue.

For target length e, candidate count k and rate r use either the absolute distance |e−rk| or its floor. The latter is the absolute value of the signed error truncated toward zero. Test:

1. printed rates A = 5.400 and B = 5.449 exactly;
2. all rates within ±0.0005 of those values, endpoints included;
3. all positive rates reproducing the signed **original** errors under truncation: (16/3, 38/7] for A, (38/7, 11/2) for B.

In each test a candidate dominates the reference only if it is no worse in any gap at **every** allowed rate, and strictly better in some gap for every rate in each required target. We also checked a stronger version: one gap must be strictly better over the entire rate range within each target. The rates for A and B may vary independently.

|Required targets|Dominating compositions|One-slot moves among them|Stronger dominance|All separate gap minima attained together|
|---|---:|---:|---:|---:|
|A|1|1|1|1|
|B|2|2|2|0|
|A and B|1|1|1|0|

All six combinations of distance and rate convention give the **same sets**, not just equal counts. Single-gap minima compare every k = 1,…,17 before enforcing the total. The unique alternative dominating both is also A's unique simultaneous minimizer. It is **not** another way to reproduce the reported signed residuals. Nor is it a reason to edit the Chinese text. This is a post hoc check after noticing a possible one-slot move.

## Score caveat

Express displayed scores in thousandths. The printed gap components sum to 144 for A (displayed subtotal 143), and 1,162 for B (displayed subtotal 1,162). With the displayed marker penalties the displayed subtotals give totals 443 and 1,512. Separate rounding can create a one-unit discrepancy.

A single positive multiplier on the squares of the displayed integer errors, even when fitted separately to each target, cannot reproduce all component and subtotal values within half a unit. The same holds with half weights on the two ends. In A two interior gaps with an error of one receive 34 and 12. These tests do not address a different normalization, fully specified software, or the ranking after moving the markers. Coordinatewise dominance is independent of positive fixed weights on strictly increasing functions of each gap's absolute error.

## Exact checks

For each reference error intersect its signed interval with the others, respecting open ends. Floors can only change when r times some candidate count is an integer. Two continuous distances for a given gap can change order only at r = 2e/(k+j) for different counts k and j, on r > 0. Evaluate all relevant breakpoints and one rational interior point per interval. An independent implementation used inequalities on intervals; both output ledgers agree byte for byte.

From this directory, Python 3.10+ standard library. No network or writes.

```sh
sha256sum -c SHA256SUMS
python3 -I -B dominance.py --toys
python3 -I -B dominance.py --aggregates
python3 -I -B dominance.py --exact
```

The toy suite includes 312 comparisons with a dense rational grid on small cases. The export was tested with ledger bytes supplied in memory. Registration SHA-256 645a1243c5aa64cd201c51069e0b1281ecea459e478e962d6968716b3ff4e889; result 77f35b1ba43d280e44589dba185e4afd8e01727cc6606c68e7c016fa01609bb7.

One compact JSON line: number of compositions; rate intervals [lower numerator, denominator, closed flag, upper numerator, denominator, closed flag]; audits [rounded-component sum, printed subtotal, printed total, common multiplier feasible, end-weighted feasible]; 18 rows (floored then continuous, three rate conventions, A/B/both). Each row is the four counts above followed by the digests of the dominating set and the simultaneous-minima set (lexicographic arrays, compact JSON plus LF). No source texts, alternative strings, or per-position manuscript records are included.
