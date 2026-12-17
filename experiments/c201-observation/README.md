# C201-R/T | Which signs on f49v would discriminate the counts?

**Compare positions 1 and 6 in the margin, counting from the top, not text lines 1 and 6.** Under a one-to-one notation the five-count requires the same sign and the seven-count requires two different signs. But allowing even two signs per number leaves cases where *the entire column* could be identical under both counts. This is a proposed observation, not a reading of the signs.

## What is fixed?

Use [C198-I](../c198-identities/) at ed62c2a. In an ordered column of 26 sign positions, the first five have distinct classes. For r in {0,2,3,4}, positions 2+r, 10+r, 17+r belong to the same class (mask 29); mask 31 adds r=1. Assume one unused text line (the first) and one unpaired sign t. A sign at j<t is assigned to line j+1; at j>t to line j. The sign at t counts as an observation but has **no** number constraint.

Both counts start at 1 on line 2 and advance by one, wrapping to 1. The seven-count has no reset and t=7–9. The five-count resets to 1 after lines (8,15) with t=7–9, (9,15) with t=15–16, or (9,16) with t=22–26. The main comparison pairs every permitted seven-count placement with every permitted five-count placement, 30 pairs. A paired sign cannot stand for different numbers **within** a model. Each number may have up to c different signs, c=1 or 2. Names of sign classes do not matter. We compare equality of signs, not their assigned numbers across models.

## Results

For fixed panel S the distance between two columns is the minimum number of observed positions to omit before the two equality patterns agree. Minimize over all legal completions and placement pairs. Requiring this minimum to reach r excludes simultaneous explanation of an exact reading (r=1), after any one abstention (r=2), or allowing one misclassified position under each model (r=3). Deleting the disagreeing positions leaves a common equivalence relation; conversely an agreement subset defines a bijection of the retained class names, extendible with fresh names. Hence this distance equals Hamming distance under optimal renaming. One error per model can bridge at most two positions. This does not cover a shifted index, merged or split positions, or inconsistent judgments of individual pairs.

|c=1|Minimum panel size|Number of minimum panels|Lexicographically first|
|---|---:|---:|---|
|Exact|2|3|1, 6|
|One omission|5|234|1, 2, 6, 15, 22|
|One classification error|7|756|1, 2, 3, 6, 15, 23, 24|

Positions 1 and 6 map to lines 2 and 7 in every placement. Both precede even the earliest reset, so they carry numbers 1 and 1 in the five-count, 1 and 6 in the seven-count. One position alone never distinguishes equality patterns.

For **c=2** there is no universal panel for any of the three goals. Of the 30 placement pairs, the complete-column minimum distance is zero for 7, one for 15, two for 7, and three for 1. All seven ambiguous pairs have the seven-count t in 8–9 and five-count t in 23–26. This does not say every possible observation is ambiguous. In both models the unpaired sign is allowed to agree with any class or to have its own. The two masks give the same answers.

## Follow-up T: the cost of letting t move

After seeing the results we asked what an independent positioning constraint would change. If both counts must leave **the same sign** unpaired, inspect **1, 6 and 26**. Under the five-count all three map to number 1 and can have at most two sign classes; under the seven-count they map to 1, 6 and 4 and must all be different. Even the complete column does not guarantee separation after one omission in this comparison.

|Restriction, c=2|Placement pairs|Minimum size, exact|Number of minimum panels|First|
|---|---:|---:|---:|---|
|Same t|3|3|6|1, 6, 26|
|Both t ≤ 9|9|3|6|1, 6, 26|
|Both t ≤ 16|15|3|3|1, 6, 26|
|Both t ≤ 22|18|6|18|1, 2, 6, 15, 23, 26|
|Both t ≤ 23|21|Impossible|0|–|
|Both t ≤ 26|30|Impossible|0|–|

The positioning restriction is not supplied by this calculation. Nor do the assumptions imply that the manuscript used either of these counts.

## C203-P | Is the two-position observation already available?

We did not find an explicit same-or-different judgment for **signs 1 and 6 under this indexing** in the prose checked. In [Quire 7, f49v](https://www.voynich.nu/q07/index.html) the 26 separate signs are described in relation to the lines; the numerals are located next to text lines 2–6. The same author's [writing survey](https://www.voynich.nu/writing.html) locates the numbers next to the upper five signs. As in [C181](../c181-counter/), these count different things. Approximate alignment does not locate a specific unpaired sign. We therefore leave both the classification and the positional choice open. This was a targeted check after designing the comparison, not evidence that the comparison is absent from all literature. We did not read the image, tables or any sign string to fill the gap.

## Exact check

For each position record a pair of tags (its two numbers), using a blank for no partner. Each fully specified pair is a cell of a bipartite graph. A set of positions permits agreement exactly when each tag touches at most c different cells in the set. Necessity: distinct tag pairs touching a common tag cannot share a sign, because the numbers on the other side differ. Sufficiency: assign one sign class per occupied cell. A single-tag position can join a compatible class if there is one; otherwise it can introduce a class for its unused tag without burdening the other model. An entirely blank position is free. The mandatory triples have identical full tags within each triple. The first five carry different numbers. Each model can extend the pattern to all unobserved positions on its own, copying a required triple sign when present and reusing an existing class for each other number or introducing its first class. The maximum full-graph degree is consequently the minimum common cap for full-column agreement.

Enumerate maximal allowed cell sets. Each defines a mask of positions outside it. The panel distance is the smallest number of selected positions in any such mask. Supersets of other masks are redundant. Scan subsets in increasing size, including all ties at the first successful size. A separate row-wise optimization checks the distances by maximizing retained weight subject to both degree constraints.

    node check.cjs --toys
    node check.cjs --full

Offline, modern Node, with the adjacent C198 aggregate. The V8 check used in-memory files. Tests compared 120 small cases, 17,805 pairs of partitions and 5,952 panels with direct enumeration. A separate implementation matched all four JSON lines byte for byte, using a different search for panels.

Records in expected.jsonl: [mask, period, t, resets] rows copied from line 1 of C198; [mask, t7, resets5, t5, distance at c=1, distance at c=2, minimum common cap]; [mask, c, r, minimum size, number of panels, first panel]; and [mask, upper limit on t (0 for same t), number of placement pairs, complete-column minimum distance, minimum size, number of panels, first panel, distance for 1/6/26] for the c=2 follow-up. Size −1 denotes impossibility. Only anonymous positions and derived counts are included.
