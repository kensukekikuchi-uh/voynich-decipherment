# C239-L through C242-T: what repeats across a line, and what follows an annotated break?

**No words have been deciphered.** Line ordinals do not show a stable left advantage. The first word after an internal transcription marker tends to have a more line-initial first character than the following word. That contrast survives a same-quire comparison in all six edition-folds; it does **not** survive as a general same-face claim. These are properties of transcript spellings and editorial markers, not measurements of ink or physical cut positions.

## Sources and admission

Use the pinned [transcription directory](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): ZL3b-n.txt (411671 bytes), IT2a-n.txt (342104), and RF1b-er.txt (343891). See the three SHA-256 values in replay.cjs. No images, transcription strings, individual predictions or addresses are included here. All three editions concern the same manuscript.

Use numeric recto/verso faces, an optional numeric face suffix and one uppercase quire Q. Use numeric, exact +P0 continuation loci. Strip only inline <! ... > comments. A clean segment has lowercase ASCII words separated exclusively by single periods. Exclude uncertain punctuation or other tags; do not infer missing words. Q parity uses A=1, B=2, etc. Fold 1 trains on odd Q and tests even; fold 2 reverses the roles. Both are cross-fits on this manuscript, not independent discoveries.

## C239-L: left ordinal versus right ordinal

For an upper/lower pair, require consecutive clean loci from upper to lower inclusive. The locus number difference g is 1, 2 or 3. Both endpoints have at least five words and their lengths differ by one to three. At an interior lower word i (zero-based) retain an opportunity only if the upper indices i and i+length(upper)-length(lower) are both interior and name different words. Compare the lower spelling with those two upper spellings. These are competing **word counts from the margins**, not image coordinates.

| Edition | g=1: opportunities, left/right | g=2 | g=3 |
|---|---|---|---|
| ZL | 836, 19/16 | 249, 1/6 | 77, 2/2 |
| IT | 5055, 79/82 | 3592, 42/54 | 2474, 34/33 |
| RF | 6022, 61/78 | 4792, 33/50 | 3961, 39/28 |

Most opportunities match neither candidate. Distances select different rows, so these differences are not an estimate of the causal effect of distance.

## C240-I: first characters after a mark

Train on clean unmarked rows with at least four words. Count first ASCII characters of first words (S) and all interior words (I). Each count distribution receives one pseudocount for each of 26 characters. A character's score is log2 of its smoothed probability in S divided by that in I. In the other fold retain rows with a single literal <-> marker, two or more clean words to its left and three or more to its right. Score the first character of the first word after the marker minus that of the next word. This is a difference of character-profile scores in bits, not bits of plaintext. In ZL, the mean difference was +0.718 over 14 rows and +1.336 over 61. Fold 1 had six positive, five negative and three zero, with one of three quires negative. The original diagnostic was the direction of both means, not a calibrated significance test.

## C241-M control and C242-T cross-edition check

The C241-M reference was specified **after** observing C240-I on ZL. For each marked row compare its score difference with the mean difference at exactly the same two word indices in unmarked clean rows of the same length, first in the same quire, and separately on the same face. Exclude actual rows without a reference; weight admitted actual rows equally. Controls can be reused. C242-T fixed that protocol before applying it to IT and RF, without changing parsing rules.

| Edition | Same quire: admitted, adjusted difference (fold 1; fold 2) | Same face: admitted, adjusted difference |
|---|---|---|
| ZL | 13/14, +0.602; 56/61, +1.220 | 0/14, not estimable; 12/61, +1.712 |
| IT | 53/53, +0.797; 162/169, +1.416 | 5/53, **-1.427**; 39/169, +1.293 |
| RF | 59/59, +0.765; 155/159, +1.177 | 6/59, +0.665; 35/159, +1.634 |

A quire match cannot exclude page composition. The stricter match provides no estimate for one ZL fold and reverses sign in one IT fold with only five rows. The folds, transcriptions and repeated uses of a control are not independent replications. Uncertain rows are excluded; differences in editorial practice change admission substantially. First ASCII characters are not necessarily visual glyph units. A mark is not independently verified against an image. No writer intention, paragraph reset, phonetic value or semantic decoding follows.

## Offline replay

Node.js 18+; from this directory, with DIR the path to already-obtained files:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$DIR/$f" || exit 1; done | diff - expected.jsonl
```

The replay reads one local input, checks bytes and SHA-256 before parsing, writes a single aggregate line to stdout, and uses no network. It emits no individual readings. The research and independent calculations ran against the pinned bytes in memory; the exact distributed replay was exercised with in-memory file/hash/stdio adapters, not run as the shell pipeline above.

Each JSON line is [edition, object]. cleanRows counts admitted ordinary rows before the length filter. ordinal has g=1/2/3, then all/odd-Q/even-Q; each row lists opportunities, left wins, right wins, contributing line pairs, faces, quires. onset has training-odd then training-even. Its raw row lists training rows, training interior words, marked rows, marked faces, mean score difference, positive/negative/zero rows, and positive/negative/zero quires. placebos contains quire then face match, each [supported marked rows, comparisons including reuse, distinct ordinary control rows, actual mean, reference mean, adjusted mean, quire sign counts]. null means no supported rows. Floating means are rounded to nine decimal places.
