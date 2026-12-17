# C219-X | A zodiac index with two independently readable parts

The model is deliberately generous about collisions on each axis. Suppose the 299 whole labels were a ten-sign by thirty-position table with just one omission. Two signs may use the same sign code, and two positions may have the same position code. But the resulting whole spellings agree **if and only if** both codes agree. No spelling need be split by eye, no starting point need be known, and even the locations of the labels may be rearranged freely in this test. The alternative 20-by-15 layout is a mathematical sensitivity check, not a claim that all the diagrams are half signs.

## A quick check with no search

Suppose exactly x rows and y columns have an axis code used only once. Then exactly xy full spellings occur once in the complete table. Dropping one occurrence changes that number by at most one. For a 10-by-30 table, x is at most eight or exactly ten: a repeated row code needs at least two rows. If x is at most seven, xy cannot exceed 210. If x is eight or ten there is no multiple in 237 through 239. Thus 238 after one omission is impossible. This near miss alone does not tell us how many labels must change.

## Minimum number of exceptions

One exception may suffice on minimal counts alone. Once the additional rounded frequency constraints are imposed, the minimum across compatible profiles rises to two. Under a more restrictive interpretation of the published correction, eight or nine replacements are necessary. These are consequences of aggregates only, not recovered locations of mistakes.

* A: all 348 multiplicity profiles on 299 observations with 238 singletons and maximum multiplicity five.
* B: all 52 profiles in the first field of [C212](../c212-ranks/), using the additional weighted and rank conditions.
* C: the two alternative zodiac profiles in the fourth field of C212. This interpretation assumes the older combined counts were right and exactly one occurrence was added to the other list. It is not an established correction.

Entries below are ranges over the target profiles of the **minimum** number of replacements. Every profile is optimized separately. Free permits repeated axis codes; row requires different codes for all rows, col for all columns, both for both. A row is a sign in the first layout and a hypothetical half sign in the second.

|Layout|Rule|Partition pairs|A|B|C|
|---|---|---:|---:|---:|---:|
|10×30|free|235368|1–10|2–9|8–9|
|10×30|row|5604|1–10|2–9|8–9|
|10×30|col|42|3–34|9–29|11|
|10×30|both|1|32–48|35–46|36|
|20×15|free|110352|1–14|2–12|9|
|20×15|row|176|2–22|5–15|13–14|
|20×15|col|627|1–16|2–14|11|
|20×15|both|1|32–48|35–46|36|

The code multiplicities partition the row and column counts respectively. Full spelling multiplicities are all pairwise products, and each such spectrum can be realized by assigning a distinct name to each resulting pair. Permuting the axes lets any desired product cover the omitted position. For arbitrary renamings, let X_j and Y_j count types having at least j occurrences in model and target. Retained occurrences contributed by all matched types total at most sum_j min(X_j,Y_j): at each layer at most that many distinct pairs can reach the layer. Sorting each side by descending multiplicity and matching ranks realizes all layer maxima at once. Changes required equal target count minus the maximum retained; all other predicted tokens can be given the target names still needed. Removing one observation of a type with multiplicity m reduces only X_m by one. This costs one unit of overlap iff X_m was at most Y_m. Thus enumeration can store the number of types, counts by multiplicities 1 through 5, and treat any m>5 removal as free in the overlap calculation since Y_m=0 there. Singleton count changes by −1, +1 or 0 according as m is 1, 2 or greater. This ignores actual placements and is a lower bound for any stricter fixed-order interpretation.

## Limits and reproduction

The comparison with a historical system organized by degrees in [C214](../c214-degrees/) does not establish a rectangular layout, unique decoding, an omission or even the referents of these labels. Individual names, ambiguous concatenations, interactions between axes and additional out-of-grid positions are different models. No assignments, drawings, readings or specific spellings were used here.

Run offline in this directory using Node.js 18+ with the two sibling records:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

Small examples directly check 367 profile cases, 1,072 deletion trials and 148,479 assignments of type names with padding. The packaged logic was tested with in-memory inputs in V8. The independent implementation reproduced the compact output byte for byte. This was exploratory, after noticing the singleton obstruction.

The JSON line with LF contains rows [row count, column count, rule, number of partition pairs, minimum absolute singleton discrepancy, profile family records]. Each record is [number of targets, smallest and largest minimum costs, SHA-256 of the lexicographically integer-sorted rows [f1, f2, f3, f4, f5, minimum cost] encoded as a compact JSON array plus LF]. Here fk counts types occurring exactly k times. The slot that is omitted is free; the minimum cost refers only to additional changes among the remaining 299.
