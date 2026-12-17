# C144-J | Can the earlier eight markers be connected to the later fifteen?

**Yes, conditionally. Exactly one of 6,435 choices allows a minimum-edit alignment across the two letter strings. All eight chosen markers retain exactly the same spellings.** This reconstructs a reproducible way to relate two *public displays*. It neither establishes the intended alignment nor demonstrates that any marker represents a word or a character.

[August #801](https://www.voynich.ninja/thread-4746-post-90141.html) gives the earlier marker placement. [September #834](https://voynich.ninja/thread-4746-page-84.html) brackets fifteen candidates. [C143](../c143-tables/) found a full edit distance of 21 between the 371- and 361-letter texts, so the comparison by **unchanged offsets** is still inapplicable. We now permit unit-cost insertions, deletions and substitutions and require both ends of each of the eight marker spans to align. We use the 72-slot nominal Han reading from C143; no lettering or coordinates are supplied.

| Admissibility | Choices | Minimum edits | Choices attaining 21 |
|---|---:|---:|---:|
| Every ordered eight | 6,435 | 21 | 1 |
| Eight spellings equal their earlier counterparts | 2 | 21 | 1 |
| Exactly four canonical forms in the later display | 1,050 | 21 | 1 |
| Both restrictions | 2 | 21 | 1 |

The same choice wins all four tests. **No spelling or gap score is needed to break a tie.** The 21 edits can all be confined to unmarked gaps, including exterior gaps. This concerns the number of possible selections, not the number of optimal edit paths. The second kind of August marker is treated as ordinary gap text in this test.

As a separate diagnostic, compare the nine gap lengths with five times the nominal Han gap lengths. The earlier placement gives squared/absolute/max costs of **158/30/7**; the recovered later choice gives **106/20/7**. All three later values attain the unrestricted minima in [C126](../c126-selection/). These are different renderings of an already discussed example. The optimization has not predicted the reading of a new paragraph, and the improvement could be due to revisions or selection.

## Verification

Each forced route has nine unmarked blocks and eight marker blocks. The minimum through those boundaries equals the sum of the 17 block minima: every admissible route splits there and the minimizing routes concatenate. The unrestricted distance is a lower bound. We checked the block calculation against a separate edit grid obliged to visit each checkpoint for 1,536 short synthetic cases. An independently implemented comparison reproduces the full seven-column digest and all summary cells. Protocol 61ea73ae630a0ca3ce67020c5f1b662c3bfade4175c076a9b3123582aa111a9d, comparison SHA 582cbe48c25564b307097dfa75900647c068c103c7a5045361565b47ae9f9bd2.

From this directory, Node 20+, requiring the pinned C143 files:

    node connect.cjs --toys
    node connect.cjs --aggregates
    node connect.cjs AUGUST.txt SEPTEMBER.txt

Use only your own permitted inputs in the format of C143. The last path rechecks both earlier commitments and then tests all choices. No downloads, raw data files, individual scores, alignments or text outputs. Primary calculation used in-memory inputs in V8; synthetic and aggregate routines also passed under Node with in-memory sibling and file inputs, not a fresh disk-based source replay.

The first line of expected.jsonl commits the C143 input and result bytes. The second records the SHA-256 of all ordered rows [gap distance G, marker distance B, exact markers I, canonical markers D, S, L, M], then original summary [unrestricted distance, canonical count, S, L, M]. The four aggregate rows in the table's order are [count, minimum G+B, minimum multiplicity, multiplicity at 21, highest I at 21, min/max of B/I/D/S/L/M at the minimum, three rank diagnostics]. For each norm those diagnostics count minimizing choices also attaining the unrestricted best, then unrestricted choices strictly better than the lower/upper normative endpoints for the minimizing set.
