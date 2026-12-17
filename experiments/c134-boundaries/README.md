# C134-B | What would it cost to make one unit per source character?

None of the three selected examples works with the transcribed word breaks intact. They **can** be split into the requested number of units while keeping 68–83.3% of the resulting units exactly on previously observed words. These are upper bounds enabled by a free choice of how each individual character is written. There is no requirement that it be written the same way twice.

| Case | Version | Observed words | Required units | Minimum cuts changed | Most intact | At least as good / phases |
|---|---|---:|---:|---:|---:|---:|
| Millet | ZL | 28 | 25 | 9 | 17 | 4/134 |
| Millet | IT | 29 | 25 | 10 | 17 | 4/134 |
| Millet | RF | 28 | 25 | 9 | 17 | 4/134 |
| Bee larvae | ZL, IT, RF each | 41 | 44 | 5 | 36 | 2/235 |
| Rooster | ZL | 72 | 72 | 14 | 57 | 1/360 |
| Rooster | IT | 71 | 72 | 9 | 60 | 1/361 |
| Rooster | RF | 73 | 72 | 13 | 58 | 1/360 |

An insertion or deletion costs one, a moved cut costs two. For example, 72 observed words for the 72-character rooster source still need seven cuts removed and seven added. A complete original word counts only when both endpoints *and the whole interior* are unchanged. The two optima are jointly attained at each reported placement.

## What was selected

Reuse [millet, post 854](https://www.voynich.ninja/thread-4746-post-91270.html), [bee larvae, post 1033](https://voynich.ninja/thread-4746-page-104.html) and [rooster, post 834](https://voynich.ninja/thread-4746-page-84.html). These are conspicuous previously fitted examples, not withheld evidence. Versions are three transcriptions of the **same** manuscript. See C127, C129 and C132 for source details, including which strings disagree. This does not assume that boundaries in the posts or original ink are identical to transcription breaks.

- Use C127 L0 windows and C132 word extraction. C splits on both dot and comma; D deletes commas. Row breaks are ordinary cuts, subject to the same cost. Millet F is the first C132 case only. Transform one word at a time as in C132 X and discard outputs of length zero. All other cases are untransformed. Keep exactly the published letter gaps and marker spans for F and C129's five-marker B or three-marker J analysis of the same bee-larva item.
- For R, retain the seven-row C127 target, choosing eight of fifteen markers to minimize the sum of squared differences of unmarked letter gaps from five times the source counts. Break no ties based on segmentation. In each version the minimum here is unique. The all-placements sensitivity has 2,686 / 2,976 / 2,686 feasible placements out of 6,435 in ZL / IT / RF. Only RF C increases intact words (58 to 59).
- A selected marker must be a complete unit. All other units are arbitrary nonempty strings. Set the new unit counts per intervening gap to the specified source counts. Insert missing marker boundaries and remove cuts inside markers. In a gap with m pieces and k required units, the minimum further change is |m−k| as long as the gap contains at least k letters. If m>k, at least one unit must be merged. When neither or only one exterior piece is partial, merging all excess pieces at that end preserves k−1 whole units. If both ends are partial, preserve at most max(0,k−2), attained by a single end merge. For k=m only the pieces that are already whole can count. For m<k, first split partial pieces and then the longest whole pieces: each whole piece split costs one intact unit regardless of the number of new cuts used in it. Thus minimum changes and maximum intact count can be achieved together. The program also checks constructive witnesses.
- The controls shift the entire set of original interior cuts by one common offset modulo the number of interior letter slots. Keep the ends fixed. At each phase maximize intact units and break ties by the least edits. Including zero shift, all nine C comparisons retain at least half their required units and rank in the best 5% with ties. **The phase comparison is not a p-value or a language test**: it moves cuts on the selected markers too. Fitting common marker strings can already favor the unshifted cuts. J with three markers needs only 3 changes in C; its less restrictive result does not replace B.

## Offline reproduction

Use the checked sibling C132, C127, C126 and C102 directories and the three local files selected by C127. No download or write occurs.

```sh
sha256sum -c SHA256SUMS
python -B boundaries.py --toys
python -B boundaries.py --aggregates
python -B boundaries.py IVTFF_DIR
```

The two exact JSON lines carry the pre-score position summaries, then scores. Keys concatenate version, F/B/J/R and C/D. The first values are width count and digest. Each second-line width row gives length, observed words, required units, the digest of (squared error, edits, intact), summaries for minimum-error and all placements, and the phase result. Each summary gives total, feasible, minimum edits and tie count, maximum intact and tie count, joint ties, and minimum edits at maximum intact. Phase fields are digest, count, strictly better, equal, at least as many intact, and no more edits. Digests use compact sorted ASCII JSON plus one LF; direct strings use UTF-8 without LF. No raw passages or fitted cuts are included.

Specification SHA-256 a76f7b152da717241894b50232c64c8800c7f85dc0be8998316a17c9aee42aaa. Independent comparison cd7ae6be075c193681e7fb68d770cc2197f31ea0cc5a8592f53f9005a6d9f408. The two complete ledgers matched byte for byte. Independent short enumeration checked 30,718 gaps and 512 layouts; this program checks 95,724 short cases plus a separate impossible layout.
