# C159-A | How many of the eight links match on one and the same cut?

**A joint cut with seven matches exists but occupies just 2.266 × 10⁻¹⁹ of the allowed cuts. No cut supports all eight links.** If only matches at least three letters long count, the most that can coincide is five. This is an exact distribution within a model. It is not a historical probability or evidence that a well-motivated segmentation rule could not find rare cuts.

Use [Stolfi #834](https://voynich.ninja/thread-4746-page-84.html) and [#1033](https://voynich.ninja/thread-4746-page-104.html), not original manuscript images, transcriptions, or unpublished files. Take the same 15 gaps, eight links and fixed marker layouts as [C151](../c151-marginals/) and [C157](../c157-joint/). In particular, keep the unique lowest squared-error choice in #834 and the five proposed markers in #1033. Each occurrence outside the markers consumes 1 to 12 consecutive target letters. Each legal joint cut has unit weight. A link counts when its two slots have identical spellings of length at least t. A mismatch does not disqualify a cut. Different characters can share spellings. The other 87 occurrences remain unconstrained.

## Distribution

Let Z count matching links on a cut. The columns give **fractions**, not percentages. The integer ledgers hold all nine cells, including zeros.

|k|Z ≥ k, t = 1|Z ≥ k, t = 3|
|---:|---:|---:|
|0|1|1|
|1|0.01914693|0.001649620|
|2|0.0001530852|9.72046 × 10⁻⁷|
|3|6.52669 × 10⁻⁷|2.47889 × 10⁻¹⁰|
|4|1.54036 × 10⁻⁹|2.27468 × 10⁻¹⁴|
|5|1.90490 × 10⁻¹²|3.06517 × 10⁻¹⁹|
|6|1.09905 × 10⁻¹⁵|0|
|7|2.26615 × 10⁻¹⁹|0|
|8|0|0|

At t=1 the possible exact sets of matching links number 192 out of 256. Two distinct sets contain seven matches. At t=3 the corresponding numbers are 52 and two sets of size five. Neither calculation permutes the eight links.

For a cut distribution supported entirely on the top event, the divergence from the uniform distribution on cuts is at least minus the base-2 logarithm of the top event's share. This follows by conditioning the uniform distribution on that event: the remaining divergence from the conditional distribution is nonnegative. The integer part of the lower bound is **61 bits** in both cases. It measures the concentration needed to always select an optimum, not the file size of a solver or the historical cost of a writing rule.

## Exact count and verification

For each subset of links, require just those equalities, counting solutions with additional matches as well. The vertices of a graph are gaps; each required link is an edge between two gaps whose slots must take the same spelling. Within a gap count cuts by a prefix-length recurrence. If the vertex has one remaining edge, send the number of local completions for each spelling to its neighbour. Sum over spellings explicitly at a cycle, and multiply counts of disconnected components. Subset inversion then gives the mass for **exactly** each set. Check nonnegativity, threshold nesting and all binomial moments. Moments 0, 1 and 2 match the prior ledgers. The second moment here means the binomial moment E[Z(Z−1)/2], not E[Z²].

The method was fixed after those earlier results were known. In 48 toy layouts, 1,982 joint cuts were checked by direct enumeration, including cyclic constraints and varying thresholds. Both calculators independently used gap graphs; the numerical ledger agrees byte for byte. They do not represent independent evidence about the manuscript.

From this directory, with the two sibling ledgers and scripts present, recent Node.js, no network or writes:

```sh
sha256sum -c SHA256SUMS
node tails.cjs --toys
node tails.cjs --aggregates
node tails.cjs /path/to/authorized-post-834-display.txt /path/to/authorized-post-1033-display.txt
```

The last mode requires local displays meeting the C151 checks. Original computations used the public displays in memory. Node's toy and aggregate functions were rechecked without exporting the source displays. Registration SHA-256: fba243cd261e099d7ea551d369be2bfaf90cf499284465793b8499de6bba227e.

Line 1 of expected.jsonl contains digests of C151 inputs, the C151 width 1–12 row, and C157 results. Line 2 contains, for each t: [t, required-set count digest, exact-set count digest, number of positive required sets, number of positive exact sets, maximum Z, number of maximal-size sets, exact histogram, upper tails, binomial-moment numerators, integer log floors with −1 for empty events]. Digests use compact ASCII JSON and a final LF; counts in the hashed arrays and the three histograms are decimal strings. Subsets sort by bit mask with first-item order, least significant bit first. No individual cut, spelling, position or proposed reading is redistributed.
