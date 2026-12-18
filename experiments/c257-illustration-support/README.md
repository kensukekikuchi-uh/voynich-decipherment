# C257-A/C258-G: can text-to-illustration tests separate the drawing type from who wrote where?

**For a strict matched comparison, two transcriptions have no admissible page pairs, and the third has only three pairs, all in the same quire.** No word-based classifier was fitted. A separate metadata-only design check found that just one of the 15 possible illustration-type contrasts remained connected after omitting any one quire. These are limits on a specific evaluation design, not evidence that the text has no subject matter.

## C257-A: match potentially confounding attributes before scoring words

Use the [pinned ZL, IT and RF editions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). Require numeric faces, optional numeric panel suffix, single uppercase quire Q and illustration code I, a single digit H for the hand, and Currier L equal to A or B. Currier labels are conventional manuscript categories, not known plaintext languages. Count pure lowercase P0 tokens in numeric loci, removing comment and paragraph tags, treating explicit internal breaks as separators and splitting on periods or whitespace. Require at least 20 words. The sample is 194 faces in every edition; the six observed I classes have 19 B, 2 C, 127 H, 16 P, 24 S and 6 T faces. These class letters are not the separate H hand field.

Form all unordered pairs of eligible faces with different I, identical Q, hand and Currier value, and word counts differing by a factor of at most 1.25. For a held-out quire test require at least two training faces for **each** of the two classes with the same hand and Currier value outside that quire. The two training faces need not be in different quires.

| Edition | Pairs matched before training condition | After | Distinct held faces | Distinct held quires |
|:---|---:|---:|---:|---:|
| ZL | 4 | 3 | 4 | 1 |
| IT | 0 | 0 | 0 | 0 |
| RF | 0 | 0 | 0 | 0 |

In ZL three pairs link H and P drawing codes in quire O. They share faces. The P-class training faces for this hand/Currier combination are confined to another single quire. The other ZL candidate, from quire M, lacks training support for both classes jointly. Strict transcription-based lengths can differ between editions. These counts are not counts of three independent tests in ZL or negative predictions in the other editions.

## C258-G: structural identifiability, not a rescued classifier

After seeing that support, ask a separate question without a length-pairing threshold: among the same eligible faces, which class contrasts could be separated from arbitrary differences between cells defined by (quire, hand, Currier)? For example, suppose a chosen scalar text feature on face f has expected value alpha[I(f)] + gamma[cell(f)], with no interaction. Make a bipartite graph, linking a class and a cell if the sample contains that combination.

Within a component, subtract means at a shared cell to recover the difference of two class effects, then telescope along paths. In contrast, adding a constant to all class effects in a component and subtracting it from that component's cell effects changes no fitted value. Thus a contrast across disconnected components is not estimable under this model. Connectivity says nothing about precision, accuracy, or causal attribution. If class-by-cell interactions are unrestricted the argument no longer identifies a single class effect.

All editions gave the same reported graph summaries: 21 cells, six classes, 26 occupied combinations, two connected components (B/C/H/P/T together; S alone). The design matrix rank for the occupied combinations is 21+6-2=25. Distinct class pairs directly sharing a cell and the quires where that occurs:

| Pair of I codes | Quire codes |
|---|---|
| B / T | M |
| C / T | N |
| H / P | O |
| H / T | A and H |

Dropping each individual quire in turn, H/T is the **only** pair whose two classes always remain present and connected by a path. This diagnostic uses no vocabulary other than lengths for the 20-word admission floor; it does not relax C257 to report a successful prediction. The three editions of this manuscript are not three independent manuscript samples.

## Replay

Node.js 18+, from this directory in Bash with DIR pointing to the three previously obtained inputs:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$DIR/$f"; done | diff - expected.jsonl
```

Output per edition: [edition, [eligible faces, pre-training pairs, post-training pairs, post-training faces, post-training quires], [cell count, type count, occupied count, components, direct-pair quire sets], robust class pairs]. Strings concatenate single-character codes in sorted order. The distributed replay was checked in memory with file/hash/stdout adapters, not by running the shell pipeline. It reads one hash-verified input and emits only aggregates, no words, per-face feature measurements or predictions.
