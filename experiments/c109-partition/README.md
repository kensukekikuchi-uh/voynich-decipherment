# C109-P | Can the two-marker capacities coexist with a row partition?

**Of 128 pairs previously left open in all three transcriptions, 68 clear this additional resource screen in all three, one remains unresolved, and 59 fail in at least one.** None of these counts is a count of translations. In particular, passing means the same nine component choices satisfy five upper-bound tests, not that a particular partition attains them all.

## Inputs and scope

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main run checked revision and content projections separately from its 140,635-byte HTML wrapper (SHA-256 723aeccca3d734b41e0f2b3bdc262fc694051bfb299cd2fb529be75595070edf). This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

Use [C106-C](../c106-gaps/) V only, with two **unknown fixed** nonempty marker spellings. These are not the occurrence-specific three variants in [C112](../c112-variants/). Start with each transcription's own remaining pairs in the C106 order. A target segment occupies 1–7 whole consecutive P0 rows of one face; all rows, including empty ones, must be partitioned into exactly 330 segments. We impose no per-face count and no editorial marks.

For 318 of 359 entries including headings, use the first 味 and first subsequent 主治. Write (x,z,y) for the counts before, between and after them. Match a pair of nonoverlapping markers in order and require all three lengths in the same segment to lie in [x,8x], [z,8z], [y,8y] **for one actual triple**. The 146 distinct triples suffice for this existence check, not for multiplicities. 225 entries have z=2 (16 gap types), the other 93 have z≠2 (75 distinct triples). O denotes segments compatible with the latter, T with the former. Both flags may hold. Only the gap may contain unknown units between the markers, not the marker spellings themselves.

## Necessary conditions

For nonnegative segment rewards u define

    B(l,u) = 330 l + sum_over_faces max_partition sum_segment (u − l).

This upper-bounds every exact 330-segment allocation; the maximization inside a face does not fix its count. All rows must be consumed, including those with no reward. Compute by integer dynamic programming; at l=0 with 0/1 weights, earliest-finish interval selection is equivalent because uncovered rows can be filled with singleton intervals of zero or positive reward. First require both l=0,1 bounds on the indicator of O or T to reach 318−29=289. This first gate R ruled out no additional pair.

Reuse C106-C's graph of five first and four second source characters, allowed output pieces of length 1–8, shared output capacities, and its 196 threshold. With a single simultaneous choice of the nine pieces, call a gap active if its C106 bonus is positive. Inactive types can account for at most one occurrence each; denote their number by q. H contains the union of supports of the **chosen** outputs of the active gaps, requiring the correct gap and the before/after lengths of a supporting source entry. The old two-character bound alone did not charge different outputs for occupying the same rows.

For each (a,b) in (1,0), (0,1), (1,1), (2,1), (1,2), require for every integer l=0..max(a,b):

    u = max(a × indicator(H), b × indicator(O))
    B(l,u) >= a(225−q) + b × 93 − 29 × max(a,b).

A doubly compatible segment cannot earn both rewards. The right side deducts at most q inactive two-character entries and allows all 29 missing entries to be charged at the highest price. In a partial assignment enlarge H to the union of all still possible positive edges and use an upper bound on q. Even zero remaining output capacity in a C106 bonus calculation does not remove an edge from H if the edge itself can still be active. A failed bound safely discards completions. Every passing witness is checked again by reverse interval DP and the direct C106 score.

## Results

| Version | Prior pairs | R | Excluded | Passed relaxed conditions | Unresolved |
|---|---:|---:|---:|---:|---:|
| ZL | 132 | 132 | 59 | 72 | 1 |
| IT | 128 | 128 | 56 | 71 | 1 |
| RF | 134 | 134 | 63 | 70 | 1 |

The limit was 200,000 internal search nodes and 10,000 terminal DP calls per pair, with 1,000,000 nodes and 100,000 terminal calls per version. Partial bounds are separate. Budget exhaustion is **state 2**, never exclusion. Both implementations report the same status stream and the same intersections: R 128, state 1 in all versions 68, nonzero in all versions 69. The marker strings alone are intersected; the nine components and partitions need not be shared across versions. Different weights may still use different favorable partitions. No simultaneous assignment to distinct source entries is demonstrated here.

## Replay

Keep the pinned sibling C106 intervals.py. Follow [C106](../c106-gaps/) for exact input files and environment. No fetching, raw text, witness strings or individual alignments are included here.

```sh
sha256sum -c SHA256SUMS
python3 -I -B partitions.py --toys
python3 -I -B partitions.py "$WS_HTML" "$IVTFF_DIR"
```

The loaded dependency runs its own toy checks. The additional artificial cases compare 720 partition-price evaluations and 3,974 assignment combinations over 40 small instances, including deliberate budget exhaustion. The exact sealed computations ran with originals held in memory. The export links the dependency's verified functions in place of an inlined copy; the combined code and toys were checked in memory, not the filesystem CLI with newly obtained originals. The full search can take tens of minutes per core.

expected.jsonl has three compact ASCII lines: (i) old input digest, ordered source-triple digest, distinct counts and face lengths; (ii) C106-C common result digest and retained pair counts and digests; (iii) [common, main diagnostics]. Each common per-version record contains the initial size, support-family and R-value digests, R count and digest, status digest, counts for states 0/1/2, passing and nonzero list digests. Intersections follow as count and digest pairs. The diagnostic gives the main node, terminal and partial counts and search ledger digest; the nonauthor's execution path is not required to match. Both signed the same common bytes after separately regenerating the prior stage.
