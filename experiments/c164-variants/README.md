# C164-R | How many variants are unavoidable in the two published examples?

Even with the cuts chosen to help, **six character types must vary, with at least eight extra character–spelling entries.** There are 81 types, so the smallest such dictionary has 89 entries, counting the same spelling under two types twice. One type occurs four times and must have four different spellings. It is the only type that occurs four times. This is a conditional test of a fixed segmentation model, not a claim about historical pronunciation.

## Scope

Use the two public displays in Jorge Stolfi's [rooster example #834](https://voynich.ninja/thread-4746-page-84.html) and [bee-larva example #1033](https://voynich.ninja/thread-4746-page-104.html), not additional manuscript transcriptions. Adopt the gap placements from [C151](../c151-marginals/), including the squared-error 106 choice and the five fixed markers. As in [C162](../c162-coherence/), the 103 non-marker characters each consume 1–12 consecutive letters, in order, exhausting their assigned gap. Different characters may share a spelling. All letter strings are compared exactly. No variants are allowed within a single character occurrence.

The frequency histogram is 63 singletons, 15 doubles, two triples and one quadruple. C162 showed that at most 12 of the 18 recurrent types keep one spelling. This follow-up asks about the remaining occurrences and whether minimizing one cost makes another worse. The examples and earlier checks were already known.

## Joint result

A pattern records the partition of each type's occurrences into equal-spelling blocks. It does not record the spellings or their cut positions. Minimize six costs at once:

| Cost | Definition | Minimum |
|---|---|---:|
| C | Types using more than one spelling | 6 |
| D | Sum over types of (number of spellings minus one) | 8 |
| M | Occurrences outside their type's largest block | 8 |
| F | Occurrences not matching their type's first, rooster then bee | 9 |
| R | Same, bee then rooster, preserving order within each item | 9 |
| L | Largest number of spellings for one type | 4 |

There is one nondominated vector, realized by eight patterns. **Eight is not a count of cuts or dictionaries.** At this vector, four doubles split, the quadruple splits fully, one triple splits 2+1, and one stays intact. Among the 22 non-initial occurrences (103 minus 81), at least nine differ from their first spelling in either order. This is not out-of-sample prediction: all cuts may use both targets.

## Why a relaxed search is exact here

1. Enumerate all 375 products of restricted-growth partitions of the three types occurring more than twice. For each product, require equality inside every block, but do not require distinct blocks to differ. Search which of the 15 doubles can also be forced equal simultaneously. The first double by first-seen ID is the low bit.
2. The engine filters literal spelling domains by forward and backward boundary reachability, branches on remaining domains and verifies a full cut at every positive terminal. A failed subset requires dropping at least one member. The search explores such deletions and keeps all jointly largest masks. Of 375 products, 365 are infeasible even with no doubles required; the other ten all attain eleven of the fifteen.
3. For a fixed product, losing another double cannot improve any cost and increases D. If two unconstrained blocks accidentally coincide in a witness, their true merger strictly reduces D and cannot increase any other cost. Thus a relaxed optimum with such a merger is dominated by a represented true pattern, or by a further improvement at that product. Every nondominated relaxed pattern is realized exactly and every true nondominated one is counted. This argument is not a count of the inferior patterns.

## Reproduction

From this directory, Node.js with adjacent C151 and C162 packages. Reads local files only. See C151 for the two authorized display inputs.

```
node variants.cjs --toys
node variants.cjs --aggregates
node variants.cjs POST834 POST1033
```

The tests compare the full frontier and counts against 3,994 direct cuts over 164 small cases. The aggregate and toy functions were verified in memory. Actual displays were processed in RAM, not through the command-line file reader. Two implementations produced the same bytes for both registered lines.

Registration SHA-256 35d588e9a0cabf275e7fc67f967b4ae79f2fe14f6953149da6f2ddc3cd465334. Compact ASCII JSON plus LF. Line one: C162 input and output digests and digest of the ordered partition product. Line two: product count, feasible count, histogram indexed by maximum doubles forced equal (−1 through 15), digest over rows [maximum, mask count, digest of sorted maximizing masks], frontier rows [C,D,M,F,R,L,number of patterns], component minima. No individual character, cut or assignment is distributed.
