# C701–C705: reciprocal row retrieval and shared-key edit budgets

Two separate exercises: C701, C702 and C705 use the archived C341–C342 and C565–C569 counts for two historical editions of the same f75r text. C703 and C704 are artificial extensions about shared substitution maps, not reanalyses of the manuscript. No original text, location correspondence, independent ink reading or semantic result is established.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c341-real-record-boundary-transfer/expected.jsonl ../c565-mutual-row-retrieval/expected.jsonl | diff - expected.jsonl
```

## C701: a two-way candidate need not be unique or same-numbered

For two-word queries, retain only the same 44 numbered loci with an eligible query in both editions. H admits exactly these 44, V also admits one other. A reciprocal H/V edge is a candidate row link reported in both directions. A same-numbered edge is a positive under the earlier operational scoring convention, not proven equality of the underlying physical fragments. The intersection size of the two sets of same-numbered hits is bounded by their marginal counts. An off-diagonal edge must be present in each direction, so the lesser of the two wrong-candidate counts bounds their total. Candidate links may share endpoints.

| Two-word rule | Reciprocal same-numbered edges | Reciprocal off-diagonal edges, upper bound | Same-numbered fraction among these edges, lower bound |
| --- | --- | --- | --- |
| L, literal | 25–30 | 5 | 5/6 |
| E, bag relabeling | 27–31 | 32 | 27/59 |
| S, boundary shift allowed | 27–31 | 76 | 27/103 |
| M, boundary merge allowed | 27–31 | 133 | 27/160 |

The lower bound on off-diagonal count is zero; the table does not recover the actual number. If the additional V-only locus is allowed, the upper bounds become 5, 33, 79 and 137. Relaxing E to S or M preserves both same-numbered hit sets in the archive, but the overlap bounds do not fix the remaining candidates. In particular, in E/S/M at least 9/20/24 same-numbered reciprocal edges, respectively, still have a rival in one direction or both. This last bound follows by tabulating overlap of the three categories on the 44 loci (same-numbered alone; same-numbered plus rivals; no same-numbered hit). It is not a per-row recall estimate, a causally assigned spelling error or a count of independent text samples.

## C702: require singleton candidate lists before reciprocity

A stronger rule keeps only an edge whose two original directed candidate lists each contained exactly one row. This is not making the graph reciprocal first and then recomputing degrees. In addition to the same-numbered singleton overlap, every off-diagonal reciprocal edge now needs a wrong-only query at both ends. With literal two-word queries the same-numbered count is 20–28 and the off-diagonal count at most one, giving a same-numbered fraction of at least 20/21. The E/S/M same-numbered lower bounds are zero, and the upper bounds for off-diagonal edges are 2/3/3. With four words and the E1 condition, the singleton rule yields 17–18 same-numbered edges out of the common 22 opportunities and zero off-diagonal edges in the archive. These are old administrative row labels, not independently authenticated correspondences.

## C703–C704: summed error cost is not the per-window budget

For already fixed aligned word bags with equal paired lengths, and a particular global character injection, a window's least substitutions after reordering letters within each word is the sum, over its word slots and mapped character bindings, of the positive source-minus-target count differences. Summing these per-binding deficits across windows gives a linear assignment objective. A minimum summed cost larger than the sum of individual budgets rejects the model. The converse does not hold: two keys can have per-window costs (0,2) and (2,0), respectively. With a budget of one per window, no key works even though the minimum summed cost equals two. Any nonnegative weighting of the separate budgets also fails to reject this example because the average of the two cost vectors is (1,1). Conversely, even an optimal summed key may violate an individual cap when another key with a larger sum satisfies every cap; the replay checks a three-slot example.

The earlier local-to-global theorem for exact bags cannot be applied after allowing one substitution at every slot. Use four letters on each side. In every source slot two letters have count two and two have count one. Across six target slots, cycle through every two-letter set given count two. For any shared permutation the cost on a slot is two minus the size of the intersection of the two high-count letter sets after mapping. Exactly one slot costs zero, four cost one and one costs two. Drop any one slot and a key can place the unique violation there; all six together cannot fit. All individual binding deficits are at most one in this fixture, so eliminating impossible binding edges alone is not a full solver.

An exact search for the budget of one can forbid each binding that individually incurs two or more substitutions in any window, then forbid every pair of distinct bindings that each incur one in the same window. Add the separate shared injection and require one image per source letter. These clauses suffice because the deficits are nonnegative integers. Where each source letter retains at most two candidate images, its choice is binary and the remaining constraints are 2-SAT; wider rows can be branched on before using that tail. "Row" here means a source letter's candidate destinations, not a numbered manuscript row. This synthetic setup fixes all target bags before fitting, and none of its counterexamples claims a manuscript error or missing letter.

## C705: combining the two archived reference screens without assigning two targets

Reserve all reciprocal singleton four-word E1 pairs first. Then accept an original reciprocal singleton two-word literal pair only when both endpoints remain unreserved. Use the original singleton lists from each direction; filtering does not create new singletons. Every retained four-word pair is same-numbered in this benchmark. It cannot destroy a same-numbered short pair: if the true short pair touches a reserved endpoint, it is that same pair. The number of same-numbered edges after both steps is the union of the two same-numbered sets, bounded by 20–44 on the outer common 44. Short fallback adds at least two and at most 27 same-numbered pairs compared with the long-only rule, but compared with the short-only rule the improvement can be zero. The possible one off-diagonal short pair survives only if neither endpoint was reserved. Both endpoints then belong to the common 44 and exclude two different same-numbered pairs, limiting the total same-numbered count to 42 when an off-diagonal pair survives.

This is a bound over anonymous statuses, not a measured pooled score. The first eligible short window need not be the prefix of a longer one; nested eligibility of a row is not physical alignment of its windows. No pair identity or raw candidate graph is available here.
