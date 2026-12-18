# C334–C337: does changing boundaries repair the published example without changing letters?

**A boundary-only repair fails in eight of the fifteen unresolved-letter scenarios even after every boundary is removed.** In the other seven, exact consistency can be forced by erasing at least three or six of the nine boundaries in both sequences. Moving just one corresponding boundary by one character repairs none. This is about the structural fit of a selected printed example under generous assumptions, not the words or grammar of a historical language.

## The same example and the same unknown slot

We use the ten source and ten output groups from [Hauer & Kondrak (2016), §5.4, printed p.84](https://aclanthology.org/Q16-1006.pdf#page=10), before the subsequent spelling corrections. The PDF text layer presents one ambiguous slot as ASCII `N`. Fifteen cases substitute each observed Hebrew letter or one otherwise unused class. C329 found one or two needed character changes under a global injective symbol mapping, with the word boundaries fixed in the single compatible reversed word order. This supplement preserves the same 36 existing characters per side and does not infer the unresolved letter.

## What do pooled letter counts alone allow? (C334-B)

Throw away every boundary, within-word order and adjacency. The largest number of letters that can be retained under injective relabeling is the sum of the smaller source/target frequencies when both frequency lists are sorted descending and the shorter list is zero-padded. For two larger/smaller frequencies on the two sides, swapping a crossed assignment to larger-with-larger cannot reduce the sum: the gain is the overlap of their frequency intervals. Repeating removes all crossings and proves optimality. This bound applies to **any** same-letter segmentation or ordering under that injective model.

| Minimum replacements ignoring boundaries | Minimum = 1 with fixed reversed word order | Minimum = 2 with fixed reversed word order |
| --- | ---: | ---: |
| 0 | 5 | 2 |
| 1 | 1 | 7 |

Only seven cases can retain all 36 letters even without a boundary; fourteen need at least one extra replacement when the published word divisions are fixed. This does not identify the actual slot or its spelling.

## Can one small boundary shift explain it? (C335-V)

In the equal-length reversed alignment, shift one existing interior boundary by one character without emptying either adjacent group, keeping the same word-pair alignment and moving the boundary at that same location and direction on both sides. Because free within-word order was already allowed, try any of the distinct donor characters, without changing its identity. Across fifteen scenarios there are 3,378 pairs of such choices, 1,576 in the seven pooled-frequency-compatible scenarios. **None** yields exact matching across all ten resulting groups. These are conditional editing opportunities within one excerpt, not that many passages.

## What if whole boundaries disappear? (C337-G)

Under a different operation, erase any common subset of the nine aligned boundaries. Within each resulting block allow arbitrary order but never change a character, shift a boundary or reorder the blocks. An exact fit exists precisely when the multiset of each character's vector of per-block occurrence counts is preserved. There are 512 possible common subsets. With zero boundaries remaining this criterion must agree with pooled frequencies above.

| Smallest number of boundaries erased | Possible unresolved-slot scenarios | Minimum masks per possible scenario |
| --- | ---: | ---: |
| 3 | 5 | 1 |
| 6 | 2 | 1 |
| Impossible even after erasing all 9 | 8 | Not applicable |

A unique minimal mask in a hypothetical scenario is not a unique spelling. It also need not be the same mask across scenarios. This operation creates longer artificial blocks and is not a reconstruction of real Hebrew word divisions.

The paper says that some spelling corrections precede a passable English rendering, but does not print the corrected Hebrew sequence, identify the affected characters, give an exact count, or specify the editing procedure. Its separate 72-word/241-character experiment lists five example output words but does not offer all aligned input/output words or the input positions of the cited examples. Neither passage provides a new location-fixed semantic evaluation in the published prose (C336-M).

## Offline reproduction

Prepare the same two PDF text-layer lines as C329, with source groups first and uncorrected Hebrew groups (including literal N) second, in the inspected extraction's presented order. The wrapper verifies both ordered word-bag digests and outputs only the aggregate records above. It was exercised using in-memory file/hash/stdout adapters; no manuscript, translations, raw words, keys or boundary masks are shipped.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$INPUT" | diff - expected.jsonl
```
