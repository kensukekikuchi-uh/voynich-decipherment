# C28 N/V | Can one shared spelling key recover unseen herbal headings?

**No held-out new heading was recovered by any optimal training table.** This tests a specific heading hypothesis, not Latin in general. It does not identify any illustrated plant.

## What was fixed

* Use the 128 faces tagged H under I in ZL. For each of ZL3b-n, IT2a-n and RF1b-er take the first P0 record only. Read at most three original slots; a non-pure slot is missing, never skipped over. For each condition count one vertex source per distinct pure spelling, identified by its first occurrence. In a take slot 1 wherever pure. In d/b/c take slots 1/2/3 respectively only when all three are pure. V tests a alone. Face order is immaterial except for recording representatives.
* Targets: name field only from the fixed Macer digital transcription, 77 chapters, 76 distinct normalized one-word names. Lowercase, NFD, omit combining marks, v to u, j to i, extract ASCII alphabetic runs. Identical normalized headings get one ID. No guessed species or variants added.
* A reads each transcription letter separately. G uses left-priority ckh, cth, cph, cfh, ch, sh, then single letters, within a word. N maps each unit to one Latin letter. V maps each unit consistently to one or two letters. Multiple units may share outputs. Preserve order and require exact concatenation. Fit separately by edition and unit policy.
* One vertex is a legal (source type, heading ID, widths) choice. Edges require distinct source types, distinct IDs and the same output string for every shared unit. Joint explanatory capacity equals the maximum clique size: pairwise consistency defines the union map, and any simultaneous solution defines a clique. Search is exact with coloring bounds, not greedy. Count every tied vertex set, not arbitrary completions on unused units. The synthetic cases include brute force, repeated units, width choices, ties, abstention and positive transfer.
* Train on a with odd B (sheet index) within the quire, freeze all optimal tables, then apply them unchanged to previously unseen types on even sheets. A missing unit means abstention. For each table lo/hi summarize (fully mapped held types, types producing already-used IDs, types producing new IDs, distinct new IDs). Separately solve the pooled faces; these are not additional held examples.

## Counts

|Edition|Pooled a types|N max A/G|V max A/G|Held unseen a types|Optimal N tables A/G|Optimal V tables A/G|
|:--|--:|--:|--:|--:|--:|--:|
|ZL|95|4/4|5/7|41|23/1|4/3301|
|IT|121|4/4|6/8|55|52/56|22/25|
|RF-er|122|4/5|6/7|56|30/58|4/5614|

The 220 N and 8,970 V training optima are not independent evidence. Every optimum added **zero** new IDs. Reproducing an already used ID does not count. The predeclared follow-up required at least 8 pooled ZL IDs in a and, under every optimal training choice, at least 3 new held IDs in ZL and 1 in each other transcription. N also required d to exceed each of b and c by at least 2. Neither policy crossed the gate. The three editions represent one manuscript. With few constraints an arbitrary unused-symbol completion could change the result; this test explicitly disallows such additions. Other vocabularies, positions and encoding families remain open.

## Reproduction

Run in this directory with Python 3.12 (standard library, one CPU, no network calls). Supply an external input root with ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt, and an external copy of [the fixed Macer JSON](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). Exact byte hashes are checked by replay.py. Allow time for the V clique search. No source files, individual spellings, decryption tables or manuscript images are bundled.

```sh
sha256sum -c SHA256SUMS
python3 -I -B replay.py "$INPUTS" "$MACER_JSON" | cmp results.json -
```

The replay was checked against the primary frozen numbers. In the JSON, k is maximum size, m the number of optimal vertex sets, e and v count edges and vertices, calls counts search work only. Independent implementations checked the candidate, optimum and held-out signatures. After a runtime interruption the second V implementation restarted from hash-matched public inputs; it compressed equal neighborhoods for bounding and enumerated ties on the original graph. The interrupted process is not a separate result.
