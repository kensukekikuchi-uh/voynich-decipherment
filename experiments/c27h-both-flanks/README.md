# C27-H | Do in-window readings transfer to both neighboring flanks?

**Some placements survive a best-case fit, none are guaranteed.** Fix one trained dictionary for each of the 301,041 successful starts from C27-W. At the primary radius of 32 manuscript slots per side, 2,782 pass if unseen widths can be chosen after seeing the reference. Zero pass for every admissible width choice. No rule for predicting unknown widths was learned.

| Radius on each side | Both sides available | ≥1 correct on each, favorable | Also ≥6 correct total | Also ≤2 errors total | All tests, unfavorable |
|---|---:|---:|---:|---:|---:|
| 16 | 244,873 | 165,392 | 11,719 | 1,441 | 0 |
| **32** | **167,088** | **160,775** | **106,138** | **2,782** | **0** |
| 64 | 94,347 | 94,024 | 92,634 | 376 | 0 |

The 32-slot survivors cover just 137 distinct (transcription, recurrence cutoff, core rank) combinations, not 2,782 independent samples. All are in A (Avicenna); M (Macer) had no C27-W successes to test. Of the 2,782, **2,727 use K=11** and only 55 use K=16. Those 55 are all ZL and none have a fully pure core. For K=11, favorable forward/reverse counts are ZL 681/614, IT 582/497, RF 176/177. The three transcriptions describe the same manuscript. For all radii even the worst-case cumulative ≥6 criterion was never reached. This is neither proof of a reading nor a blanket rejection of other dictionaries.

## What was fixed

The in-window representative is the lexicographically first feasible sequence of widths. Every pure type in that core, including every singleton, keeps its exact ordered Latin tuple (one or two words) on both flanks. A wrong tuple is one error, still consuming its original width. Untrained and impure slots are unscored and independently consume one or two words, even when the same untrained type recurs. Starting at the core boundary, dynamic programming finds the minimum and maximum errors over all legal choices of those widths. There is no crossing of a manuscript block or source unit. On the left the source cursor moves backwards but each tuple is compared in the reference's own orientation.

Each auxiliary count uses the first minimum-error width sequence on each flank. Among the 2,782 primary favorable passes, all have at least three correctly matched types and a correct training-repeat match, 1,972 have at least one correct two-word tuple, 1,083 have fully pure cores, and 2,408 have a two-word recurrent type in the core. These counts overlap. The final count of 137 core combinations uses the in-memory position evidence, not the number of distinct alphabets or passages.

## Reproduce from private inputs

[Transcriptions, pinned revision](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw); [M, Macer digital JSON snapshot](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json); [A, AlCorpus 0.4.0](https://zenodo.org/records/21065898). Use only authorized unmodified copies, not a similarly named alternate edition.

See `C27-OFFLINE.md` for normalization, positions, complete C27-W positive stream construction, the H algorithm and byte contracts. In addition to the original five inputs in one directory, this verifier requires a previously reconstructed complete positive C27-W JSONL stream (raw or gzipped). It is **not** a scan of C27-W negatives. Supply private copies only; the stream, vocabulary, dictionary, widths and individual placements are not distributed here. No network.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B verify_h.py "$INPUTS" "$W_POSITIVES" | cmp - expected.json
```

Python 3.12, standard library, assertions enabled. The uncompressed W stream has 43,119,146 bytes, SHA-256 db1c0b9629d84b9362a5b673a47f7538b8131a56160a1f9848955569b1e3b6af. The verifier checks the archive, reads only the positive start keys for reconstruction, and re-derives each canonical width. It checks every complete W row and all 24 branch digests before scoring H. The expected JSON gives branch digests and the total H digest 125031f58a614b2b096026479060a77f293bc2bec399e2827d46380bfdb25aa2. For each radius, min/max are the four cumulative criteria above. Missing arrays count left and right shortages, then the summed left and right deficit; Latin shortages require sufficient manuscript extent. The five min_pass_details entries follow the auxiliary counts above in order.

The recovered first calculation's aggregate manifest SHA-256 is 4fb7b1ed3313a8bed7eec2579a3a678ebf5f7e2c6b08d5669425768c18751414. The separate reconstruction matched all H branch and combined digests, all 24 branch pass counts at every stage, both extremes and all three distances, and 15 directly shared diagnostic fields. Additional first-calculation diagnostics were not independently reproduced. Cross-check report SHA-256: 65ca5e6dd9c4948f9b85fefb0a40e2f008b56ab7c5a964de63c725005203ff6c.

The offline wrapper preserves the independent W and H solvers, replacing source acquisition and removing progress reports. Its syntax, aggregate output digest and synthetic tests were checked, including 27,036 side cases. This is not a claim of a third complete run. Registered H specification SHA-256: c4cf4072208cf14046ec00786f99825dc503e6a0498222ea3ffee9a5d8560a78.
