# C267-P/C268-X: after setting aside Bax's main examples

**On 90 herbal faces where all three transcriptions have an admissible opening word, only four faces have an opening word that can be fully segmented using the published written units in every edition.** For those four faces, the three editions agree on the spelling and there is just one division into the units. None of this establishes a sound, language, plant identification or translation.

## The exclusion rule came before the new scores

A reader who had not seen the page-coverage results identified seven plant faces (f16r, f41v, f2r, f3v, f29v, f31r and f27r), a star illustration (f68r, with no subpanel specified) and two associated faces (f15v and f116v) in [Stephen Bax's original 2014 paper](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf), printed pp. 14–20, 22–26, 31–33, 37–38, 41–49. We froze a rule excluding every listed face, including all of its numbered subpanels, before computing these new counts. We already knew C266's totals without these exclusions. The principal examples are not all page-opening words: one is at a later paragraph, another in a margin and another in a star diagram. This is not an exhaustive list of every image consulted by the author, or a prospectively held-out manuscript.

We used exactly the C266 first-word definition and the same 14 written units. Eight of 129 herbal faces per edition met the exclusion rule. Of the 121 that remained, one had no suitable first P0 locus. An impure opening word was excluded, never replaced by a later word.

| Edition | Eligible opening words | Zero divisions | One division | Multiple divisions |
|---|---:|---:|---:|---:|
| ZL | 91 | 86 | 4 | 1 |
| IT | 120 | 110 | 10 | 0 |
| RF | 118 | 109 | 8 | 1 |

Of the 90 faces eligible in all three editions, **84, 1, 1 and 4** had complete coverage in respectively zero, one, two and three editions. The four are four faces or panels, not necessarily four different word types or four independent leaves.

An exploratory check **after seeing the four face IDs** grouped them by folio number rather than panel. The four correspond to three folio numbers. One positive face is the opposite side of a folio already used among the author's examples. Removing it leaves three panels under only two other folio numbers. This is a dependence warning, not a newly validated holdout. The opposite side or a different panel should not silently count as an independent leaf. No images or label readings were used in this calculation.

## Offline verification

Use the inventory and fixed source input files specified in [C266](../c266-partial-inventory/README.md). This program checks the same sorted inventory digest, file lengths and SHA-256 digests, and enforces input order. With Node.js 18+, Bash, and sha256sum, from this directory:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$UNITS" "$DIR/ZL3b-n.txt" "$DIR/IT2a-n.txt" "$DIR/RF1b-er.txt" | diff - expected.jsonl
```

The three version arrays are in ZL/IT/RF order; their histograms count 0, 1 and multiple segmentations. The cross-edition histogram counts 0, 1, 2 and 3 positive editions. The spell, single and both fields count three-way positive faces satisfying equality of spelling, uniqueness of division, and both. Primary results matched a separately authored implementation when both were run on the already-held and byte-verified inputs by the same person. That implementation chose the least numeric P0 locus, while this one uses source order: checking all 128 herbal faces with a numeric P0 locus per edition found no difference in which locus was chosen. The additional folio-number sensitivity is exploratory and comes from the primary replay only. The distributed wrapper matched expected output using in-memory file/hash/stdout adapters, not a launched shell pipeline. No manuscript words, raw transcripts or reading tables are included.
