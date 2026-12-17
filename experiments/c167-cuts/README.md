# C167-P | Are the two repeated characters closer at the printed endpoints?

**Neither cost meets the registered cutoff.** In the five-marker layout, 998 of 1,071 cut pairs do at least as well as the actual endpoints on the largest edit distance. On total edits the count is 946. This is a check of local spelling, not of the marker spacings, which remain fixed. The first occurrence supplies the two dictionary entries; the later two are the comparisons.

Source: [Jorge Stolfi, post #1033, bee-larva example](https://voynich.ninja/thread-4746-page-104.html), as in [C166](../c166-radius/). No new manuscript transcription. This post-hoc diagnostic uses the same example and overlaps the earlier checks.

## Procedure

The first gap of 13 letters is the whole two-character phrase. Try all 12 positive splits. Within the second and third relevant gaps rotate the full letter strings independently, with the original included once. At each new endpoint choose a suffix long enough for two nonempty outputs and short enough to leave a letter per preceding character. Each later split may differ. Score the four later outputs against their respective first forms by unit Levenshtein distance.

Separately minimize their maximum and their sum, optimizing all splits again at every cut pair. At the original endpoints the optimum maximum is 5 (two first splits) and the optimum sum is 19 (seven first splits) in both layouts. The two optima need not describe the same dictionary.

| Layout and cut restriction | Cut pairs | Max no worse | Sum no worse |
|---|---:|---:|---:|
| Five markers, all | 1,071 | 998 | 946 |
| Same terminal letter in each gap | 5 | 5 | 5 |
| No possible suffix crosses a new join | 22 | 18 | 18 |
| Three markers, all | 8,122 | 6,351 | 6,764 |
| Same terminal letter in each gap | 48 | 48 | 48 |
| No possible suffix crosses a new join | 264 | 230 | 218 |

The full counts use 63 × 17 and 131 × 62 cut pairs. Under the five-marker rule the maximum alone ties at 942 cuts. Neither criterion reaches the top 5% including ties in either layout. Counts are not probabilities under a historical null. The cuts overlap, may cross real word boundaries or create artificial joins, and preserve a selected marker placement, not the identities of all unused marker candidates. These two layouts are not independent. A contextual transduction could behave differently.

## Computation and checks

For each first split and each rotation, sweep a Levenshtein row with free leading prefix for the left part and a reversed, anchored row for the right part. Limit the sweep to the allowed suffix capacity. At every internal break both outputs must be positive. An empty left minimizer at a positive break can be replaced by the single last letter at no greater cost, since the first spelling is nonempty. For one first split the later gaps are independent, so their separate maxima combine by max, and their separate sums by addition. Finally minimize over first splits.

From this directory with adjacent C166 and Node.js, local reads only:

```
node cuts.cjs --toys
node cuts.cjs --aggregates
node cuts.cjs POST1033
```

The last command expects the authorized display format in C166. The in-memory tests compare 1,620 small cases with direct enumeration, including ties. The prior input and full C166 results were regenerated before scoring. The toy and aggregate functions were checked in memory; the article run did not use the CLI file reader. Two implementations agreed byte-for-byte.

Registration SHA-256 db3aa31ce9bb199f01ced851fcf0d8afc34f0eb656a645274b9750cb54ef1e86. Compact JSON lines: C166 hashes and, in five- then three-marker order, gap lengths, suffix capacities, rotation-grid digest and three denominators; then the two score blocks. Each block holds the digest and observed instance of [best maximum, number of first splits, best sum, number of first splits], then three rows [denominator, maximum stats, sum stats]. Stats: minimum, maximum, lower/equal/higher counts, sum, top-5% flag. No individual strings, dictionary or cut table is distributed.
