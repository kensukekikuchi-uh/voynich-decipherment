# C36 | Arbitrary positive-length letter substitutions, both conversion directions

**Neither direction admits an exact 256-unit source window against the fixed Macer text.** This is a deterministic exclusion for a single ordered digital text and these boundaries. It is not a language test.

## Statement

Each input symbol has one fixed nonempty finite output string within a given window. No width cap, injectivity, prefix condition, segment boundary correspondence or unique decoding is assumed. Even the table and the output position may be freely chosen for each window. The concatenated output must match an uninterrupted substring in a single target segment. Each of three transcriptions (ZL, IT, RF-er), two tokenizations (R, G), and the two orders of the Latin letters within each chapter is checked separately. These are overlapping searches of one manuscript.

* U: source is 256 consecutive Latin letters in one chapter. Target is an MS run, without spaces.
* D: source is 256 MS units in one run. Target is a substring of one Latin chapter.

The digital Macer input has 77 chapters (74 of length at least 256), 81,707 normalized letters and 62,319 eligible starts in either order. The title is not included. The corresponding source and target counts for MS are:

|MS transcription|R runs ≥256|R starts|G runs ≥256|G starts|
|:--|--:|--:|--:|--:|
|ZL3b-n|27|1,585|16|896|
|IT2a-n|190|103,072|172|87,408|
|RF1b-er|236|48,290|202|37,428|

The punctuation and uncertainty rules matter. In each numeric folio's P0 text, diagram gap tags become dots, other inline tags are removed and dot or whitespace separates groups. A group not matching lowercase ASCII letters breaks the run, as do a change of face and a non-P0 record. Consecutive P0 lines may join. R uses individual ASCII letters. G greedily groups ckh, cth, cph, cfh, ch and sh **within each original clean word** before joining words. Macer body text ends before the digital-edition note, with lowercasing, NFD, combining-mark removal, v to u, j to i and concatenated ASCII letter runs. The negative result for each direction also excludes longer inputs under the same conditions: restrict a hypothetical encoding to its first 256 source units.

## Why the search covers every width

Within a source segment group adjacent starts into batches of at most 64. All windows in the batch have a common core of 193 to 256 source units. If any one window has a solution then any contiguous piece of this core must also fit, including pieces chosen for their repeated symbols. For an input symbol with l earlier and r later occurrences in the core, its nonempty image at the chosen position requires at least l occurrences of that identical string to the left and r to the right in the target segment. Allowing overlaps here only relaxes the necessary condition.

The replay searches such pieces from an internal start, growing a contiguous interval to the left or right. Packed bitsets represent possible target placements. At first use enumerate every feasible width, bounded by the repeated-substring condition; on reuse force the same width and the same substring by a positional equality mask. The order heuristic changes search cost only. Segment separators prevent crossing between targets. If every placement for one necessary piece fails, no full window in that batch can fit. A surviving necessary condition would be reported as **unresolved**, not a solution or exclusion. None remains.

|Direction|Batch × target segment pairs|Equivalent source start × segment pairs|Fits|Unresolved|
|:--|--:|--:|--:|--:|
|U|1,702,860|105,069,834|0|0|
|D|709,956|41,244,492|0|0|

Counts include both orientations of the Latin chapter. They are not trial counts for a probability. Separate implementations matched all 24 ordered status hashes. The initial independent U pass left 14 IT batches unresolved (896 start–segment pairs); only a second check on those 14, using non-overlapping repeated fragments, closed them. The primary result was not substituted for those checks. The independent D pass used a different filtering order and, in some cases, full extension. After a runtime interruption it reproduced both of its earlier manifests from hash-matched public inputs.

## Offline replay

Python 3.12, NumPy 2.3; no network or manuscript content is embedded. Supply the same external input tree containing ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt, and the [Macer JSON](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). The script checks file hashes, normalized input digests, exact start coverage, tiny problems and planted cases. Run in this folder with assertions enabled.

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" "$MACER_JSON" | cmp proof.jsonl -
```

The first twelve records use [edition, units, Latin order, result] and the next twelve use ["D", Latin order, edition+units, result]. Results report batch pairs, unresolved count, ordered status hash, unresolved list, search work and the search-depth histogram. The signature hashes one compact ASCII JSON array plus LF per [source segment ID, first start, last start, target segment ID, status]. Zero is a proved exclusion; the replay does not treat survivors as positives. No raw source text, images or substitution tables are included.

This leaves errors, nulls, variable choices for the same symbol, different source texts, transpositions, segmentation changes and short stretches untested.
