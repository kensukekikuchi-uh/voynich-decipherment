# C625–C628: chance hits under a fully wrong index assignment

The point of the known Latin chapter control is to distinguish a plausible wrong match from an independently given location. This examines the archived C248 exact and ending-relaxed candidate tables through their anonymous margins only. A random procedure in this note permutes 77 chapter indices without fixed points. It does not say chapter text, historical order or plant referents were random. No actual indices, titles, spellings or historical source files are opened.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c247-known-herb-names/expected.jsonl ../c247-known-herb-names/replay.cjs | diff - expected.jsonl
```

## C625: exact probability of one edge; bounded probability for a pair

An edge is a fixed accepted query–chapter pair at a wrong index. In the uniformly random fixed-point-free assignment, any one given edge has probability 1/76 because relabeling other indices is symmetric. Two edges sharing a query or a target cannot occur together. For two compatible edges remove their two query rows and target columns. There remain 75 rows and 75 columns, with r forbidden original diagonal cells, where r is 77 minus the number of distinct indices in the union of their query and target indices. Thus 73 ≤ r ≤ 75. The number of completions is inclusion–exclusion: sum over k=0 through r of (−1)^k times choose(r,k) times (75−k)!. The ratio to the number of 77-index derangements is largest at r=73 and smallest at r=75. We compute these quantities exactly as integers; no hit independence is imposed.

## C626: bounds on the chance of any accepted wrong-index match

Write M for the number of off-diagonal accepted pairs and w for the number of queries with one or more such pairs. To upper-bound the number of compatible pairs of edges, subtract the forced same-query pairs; their minimum comes from distributing M edges as evenly as possible over w rows. For a lower bound, separately overbound the same-query collisions by concentrating extra edges on one row and the same-target collisions by packing columns to capacity w. No two distinct edges share both their row and their column. This yields 50–148 compatible edge pairs for exact matching and 363–1,203 for ending-relaxed matching.

Let K be the number of accepted wrong-index hits in a derangement. Its mean is M/76. The two-term inclusion–exclusion lower bound for P(K≥1) subtracts an upper bound on E[choose(K,2)] from the mean. The probability can also be bounded above using the fact that K≤w, which gives choose(K,2)≤w(K−1)/2 whenever K≥1. Subtract 2/w times a lower bound on the pair-co-occurrence expectation from the mean. Combining these bounds gives the following outward-rounded ranges, not exact probabilities estimated from trials:

| Rule | Mean accepted hits | Probability of at least one accepted wrong-index hit |
| --- | ---: | ---: |
| Exact | 18/76 | 21.0872%–23.5528% |
| Ending-relaxed | 50/76 | 44.6805%–65.3465% |

This differs from the earlier restricted cyclic-offset null; the selection mechanism for wrong assignments matters. A wrong index might genuinely mention the same plant, so even the larger range is not a botanical false positive rate.

## C627–C628: two meanings of a new wrong hit

Ending relaxation retains every exact hit. Let F count hits among the 32 newly admitted edges and E count exact hits. The indicator of F≥1 with E=0 is at least F − choose(F,2) − E·F. The pair terms only involve an edge newly admitted by relaxation. On each formerly hit-bearing query row, every new edge conflicts with at least one exact edge; on each of the 15 newly hit-bearing rows, k new edges yield at least k−1 same-row conflicts among themselves. At least 17 pairs are thus incompatible. This yields a probability of **23.5932%–42.1053%** for a relaxed hit when the same assignment has no exact hit. The upper bound is the mean count of new-edge hits. This is an unconditional probability of the joint event, not a probability conditional on the exact rule being silent. A broader event is that at least one of the 32 newly admitted wrong edges is hit, regardless of whether some other edge also gives an exact hit. Its mean count is 32/76, and the probability bounds are 33.4721%–42.1053%. The latter calculation uses at most 28 affected query rows and the same combinatorial union bounds. Different event definitions should not be combined as if they were independent options or actual historical rearrangements.
