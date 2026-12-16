# C99-A/B | How much of one Latin passage could use a single table?

**The exact maximum is 22 distinct recurring pure manuscript forms.** No eligible stretch with 23 or more admits such a reading against any of the five fixed books in either direction. If every slot must be pure, the maximum is 21, attained in IT reverse. Neither maximum counts words, lines, or translated meanings.

| Version / Latin order | A upper bound | B exact | Starts at B maximum, feasible / screened | Distinct minimal intervals with a solution | All-pure starts | Latin tuples for the repeated forms, canonical witnesses |
|---|---:|---:|---:|---:|---:|---:|
| ZL forward | 31 | 22 | 10 / 155 | 4 | 0 | 6–7 |
| ZL reverse | 24 | 22 | 4 / 69 | 1 | 0 | 5–6 |
| IT forward | 24 | 20 | 17 / 255 | 4 | 17 | 4–7 |
| IT reverse | 22 | 21 | 3 / 35 | 1 | 3 | 7 |
| RF forward | 27 | 21 | 9 / 249 | 2 | 0 | 6 |
| RF reverse | 23 | 21 | 20 / 383 | 5 | 0 | 4–7 |

Each table entry is a tuple of one or two adjacent words in the Latin Avicenna reference. Equal pure manuscript forms always have identical tuples, **different forms may have identical tuples**. Each impure slot consumes one or two words independently. No insertions, omissions, substitutions, crossing a book end or leaving a single P0 block. Manuscript order is fixed. Reverse means reverse the order of all words in each book before matching. A repeated type must occur at least twice within the stretch. The last column describes only the lexicographically least legal width sequence at each successful start, not extrema over all solutions. Starts count (interval, book, start) triples, not independent observations. All three transcriptions describe the same manuscript.

## Why the maximum is certified

A solution for a long stretch restricts to a solution of every subinterval. If it contains at least k distinct repeated pure types, shrink to an inclusion-minimal interval with that property. Removing either end individually loses the property, so exactly k types repeat there. Enumerating these minimal intervals therefore suffices for a negative result. Conversely, a single legal witness at k is enough for a lower bound.

**A.** Use the complete C27-W stream of successful starts for the inner thresholds 11 and 16. Its stored representative widths never constrain a larger solution. For a given outer interval and book, every contained inner interval must have a successful start in that book. If two successive inner left endpoints differ by d slots, their starts must differ by d to 2d words inclusive. Equal left endpoints require the very same start. Reserve at least one word per remaining slot at both ends. Checking all these discrete constraints is a necessary filter only. Beginning at k = 16, include the first k with no surviving interval. This gives 67 rows.

**B.** Project those constraints backwards to enumerate every possible start of the outer interval, adding a virtual left endpoint. Reject only where the necessary path is impossible. This yields 55 nontrivial threshold rows above 16. From each branch's upper bound descend until the first positive threshold, checking every candidate start at that threshold as well. The 30 threshold rows actually examined cover 2,470 starts, of which 63 fit.

An exact search represents each repeated type by its tuple, testing both widths at its first occurrence. Later copies must use that same tuple. Runs of g singletons or impure slots can consume any number from g to 2g. A fixed distance into the next repeated position needs only its lexicographically first singleton width sequence, as no value assigned there can be checked again. Distance and position masks use necessary conditions, not extra assumptions. For every positive start the chosen full path is read back against the original book. The search for all thresholds above each attained maximum is exhaustive and has no expiry-as-negative rule. A separate implementation agreed on all common rows and digests, including every start classification and all four output-count endpoints. This is independent code, not independent manuscript evidence.

The result presupposes the previous C27-W computation and its frozen segmentation and normalization. C27-H instead asks whether one local representative can be carried outside its window; its permissive error checks are not used here. Other reference works, widths, manuscript divisions, tokenizations and linguistic hypotheses are not ruled out.

## Reproduction without network access

Use Python 3.12, standard library, assertions enabled, from this folder. INPUTS is a private directory with the three authorized unmodified transcription files ZL3b-n.txt, IT2a-n.txt and RF1b-er.txt together at its root ([pinned source tree](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw)), plus alcorpus_0.4.0.zip ([Zenodo](https://zenodo.org/records/21065898)). W_GZIP points to the C27-W positive-stream gzip reconstructed under that experiment's W-SPEC.md (specification SHA-256 3cbf5422ba9d5ac359c41d0999b5d358f554709902b2660c7b78a0918d1763bd). This large position-level stream and the original sources are not distributed here. The program does not regenerate the C27-W full scan. It requires its exact uncompressed stream: 43,119,146 bytes, 301,041 rows, SHA-256 db1c0b9629d84b9362a5b673a47f7538b8131a56160a1f9848955569b1e3b6af. Compression headers need not coincide.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B max99.py "$INPUTS" "$W_GZIP" | cmp - expected.jsonl
```

Four sorted compact ASCII JSON lines: (1) A input signatures, (2) A table, (3) B inputs and projected starts, (4) B exact results. A rows are [k, minimal intervals, all inner windows nonempty, common book, passing path, passing interval-book pairs, row digest]. B input rows are [k, passing intervals, passing pairs, possible starts, digest]. B output entries are [maximum, descending rows]. Each row is [k, candidate starts, successful starts, successful intervals, successful interval-book pairs, all-pure successful starts, min and max distinct pure outputs, min and max distinct repeated outputs, checked rows digest].

The local wrapper joins both stages and substitutes fixed digests for interactive receipt checks. Its syntax, serialization, toy enumeration (including 400 reference cases and 312,160 candidate-path checks), threshold continuity, counts and endpoints were separately verified from staged results. It has not been rerun end-to-end on local originals. No lexical data, mappings, representative paths or individual scores are supplied.

SHA-256: A protocol, A entry and result manifests, independent A comparison; B protocol, B entry and result manifests, independent B comparison.
```
e9c071f64701e70c3aebf548d4c62fb8aed843233ff567dcc60d36768060df49
64a747090fed80b975899b5e00a8f4a3595d0231a365815769106a919448d2c1
d345bb1cd679eeced353c86fd9fe553c0c45e6b738dc60aff13955437ed67762
51ff380266834bd53101e0b58906fd5bd038ab426f62cb06afd45f32c72bc18e
d4e271ca3c9195a930a608ec38b195e39cbae841d56757afea89dce55a682d28
e58b688a521e2463f7f604f82ec101cc286bd87c9226988221c15c69df46d2ed
77262c262b1b4a3136df678c3ac5b691b82920bbee11456d3833293de75de61a
006af991961113dabebc7c69f739801ea0536ede05df69185b3b1d1eaf482f4d
```
