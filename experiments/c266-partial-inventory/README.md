# C263-P/C264-K/C266-A: what does Bax's partial proposal actually cover?

**The 14 published EVA units can fully spell only 10 of 99, 15 of 128, and 14 of 126 admitted herbal-page opening words in the three transcriptions.** This counts possible divisions into the written units, not plants identified or words translated. Even a unique division into units need not have a unique proposed sound.

## What the author reported

Stephen Bax's [January 2014 primary paper](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf), pp. 1, 9-10, 21-22 and 54-57, described a provisional, partial proposal: ten words and fourteen signs or clusters, motivated by a constellation and seven plants. Ten is not a denominator of all attempted readings. His method ordinarily considers the drawing first and then names in potentially relevant languages. Not every proposed word is a herbal-page opening word.

The paper **does** include additional tests. In particular, pp. 32-38 and 54 describe applying earlier sound suggestions to another page and then searching for the resulting unfamiliar form in connection with the proposed plant. An unfamiliar form for the author is not the same as an unexposed answer judged against a pre-fixed list and all failed attempts. We did not find a fixed evaluation of that latter kind. The two statements should not be conflated.

Appendix 1 (printed pp. 56-57) lists eight consonant columns and six vowel or cluster columns. Some entries permit several readings. The paper also entertains supplied vowels, positional uses, and possibly nonphonetic marks. Neither a unique segmentation of every EVA string nor a unique treatment of unknown signs, pronunciation, lexicon or tie-breaking is specified. This is an assessment of the printed method, not a verdict that every individual candidate is wrong.

## A more permissive test: can the written units cover a whole opening word?

Ignore the suggested sounds completely. Treat each distinct EVA column header as an available written unit and try every exact left-to-right segmentation. Nothing may be inserted, skipped or changed. Count zero, one or multiple segmentations, counting identical units only once and treating the doubled header in the final printed column as a single two-character unit. This is a test we add, not a published success criterion of Bax. Full coverage is necessary for a reading by *these units alone* under this representation; it is not necessary for every future extension of his proposal.

For each numeric face whose folio header has illustration code H, take the **first numerically indexed P0 locus in source order**. Delete only inline comments and paragraph tags, split explicit breaks, periods and whitespace, and take the first nonempty token. Exclude an impure token rather than moving to the next legible word. The input inventory is the same 129 H faces in each file; one has no first P0 token.

| Edition | Impure, not evaluated | Eligible | No full segmentation | Exactly one | More than one |
|---|---:|---:|---:|---:|---:|
| ZL | 29 | 99 | 89 | 8 | 2 |
| IT | 0 | 128 | 113 | 14 | 1 |
| RF | 2 | 126 | 112 | 12 | 2 |

These are the same manuscript's pages in different editions. Known examples were **not removed**. No botanical identification, phonetic transcription, held-out accuracy or plaintext follows. A later rule that assigns values to more signs changes the question and must be reported separately.

## Offline verification

Reconstruct a 14-entry inventory from the **EVA column headers only** in the author's two printed figures, in a whitespace-separated text file UNITS. Join the final repeated-letter entry into one unit before saving. Do not include proposed pronunciations, original figures, case names or blanks. The replay verifies the canonical sorted inventory digest, which two readers independently obtained. The [three manuscript inputs](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) are independently pinned by size and SHA-256.

From this directory in Bash, with Node.js 18+ and sha256sum; DIR contains the three existing IVTFF files:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$UNITS" "$DIR/$f"; done | diff - expected.jsonl
```

Each line contains edition and three counts rows: all, odd quire code, even quire code (A=1). Each row is [H faces, missing first token, impure first token, zero segmentations, exactly one, at least two]. The DP saturates counts at two because no exact count above two is needed. Two implementations agreed when run by the lead on already-held verified inputs; the independent code author did not execute the second program on those inputs. The distributed wrapper was separately exercised using file/hash/stdout adapters in memory, not in a shell pipeline. No corpus tokens, full lookup table, published illustrations or individual proposed readings are distributed. The separate investigation of occupancy of the nine example rows in the article's tables is not verified and is not included here.
