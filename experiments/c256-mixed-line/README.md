# C254-M/C256-Q: mixed writing is not a bilingual key

**The catalogue reports two words in the Voynich script in the final mixed line of f116v. It does not identify a particular known-language expression as their translation.** Both words separately recur in admitted running prose elsewhere in two pinned transcriptions. The adjacent pair, searched in either order, does not.

## What is, and is not, reported

In [quire 20, f116v](https://www.voynich.nu/q20/index.html) and the [writing survey](https://www.voynich.nu/writing.html), Rene Zandbergen describes writing in different scripts on the final leaf. The clearer-script material itself is difficult to interpret. Proposals about German, Latin, charms or recipes, and the marks between words, do not identify a shared expression written twice in two scripts. These two descriptions are by the same writer, not independent translations. This is a targeted reading of those sources, not proof that nobody has proposed an equivalence. We have not used an image to establish handwriting, a date, or how the items were added.

## Narrow corpus check

Admit f116v only when there is exactly one numerically indexed Lx locus, and its whole contents after removing comments and paragraph tags give exactly two lowercase ASCII words separated by dots or whitespace. ZL and RF meet the condition and record the same two words in the same order. IT has no qualifying Lx: it is **not scored**, not scored as zero.

Exclude f116v. In every numerically indexed P0 locus on other numeric-faced folios, count full tokens matching the first and second query words, and count exact adjacent pairs in both directions. Strip only inline comments and paragraph tags. Do not cross lines, explicit internal breaks, or other impure tokens. No inferred phonetic equivalents, stems, partial words or new segmentations.

| Edition | Word 1: occurrences / faces | Word 2 | Forward adjacent pair | Reverse adjacent pair |
|---|---|---|---|---|
| ZL | 3 / 3 | 119 / 70 | 0 / 0 | 0 / 0 |
| IT | not scored | not scored | not scored | not scored |
| RF | 1 / 1 | 140 / 74 | 0 / 0 | 0 / 0 |

The P0 scope excludes labels, other writing and unreadable alternatives. Missing a pair there is not surprising by itself and is not evidence against grammar or a particular historical language. Cross-edition differences in occurrence counts do not show different referents. No gloss or plaintext assignment follows.

## Offline replay

Use the [fixed transcription directory](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). Each input's bytes and SHA-256 are checked. From this directory in Bash with Node.js 18+, with DIR set to the directory containing the three pinned files:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$DIR/$f"; done | diff - expected.jsonl
```

Each line is [edition, f116v Lx loci, counts or null]. Counts contain four [occurrences, faces] pairs in table order. Comparison of the two admitted editions' query tokens was done in memory by two analysts; the distributed single-input replay does not serialize the query strings. Two implementations agreed on the tabulated counts. The exported wrapper was checked using in-memory input, hash and stdout adapters, not the shell pipeline. No original words, image, full transcription or per-occurrence addresses are provided.
