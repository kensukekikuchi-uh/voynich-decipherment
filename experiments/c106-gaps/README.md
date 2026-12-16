# C106 | Repeated two-character gaps between the two markers

**128 marker pairs are not excluded in any of the three transcriptions.** These pairs meet a relaxed threshold, not a demonstrated assignment of 196 segments. This is a necessary-condition search on the already inspected source and manuscript in [C105](../c105-double/README.md). It does not recover the missing 330-entry segmentation, identify any reading, or test a proposed historical key. The symbols A and B below denote unknown marker spellings, not Currier groups.

## Fixed data

* Same Chinese Wikisource contributors, [revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). W1 includes headings. The HTML wrappers in A/C (140640 B, SHA-256 2dc4d9ae0a7001948334393cc7bf3264f5dbd09c5fa9743e8aa629bb82f27fdd) and B (140635 B, 723aeccca3d734b41e0f2b3bdc262fc694051bfb299cd2fb529be75595070edf) differ; the revision and prescribed text projections agree. No identity with the source edition used in [Stolfi's draft](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf) is established.
* Same [C100](../c100-cohort/README.md) IVTFF inputs and attribution, [fixed commit](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw), 23 faces f103r to f116r except f109/110, through locus 30 on f116r, first alternative. Join letters and uncertainty units within a proposed 1–7 whole-line interval of a single face. No independent manuscripts or image observations are added.
* C105 identifies 味 and the first subsequent 主治 in 318/359 entries. For 225 of the entries the source string g between the markers is exactly two characters; these form 16 distinct ordered pairs. We inspect this largest length class alone. Every ordinary character has width 1–8, marker spellings are stable, and target positions for the same source gap must share an output G. Of 359 possible entries, any 29 may be dropped. We give all those exemptions to the two-character class, leaving a required **196** in V. U additionally grants one exemption per line containing an uncertainty unit (61/8/9). The literal A and B cannot contain the uncertainty unit in either setting; G can. The remaining entries impose no further conditions here.

## A. How many gaps fit in separate intervals?

For each of the marker pairs surviving C105-C with one allowed output per gap, search all occurrences of A+G+B with G of width 2–16. If the source has x characters before the markers and y after, the interval needs a prefix of width x–8x and, in the main test, a suffix of width y–8y for the **same** observed (x,y). This is F; P ignores the tail. Each compatible interval counts at most once per G.

Let F(G) be the largest cardinality of a line-disjoint subfamily, using earliest finish. For the i most frequent source gaps, the target uses at most i outputs, so their supports cannot exceed S_i, the sum of the i largest capacities. To account in part for different outputs competing for lines, process equal capacities t in descending order. For their multiplicity b let u be the maximum number of line-disjoint intervals over the union of outputs of capacity at least t. Starting at zero, update all i from the previous vector:

    L'_i = min(u, max_{0 ≤ j ≤ min(i,b)} (L_{i−j} + j t)).

For any choice of at most i outputs and j members of the current batch, both arguments of min are valid upper bounds. Reject if any top-i source total exceeds L_i plus exemptions. In V, using the prefix alone leaves 283/284/283 pairs; adding the tail leaves 242/244/242 instead. Requiring literally common pairs gives 276 and 237 respectively.

## B. Reuse each component

For each g retain only its own source positions (x,y). Upper-bound support for assigning g to G by h_g(G), the smaller of (i) its line-disjoint interval count and (ii) the number of source entries of that gap with at least one compatible interval. Repeated identical profiles count separately. Give each g one free occurrence even when no interval exists. For each admissible split G=P+S with both lengths 1–8, assign bonus M_g(P,S)=max(0,h_g(G)−1). Zero bonuses need not be stored.

For g=(i,j) form the bipartite graph on the five first and four second characters. Try independent edge maxima (Z), sharing each left spelling P_i (L), each right spelling S_j (R), and the minimum of bounds with all vertices on one side and one on the other sharing their required spellings (H). In each version Z, L, R and H leave exactly the same *set* of pairs; we do not assert their bounds coincide. In U, A with both ends leaves 607/275/281 pairs and B leaves 607/266/272 (264 shared).

## C. Enforce both sides simultaneously

For the V/H survivors only, test whether **any** assignment of all nine vertices reaches 196 under this sharper upper bound:

    16 + Σ_G min(F(G)−1, Σ_{g: P_i+S_j=G} M_g(P_i,S_j)).

Only G with a positive bonus somewhere need enter. Source gaps can have the same output even via different splits. If their realized counts are q_g, the surplus beyond one per gap, Σ max(0,q_g−1), is at most Σ q_g−1 whenever any are used, hence at most F(G)−1. This proves the cap. Taking all spellings that occur in positive splits plus an abstract zero choice for each vertex suffices. The bound still ignores overlap between *different* G, exact item-to-interval matching, fit to the rest of the source and consistency with the other markers.

The reference search charges shared capacities as both endpoints become fixed. For each unfixed endpoint and value, sum the maxima of its open edges at the remaining capacity. This allows multiple competing edges to spend the same residual more than once, hence gives an upper bound. On one side the losses relative to the individual edge maxima can be added because each such edge has only one endpoint on that side. Use the larger of the two side losses, not the sum. A successful assignment is checked afresh against the source counts. Exhaustive rejections must account for the whole product of original domains. Status 2 is unresolved (up to 200,000 inner states per pair and 1,000,000 per version), never a negative result.


| Version | Input from C105-C | After A (F, L) | After B (H) | Rejected in C | Not excluded by C | Unresolved in C |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 337 | 242 | 230 | 98 | 132 | 0 |
| IT | 342 | 244 | 233 | 105 | 128 | 0 |
| RF | 336 | 242 | 233 | 99 | 134 | 0 |
| Shared marker pair | 327 | 237 | 228 | — | 128 | — |

The common count uses identical A and B strings, not necessarily the same internal spellings or positions. No simultaneous assignment of the nine spellings *across* versions is required. The three transcriptions are not independent samples. The narrowing from 327 to 128 is descriptive, with follow-up filters chosen after inspecting the previous results. It is not a significance test.

## Reproduction

Run from this directory using Python 3.12 with lxml 6.1.1 and assertions enabled. Provide a lawfully obtained local HTML file of the fixed revision and a directory containing ZL3b-n.txt, IT2a-n.txt, RF1b-er.txt. No networking or corpus writing.

```bash
set -eo pipefail
sha256sum -c SHA256SUMS
python3 -I -B intervals.py "$WS_HTML" "$IVTFF_DIR" | cmp - expected.jsonl
```

The six lines are A, B and C preflight and result in that order (key-sorted compact ASCII JSON + LF). Each preflight binds the previous input digest, the two-character profiles or source counts, and their shape. A result reports candidate count, interval-statistics digest and two verdicts (S,L) per tag/condition. B reports the same for Z,L,R,H. A verdict is [smallest excess deficit, ties, survivors, distinct A and B counts, maximum combined width, survivor digest]. Both also report cross-version counts and digests. C contains a common result and an implementation-specific audit. Its common per-version array is [pair count, resources digest, status digest, counts for 0/1/2, accepted digest, not-rejected digest]. The last common array contains the corresponding two intersections. The audit lists visited inner nodes, largest per-pair visit count and digest of product-size and coverage counts.

Both implementations separately froze inputs, verified the previous stages and agreed on the common aggregate records and digests, including all C decisions and cross-version intersections. The search paths and their logs are separate. Small exhaustive checks cover interval endpoints, duplicate profiles, overlaps, independent vs shared assignments, split collisions, missing values and the unresolved return. The bundled command combines the locked stages and emits only aggregate counts and digests.
