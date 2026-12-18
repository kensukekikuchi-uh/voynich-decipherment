# C1051–C1054: the exact ordinal-copy ceiling does not score a one-substitution variant

| Pinned readout | README.md SHA-256 | expected.jsonl SHA-256 |
| --- | --- | --- |
| `experiments/c239-line-structure/` | `01a76d6c7886bc83083bb936cc8bc7d0437b5617238aeea104d516b64e50a486` | `ca16f3ef3e06ddc174564302baa6e6f9d90bed28dfdeacb2966266a44d45bc4c` |
| `experiments/c507-marker-support-and-ordinal-contrast/` | `706584b755c21842e2521405e1d15ac3fb3ccb33595a5369da7175efa122bf9f` | `5a30591ce007cb4af33dd574fd083408a74d3a7e11747f74973cb016fc76bf09` |
| `experiments/c605-ordinal-exact-copy-ceiling/` | `47ca209c7d0055bcc416f3341bc3c71df1ef0827c1b7ef993f3988b0589f482a` | `3932231a875995f944d1f7d1fc8eab7522aa7c43acf89ffbffe254e0578d774e` |

The old eligible design compares an editorial lower word slot to available left-ordinal or right-ordinal candidates from preceding recorded rows at numbered gaps 1–3. The lower-slot key is face or panel registration, lower numeric locus and index in the lower line, separately for each edition and parity. At each fixed gap, the targets taken from the two ordinal sides differ in spelling, so at most one can match exactly. C605–C607 reports upper bounds for exact coverage. Its aggregates, and the relevant archived C239/C507 reports, do not score the minimum letter distance to the same candidates.

## C1051: do not extrapolate from exact to relaxed coverage

Consider the specific relaxation of one substitution, with no insertions, deletions, resegmentation or additional ordinal candidates. Two different same-length words can be close despite never sharing the whole spelling. In an artificial example, fix one three-letter lower word and give six distinct candidates the same first position and six other final characters. Giving all six the lower word's interior character produces six distance-one matches and zero exact; giving them a different interior character produces zero distance-one and still zero exact. Length, first-position agreement and the candidates' mutual inequality can all remain fixed. This is a logical example, not a reconstruction of any of the old margins. The old exact ceiling still applies to the exact-copy variant, not the relaxed version.

## C1052–C1053: pair counts and unique covered slots cease to be interchangeable

For same-length distinct candidate strings x and y over q characters, let d be their Hamming distance. A string within one substitution of both must agree wherever they already agree, and can treat only their mismatching positions differently. For d=1, the one differing position can be any of q characters, leaving q common accepted strings (q−2 different from both). For d=2, one differing position must take x's value, the other y's, giving two strings, neither exact. For d≥3 the two radius-one sets are disjoint by the triangle inequality. Distances to differently sized candidates are not part of this Hamming model. If the lower word equals one side, being strictly one substitution from the other is equivalent to the two candidates being one substitution apart.

Even at a fixed gap and with the same two candidates, both distance-one hits can concern one lower slot rather than two. The artificial replay constructs two equally sized lower-slot inventories with exactly one near hit on either side and zero exact hits, but different hit-slot counts. Over several gaps the repeated lower positions add another source of overlap. Pairwise overlap between acceptance sets does not imply a common word for three or more candidates: the three artificial strings aa, bb and cc have pairwise distance two, yet no string of length two lies within one substitution of all three.

## C1054: a minimal anonymous extra result, not a new data request

For each edition and old parity, count each existing admitted lower slot once, taking its minimum same-length Hamming distance to all and only the previously admitted candidates at that slot. Save the numbers in buckets 0, 1, and at least 2 or infinity. An unequal-length candidate has distance infinity in this specific model. If all eligible candidates have unequal length, the slot stays in the old denominator and goes in the last bucket. The first two buckets would give relaxed oracle coverage; their counts are not present now. Reporting near-hit pair counts alone would not suffice, even with exact counts known. The registered numbered gaps are not physical distances, and the calculation does not establish a word or manuscript reading.

`node replay.cjs | diff - expected.jsonl`

The replay uses only frozen anonymous exact upper bounds and synthetic strings. It does not read or run the older tools, a source word, any image or physical position.
