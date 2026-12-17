# C162-K | How many recurrent characters can keep a single spelling?

**At most 12 of the 18 recurrent non-marker characters in the two printed examples can keep exactly one spelling in a common cut.** Thus even this permissive model requires exceptions for at least six character *types*. The six are not a count of wrong letters, token edits, or additional code entries. This is a constraint on these particular examples, not on the manuscript in general.

## What is fixed

Use Jorge Stolfi's [September rooster example, #834](https://voynich.ninja/thread-4746-page-84.html) and [October bee-larva example, #1033](https://voynich.ninja/thread-4746-page-104.html). As in [C151](../c151-marginals/), take the unique minimum squared spacing error of 106 from 6,435 choices in the first example, and the five fixed marker locations in the second. These placements are not an independent discovery. Exclude the 13 marker occurrences. Each remaining character consumes **one to twelve** consecutive letters, in order, with every letter in the corresponding gap used once. A character chosen for consistency must use an identical literal spelling at every occurrence. Different characters can collide or share prefixes. Unselected occurrences are completely free within the width bounds. No words or sounds are assumed.

There are 103 non-marker occurrences of 81 distinct written characters: 63 occur once, 15 twice, two three times and one four times. Earlier checks of [within-rooster repetition](../c128-equality/), [bee endings](../c130-endings/) and the [eight cross-item links](../c159-tails/) did not require all these constraints together. The last row below repeats that eight-link control, not a second discovery.

|Scope|Recurrent types|Alone feasible|Simultaneous maximum|Number of maximizing sets|Union / intersection across them|
|---|---:|---:|---:|---:|---:|
|Rooster only|8|7|5|4|7 / 3|
|Bee only|2|0|0|1|0 / 0|
|Both, all recurrences|18|15|12|8|15 / 9|
|Both, only the eight 1+1 pairs|8|8|7|2|8 / 6|

The frequencies and eligible types are recomputed **within** each scope. A zero optimum has one maximizing set, the empty set. The eight joint maximizing sets with 12 types each account for 13 occurrences beyond the first occurrences of those types, out of 22 such occurrences overall. The remaining repetitions are not required to differ individually.

Requiring at least **three** letters for the selected spellings only, while leaving unselected widths alone:

|Scope|Recurrent types|Alone feasible|Simultaneous maximum|Number of maximizing sets|Union / intersection|
|---|---:|---:|---:|---:|---:|
|Rooster only|8|4|4|1|4 / 4|
|Bee only|2|0|0|1|0 / 0|
|Both, all recurrences|18|10|8|5|10 / 5|
|Eight pairs only|8|6|5|2|6 / 4|

## Why the upper bound is exact

For each selected type build the intersection of all locally admissible literal spellings. Within every gap propagate reachable boundaries from the left and from the right. Unconstrained runs of k characters span every length from k to 12k. Drop a spelling if even a relaxation in which its occurrences choose independently cannot give it support at some required position. Iterate, then branch on every surviving value of an unresolved type. For a success reconstruct and check a complete partition separately, with an ordinary prefix table.

Start with all individually feasible types. If a set is impossible, identify an infeasible subset F by trying deletions. Every feasible subset of the current set must omit at least one member of F. Recurse on every such deletion, skipping duplicates and branches too small to reach a tie. Do not prune ties. The reported count is of *sets of types*, not segmentations or keys.

An independent implementation used a boundary-factor computation with cycle branching. Both used the same two examples and agreed on the preflight and output bytes, including every maximizing-set digest. No evidence for language, reading order or translation follows from the counts.

## Offline verification

Use Node.js 20+ with the pinned [C151](../c151-marginals/) sibling. The first two modes do not require display texts. The last uses two local plain-text displays in the C151 format. No network or writes.

```sh
sha256sum -c SHA256SUMS
node coherence.cjs --toys
node coherence.cjs --aggregates
node coherence.cjs POST834 POST1033
```

The in-memory tests include 424 toy cases against 10,368 partitions and 338 reachable-boundary checks. The exported aggregate and toy functions were checked in memory; the actual article inputs were processed in RAM, not through the CLI file adapter.

Registration SHA-256 c3508af4149befc5157ca62b4fbd7f937b1111481440b3d4990b53a5cd084f55. Preflight f62f55f0f758e0655b3cb62c16666f7c3e0e5dd6eab4aa5ae7197ab664b6e62e, result 057ff367343c2e3d04e46a5b1153ae04ce4c297632cff5d2140a5a622ff23865. Compact ASCII JSON + LF. First line: C151 input digest, new first-seen ID array digest, both gap-length vectors, then [occurrences, types, recurrent types, excess, frequency histogram] by scope. Second: two tables in the row order above. Each row contains [eligible, individually feasible, maximum, number of sets, digest of sorted maximizing masks, union size, intersection size, minimum and maximum excess occurrence counts among maximizing sets]. Bits are ordered by increasing first-seen ID within the eligible list, starting at the low bit. No texts, solutions or individual type scores are included.
