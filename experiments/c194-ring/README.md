# C193-R / C194-F | How exact is the fourfold ring on f57v?

**Under either detailed published grouping below, the observations cannot form an exact shorter cyclic repeat. At least three individual positions must change.** This is true even if we let signs in different columns coincide in whichever way helps most. Merely moving the start around the circle cannot repair it.

This is about **reported classifications**, not whether those classifications are right. No manuscript image or underlying transcription was read for this comparison. No inference about a calendar, instrument, language, alphabet size or sound is made.

## Which units are being counted?

* [Zandbergen’s quire 8 catalogue, f57v](https://www.voynich.nu/q08/index.html) describes the second of four bands from outside: 17 units four times, some unlike in corresponding positions. A label near the upper left and lines in the bands suggest an entrance to the design. They are not four independently located repeat boundaries or a specification of reading direction.
* [Pelling, 2010](https://ciphermysteries.com/2010/07/01/astrolabes-nocturnals-and-voynich-manuscript-page-f57v) and [2018](https://ciphermysteries.com/2018/01/21/might-voynich-f57v-depict-nocturnal) discuss the apparent 17 and propose that the first two signs of each reconstructed 18 were joined. This is one author's hypothesis, not four additional measured slots or a finding that the ink was changed at a known date.
* [Simone Systems Research, “17 or 18?”](https://simoneresearch.com/research/voynich/atlas/f57v-wheel/) describes 17 groups delimited by editorial dots in a Zandbergen–Landini transcription. Dividing one group produces the project's 18 units. In the 17 view, position 9 differs between the first two and the last two repetitions; at 16 the first differs from the remaining three. Splitting moves the latter position to 17. At position 3 of the first repetition an alternative reading is possible: the report uses the one that gives 15 of 17 columns identical. We treat the other possibility separately.
* [Voynich Studies, “A ring of eighteen”](https://voynich.site/en/findings/list-pages/) reports four groups of 18 with variation at 9 and 17, in the same two patterns. It describes unrolling the design and checking individual signs. These are the project's claims. Matching indices alone do not establish aligned origins, direction, classification rules or independent underlying readings. We did not use the site's measurements or glyph tables.

The unit counts are internally compatible as **alternative conventions**, not evidence of 68 and 72 independently visible units. Neither the same starting point across publications nor the identity of Pelling's joined pair with the other project's split has been established. The even spacing in a schematic and measured geometry would be different evidence. The common observations in the published prose were checked by two reviewers.

## Anonymous conditions

Take m=17 or 18, n=4m. For each position j in 1…m compare that position in repetitions 1,2,3,4:

* At j=9, the first two share a value, the last two share a **different** value.
* At j=m−1, the first value differs from the common value in the other three.
* With u=0, all other positions are constant down each column. With u=1, position 3 also has a first-only difference. This is sensitivity, not another positive observation, especially when carried into the 18-unit grouping.

There are **no** constraints between different columns. Each completion is a way of choosing actual equalities across columns while preserving the specified ones within. Values need not be unique across positions, and the alphabet is uncapped. We do not reconstruct or distribute the signs.

## What is forced?

1. At u=0 the six Hamming distances between repeats, in order 12, 13, 14, 23, 24, 34, are **1,2,2,1,1,0**. For a common m-slot template the minimum number of positions to change is 2+1=3. This holds for **every** completion; with u=1 it is 4.
2. More strongly, **no** nonzero rotation can reproduce the unchanged ring, because invariance under any rotation implies a proper period dividing n. For every such period the best possible completion needs at least 3 changes at u=0, for both unit sizes. With u=1, this minimum is 4 except for m=18, period dividing 24, where it is 3. The 24 case need not hold for the actual alphabet. Rotating or reflecting the entire ring preserves these distances.
3. Even if each repeat may be permuted separately at no cost, repeats 2 and 3 differ in exactly one position. Their multisets **cannot** be equal. The minimum number of individual substitutions needed after free permutations ranges from 1 to 3 over completions (1 to 4 with u=1). Offsetting a start in each repeat cannot suffice.
4. An entirely different operation, systematically merging two **types** wherever they occur, could make all repeats agree after 1–2 such mergers (1–3 with u=1). This does not tell us whether any of those mergers is justified.

No insertions, deletions or post hoc boundary changes enter those calculations. A choice to treat two forms as one type is **not** the same as a correction of one position.

## Exhaustive bounds without guessing an alphabet

For each proper divisor p of n, measure the cost of replacing positions to get a word with period **dividing** p. This means each class modulo p takes its most frequent value. We report sharp minimum and maximum of that cost over completions, not the minimum cost of producing a word whose fundamental period must equal p.

Let d=gcd(m,p). The p residue positions split into d independent groups, each using q=p/d slots. Since q divides 4, enumerate all equality partitions of at most four target slots. For a fixed partition each observation column can map its one or two local values injectively to the partition's labels or two spare labels. Take maximum matches per column and sum. Choices in different columns can coexist by construction. Maximizing over partitions and summing over groups gives the best possible match. Conversely, choosing disjoint labels across columns minimizes the modal count at every residue: merging labels cannot decrease the largest count. This gives the upper endpoint of the cost range.

For arbitrary within-repeat permutations the substitution distance between bags is half the L1 distance of counts. The last two bags are identical; by the triangle inequality their common bag is an optimal target. Repetition 2 costs one. In repetition 1 the changes can either cancel as a cycle through distinct labels or use disjoint pairs for the maximal cost. For systematic mergers, regard the two values in each varying column as the ends of an edge. Each connected component must collapse; one common pair or disjoint pairs realize the extremes.

## Reproduction

Offline from this directory, using a modern Node runtime:

    node check.cjs --toys
    node check.cjs --full

JS executed in V8 with an in-memory file adapter. The toy tests enumerate 554 completions of eight small models, compare 2,323 completion/period cases, and check 19,479 multiset targets. The full check recomputes all 32 period rows. The single JSON line contains four [m,u,distances,permutation cost range,type-merger range,period rows] entries. Each period row is [p,minimum substitutions,maximum substitutions]. Two independently implemented calculations agree byte for byte on the aggregate. No external files are required beyond this directory.
