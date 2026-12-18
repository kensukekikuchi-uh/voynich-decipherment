# C290-T / C291-A: how much ordinary f75r text can the published 14 units spell?

On one biological page, the earlier fourteen-unit writing inventory can divide **45 of 143** admitted word occurrences in historical record H and **35 of 126** in C. This is a spelling test: not one of these counts establishes a pronunciation or meaning. H and C are two historical renderings of the same page, not two independent manuscripts or the three modern transcriptions used for C266.

## Design and denominators

The units are the fourteen printed writing units independently checked for C266 in [Bax's 2014 paper](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf). No sound values, botanical identifications or corrected table layout are used. Unlike the earlier page-opening experiment, this study uses only ordinary P text on the [legacy f75r biological page](https://voynich.nu/q13/f075r_tr.txt). The input and the unit inventory predate this test. This was not an unknown page drawn randomly from the manuscript. The two historical records need not use the same transcription decisions as the modern records. We compare literal ASCII spellings, not original ink shapes.

Before scoring, we fixed the following admission rule. Keep the first physical line of each H or C numbered P record; never join two lines. A word must consist of lowercase ASCII letters bounded by literal dots **on both sides** of that physical line. A complete brace comment is replaced by a nonword sentinel, not deleted; dots in comments cannot make boundaries. An unbalanced comment excludes the row from scoring. There are 46 records per witness, none with unbalanced braces. The first and last fragments and any uncertain word are not evidence of absence. This is a sample of internal words, not a page-complete transcription.

Each admitted string is tested for division with no skipped characters into the fixed inventory and tested again after reversing its letters. Reversal is a direction comparison, not an exchangeable random null or a test for the manuscript's reading direction. Overlaps are explicit below; no reverse-only strings were found in these samples.

| Record and denominator | Both | Forward only | Reverse only | Neither |
| --- | ---: | ---: | ---: | ---: |
| H, 143 occurrences | 17 | 28 | 0 | 98 |
| H, 74 distinct forms | 10 | 9 | 0 | 55 |
| C, 126 occurrences | 15 | 20 | 0 | 91 |
| C, 72 distinct forms | 8 | 9 | 0 | 55 |
| H, 109 occurrences of four or more letters | 6 | 25 | 0 | 78 |
| C, 100 occurrences of four or more letters | 6 | 19 | 0 | 75 |

## Why the direction difference does not identify a sound

The inventory has ten one-letter units plus `ee`, `in`, `iin`, and `sh`. Exact coverage has an equivalent local description. Aside from the ten single letters, only `h` and `i` can occur. Every `h` must immediately follow an `s`; every maximal run of `i` must have length one or two and be immediately followed by `n`. The required groups do not overlap. Every other non-`e` character is therefore forced to be a singleton. These conditions are necessary, since the inventory has no other way to cover `h` or `i`, and sufficient, since the forced groups and the remaining singleton units tile the word.

For an admissible word, the only remaining choice is division of each maximal run of `e` into singles and doubles. A run of length r has F(r+1) divisions, with F(1) = F(2) = 1; independent runs multiply. No letter-to-sound relation enters this result. For all words in the admitted sample, exact dynamic programming and this closed form give the same count. In H, **35/45** covered occurrences have one division and **10/45** have two; in C the corresponding counts are **27/35** and **8/35**. No covered example here has more than two. Meanings remain unscored even for uniquely divisible words.

## Offline reproduction

From this directory, with Bash, Node.js 18+ and sha256sum, pass the single historical f75r file linked above, not a whole-manuscript file:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" | diff - expected.jsonl
```

The wrapper pins a canonical SHA-256 digest of the 92 numbered record-opening lines (including unadmitted material, with outer padding on payloads trimmed) and the frozen 33-byte inventory. The JSON coverage arrays are [both directions accepted, forward only, reverse only, neither]; segmentation arrays are [covered, one division, more than one, maximum number of divisions]. `occ` counts occurrences, `types` distinct strings within witness and length class. The canonical source consists of 385 indexed physical lines; the wrapper was exercised through in-memory filesystem/hash/stdout adapters, not a shell process. No manuscript strings or image data are included.
