# C475–C478: alignment choices and uncertainty in the candidate lists

A model with two fixed choices per region admits the exact 2-CNF test of C468. With three allowed local positional permutations, even if every region has the same length, same observation mask, and same three permutation rules, a broader family of inputs can express arbitrary graph three-colorability. This is about the class of optimization problems under these assumptions. It is not evidence that any specific historical alignment or cipher uses those choices.

Run `sha256sum -c SHA256SUMS`, then `node replay.cjs ../c371-word-list-and-wrong-anchor/expected.jsonl ../c371-word-list-and-wrong-anchor/replay.cjs | diff - expected.jsonl`. The program uses built-in artificial cases plus two byte-pinned pieces of an earlier audited control (aggregate and method code). It does not run the earlier code, read textual source inputs, or use the network. It compares exact color compatibility, direct candidate enumeration and a hybrid bounded-choice method.

## Three positional choices and a fixed target mask (C475)
Start with any finite simple graph. Represent each vertex by one region. For each edge e and each color c (one of three), give the two endpoints a shared source symbol s(e,c), a different endpoint-private source symbol p at each endpoint, and a different known endpoint-private target label t at each endpoint. Make two positions for each incident edge and color in a region: the first holds its private source p and has the fixed observed target t, the second holds the shared source s but is unobserved on the target side. A regional choice d swaps those two positions only for color c=d, simultaneously for all incident edges. These swaps are specified before considering compatibility; they do not select different target answers or masks.

If both endpoints assign color c to an edge, both demand that the same shared source s(e,c) map to two different target values, impossible for a function. If the colors differ across every edge, each shared source symbol is demanded at most once, all observed targets are distinct for distinct known slots, and the resulting map is a partial injection. No symbols are accidentally reused between edges or colors. With sufficient free target labels it can be extended to a total injection: without padding there are nine source symbols and six observed target symbols per edge; the extra target symbols need not be observed.

To make **the same three positional choices** usable everywhere in one constructed instance, use the same number of incident-edge blocks in all regions, equal to the maximum degree or at least one. Pad with two-position blocks whose symbols and known first target are private to that padding slot. An option now swaps the designated color slots in every block at exactly the same positions in all regions. Private padding cannot add a cross-region conflict. Isolated vertices can use these private blocks. The alphabet and input size can grow with the graph; this reduction does not establish hardness for one fixed small alphabet or arbitrary individual sets of three permutations.

The replay tests 1,099 labelled, nonempty artificial simple graphs of up to five vertices (including graphs with no edges) in both constructions. For the four-vertex complete graph, any three regions together can be assigned distinct colors but the full four cannot. The result does not contradict C468: that procedure assumes at most two choices per region and an exact global compatibility check. Merely checking all pairs, or every triple in a three-choice example, is not in general a joint solution.

## Few exceptional regions (C476)
If only b regions have more than two internally consistent choices, enumerate the product of those b choice sets. Reject a branch if those selected maps conflict. In surviving branches discard remaining alternatives inconsistent with the selected maps. An empty domain rejects that branch; a single alternative becomes a forced value; a two-alternative domain uses C468's exact 2-CNF check. The construction is complete because any feasible full selection lies in one of the enumerated branches, and the union of partial-map requirements has no higher-order restriction beyond injection consistency. Costs include the pair-compatibility checks, per-branch filtering and clause creation, as well as the linear implication-graph pass for that branch. This is not a claim of polynomial time when the product is large.

A zero-count branch does not demonstrate which local reading is historically wrong. Two different physical options may induce exactly the same observed partial map (a symmetric observed window is an example). They may be coalesced for the **existence** calculation only, but their identities must be retained when reporting whether the orientation or layout is determined. The artificial replay compares the hybrid solver and full alternatives enumeration on 480 varied instances and 4,181 per-original-choice support checks. A separate fixture admits two physical options with the same observed partial assignment.

The anchors, maps and alignment labels in C475–476 are artificial. No historical source was obtained, and no genuine translated anchor or actual region direction was determined.

## Nested repair sets in an earlier known edition (C477)
This is an aggregate-only analysis of C372 criterion E and C373, not a run of the candidate-layout solver on Latin. The earlier experiment has the same 45 encoded next-word queries and two fixed dictionary policies. It compares a clean four-heading reference, filling a single known erasure at its actual slot in all ways, and considering a single error at that **same** true slot but withholding its location from the predictor. All fills of that known slot are included in the one-unknown-error allowance (a fill equal to the corrupted value needs no edit). Since candidates are accepted if supported by any allowable repair, the per-case candidate sets are nested from clean to erasure to error. This statement depends on the earlier paired design; equal totals alone do not imply equal sets in unrelated comparisons.

| Comparison group | Clean wrong memberships | Known erasure | Unknown-position error |
| --- | ---: | ---: | ---: |
| D1 title dictionary, all 45 | 0 | 1 | 1 |
| D2 ordinary words, correct term present, 10 | 3 | 3 | 4 |
| D2 ordinary words, correct term absent, 35 | 7 | 9 | 9 |

The D1 erasure and error candidate sets are equal for every query because nested sets on the same cases have equal total cardinality and true membership is constant. In D2's ten present cases, clean and erasure sets are identical; the extra wrong membership in the error branch turns one previously unique correct case into a rival-bearing case. For the 35 absent cases, the same four queries have wrong-only results in all three modes: presence of any answer is monotone, and the count stays four. Nevertheless two new wrong memberships appear from clean to erasure among those already false matches. Erasure and error then have equal per-case candidate sets in the absent branch. The exact query and word identities are not recovered by these aggregate deductions.

## Adding only the correct word would not remove the rivals (C478)
In an explicitly unattainable **oracle intervention**, leave each D2 candidate dictionary unchanged except for including that query's genuine known title when it is absent. The actual planted assignment is compatible in all these modes, and criterion E tests membership candidate by candidate; this addition cannot displace other accepted entries. The 31 empty absent cases each gain a unique correct answer, and its four wrong-only cases each gain a correct answer **with rivals**. The ten cases that already contain the true answer are unchanged.

| Prior noise case | Oracle-augmented D2: correct only / correct with rivals | D1 title dictionary: correct only / correct with rivals |
| --- | ---: | ---: |
| Clean | 39 / 6 | 45 / 0 |
| Known erasure | 39 / 6 | 44 / 1 |
| Unknown-position error | 38 / 7 | 44 / 1 |

The intervention leaks the true answer per query, not a deployable dictionary-building policy or a meaning predictor. It separates known-word availability from pre-existing competitors. The reference is one known Latin edition with manufactured encoding and noise. No actual manuscript answer, method of manuscript acquisition, source word, or inferred mapping is included.
