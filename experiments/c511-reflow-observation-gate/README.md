# C511–C515: distinguish a mark attached to content from one attached to layout

This is a finite pre-registration design for a future eligible source, not evidence that a particular manuscript sign has either role. All test observations in the replay are artificial. Prior aggregate and README bytes are pinned to keep the documentary audit's scope fixed; no original words, images, layouts, or old replays are opened or used.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c239-line-structure/README.md ../c239-line-structure/expected.jsonl ../c368-figure-marker-continuity/README.md ../c368-figure-marker-continuity/expected.jsonl ../c416-character-spans-and-cuts/README.md ../c416-character-spans-and-cuts/expected.jsonl ../c426-reciprocal-positional-transfer/README.md ../c426-reciprocal-positional-transfer/expected.jsonl ../c433-matched-editorial-roles/README.md ../c433-matched-editorial-roles/expected.jsonl | diff - expected.jsonl
```

## Make the two hypotheses make different predictions (C511)

Before inspecting the mark, register the same intended content and corresponding slots, independent physical line boundaries for distinct physical reflows, and a fixed rule to identify the candidate mark and record an absence. Each fixed comparison family covers specific occurrences of the same independently identified unit under the intended model. H1 predicts that the mark appears at every registered edge and nowhere else (fixed binary vector E). H2 allows each family its own constant presence bit, regardless of position (set L). In family i, if there are eᵢ edge and nᵢ non-edge observations, the two allowed constants disagree with E in eᵢ or nᵢ positions. The minimum Hamming distance between the hypotheses is the sum of min(eᵢ,nᵢ). Occurrences of a family observed only at edges or only away from them give no separation.

One arbitrary unknown wrong bit allowed on **either** hypothesis requires minimum distance at least three; one missing bit at a known position requires at least two. At distance two under one unknown error, an observation obtained by taking the disagreeing bit at one position from each explanation is consistent with both. If H1 were only “the mark may occur at edges but can always be omitted,” it could generate all zeroes, already allowed by H2. Thus the optional-edge variant is not universally distinguishable under these assumptions. The rule does not convert unreadable or unaligned marks to zero.

## When uncertainty affects a whole recording or source block (C512)

Use fixed disjoint units for changes or losses, rather than assuming individual marks have separate errors. For each family i let Aᵢ be the groups containing an E=1 observation, and Bᵢ the groups containing E=0. After removing groups S, compatibility with a family-constant explanation is possible exactly when Aᵢ is contained in S or Bᵢ is contained in S, for every family. A conflict graph puts an undirected edge between each group in Aᵢ and each in Bᵢ, with a loop if a group is on both sides for that family. The criterion is precisely that S is a vertex cover. The minimum number of groups in which a family-constant explanation must differ equals the minimum cover size: every discrepancy set covers the graph, and a cover leaves at most one binary value in every family outside it, so an assignment can match there. Loops force their groups into every cover.

Known one-group erasure requires cover size at least two; unknown one-group corruption allowed on both hypotheses requires at least three, where an entire group's mark bits may be altered. Family and group membership and the physical boundary labels are frozen, not among the bits being corrupted. The general threshold problem is the vertex-cover problem: even one specific family per edge is enough to represent any loop-free graph. This is not a complexity claim for every restricted historical comparison.

## Audit of existing evidence scope (C513)

The earlier line-ordinal and marker contrasts (C239–242) use editorial records and same-quire/same-face reference classes, not known repeated content under independent physical reflows. The C368–370 figure-interruption notes distinguish a tagged fragment with more text from other annotations; they do not supply a second independently written copy with a moved physical line boundary. C416–419 and C426–432 align identical normalized letters at some differently divided editorial intervals within the same manuscript. C433–435 follows the same physical folio and shared editorial dots. None of these five verified input packages contains the independently registered paired reflow-and-mark observation required by C511. This is an audit of their published scope, not a search or claim that a suitable document could never exist. C14-L's earlier folded-line summary likewise does not establish two genuine reflows; that unpinned summary is context only and is not one of the five checked archive packages.

## How much does splitting the comparison unit after seeing E cost? (C514)

Allow the family-constant model to arbitrarily divide at most s original families into two subfamilies after seeing the boundary assignment. Splitting a family could make its cost zero by putting E=0 and E=1 into different subfamilies. With Hamming loss counted per row, the minimum distance falls by the sum of the s largest old costs min(eᵢ,nᵢ). This need not hold when an independently specified split is fixed before seeing the result. At group level, summing or sorting row costs is not generally correct: even ten conflicting rows can fall in a single group. In one artificial example the two largest family row costs land in one group, so splitting either alone leaves that group and another group disputed. Splitting the smallest-cost family instead removes the second disputed group. Prior family registration and an explicit nuisance budget matter more than the apparent number of repeated marks.

## How many genuine error/loss units would be needed? (C515)

Under three explicit regimes the smallest possible number of units for known one-group erasure (distance two), or unknown one-group corruption (distance three), is:

| Permitted structure of groups | Erasure | Corruption |
| --- | ---: | ---: |
| Within a single family a group may contain both statuses | 2 | 3 |
| No within-family loop; a group's statuses can vary across families | 3 | 4 |
| A group has one edge status across all its observations | 4 | 6 |

In the first regime a loop on each group achieves distance g in g groups. Without loops a cover of all but one group always exists, and a complete graph achieves distance g−1. In the third regime the conflict graph is bipartite by edge status, with a cover of size at most floor(g/2); disjoint cross-status pairs achieve that bound with an even number of groups. These are lower bounds and matching artificial constructions, not word counts, independent linguistic witnesses, or achievements on this manuscript. In practice group definitions must match the provenance and plausible error/loss mechanism.
