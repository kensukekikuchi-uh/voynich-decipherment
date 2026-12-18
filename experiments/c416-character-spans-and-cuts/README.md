# C416–C419: is the apparent coverage limit only a choice of word boundaries?

Ignoring word boundaries does not extend the current alphabet to a long passage: in the conservative historical agreement, the current 11-symbol active inventory covers at most nine consecutive letter positions. Some H/V editorial cuts really do differ, but the few observed alternative cuts do not supply a recurrence of the six short entries.

## Fixed f75r input

Run `node replay.cjs F75R` using the [held historical input](https://voynich.nu/q13/f075r_tr.txt). The program checks the 385-line input and normalized H/V record digest, and does not access the network or write files. Both input readers treat the material as two editorial records of one page. `!` is a separately tested within-word synchronization-padding convention, not a guessed actual glyph. Never fill unknown or unreadable tokens. There is no independently known plaintext or working alphabet.

## Character spans ignoring agreed word separators (C416)

As in C414, keep only the exact shared words at corresponding editorial row, fragment ordinal and interior cell when the numbers of fragments and cells match. Adjacent agreed words may be joined for counting character windows; a missing or unequal cell and every fragment boundary are barriers. No new word segmentation is selected.

| Bang-removal sensitivity: span length | Possible | Fully within the 11 active symbols | Of these, across a word boundary | Hypothetical largest exposed count after one more active symbol |
| --- | ---: | ---: | ---: | ---: |
| 4 | 608 | 98 | 80 | 246 |
| 8 | 418 | 10 | 10 | 69 |
| 12 | 279 | 0 | 0 | 23 |
| 16 | 180 | 0 | 0 | 11 |
| 20 | 110 | 0 | 0 | 3 |

The longest current active run is nine characters in both branches. The longest *hypothetical* support after adding one as-yet-unmapped observed symbol is 20 in the strict branch and 21 in the padding sensitivity. Each maximum is optimized separately by length; whether the same additional symbol achieves all of them was not tested, and no corresponding value is known. These are support opportunities in a transcription, not recovered words.

## Compare cuts only after proving the exact same recorded letter stream (C417–C418)

The same-number H/V P records have 67 corresponding fragments, 50 with the same count of full inner-dot cells and 17 with different counts. Pair by ordinal only when the row-level fragment counts agree. This is an editorial structure, not alignment on the original paper. Use two explicit alternatives, then compare only nonempty fully readable inner sequences:
- C417 fixes the first and last complete word cells as endpoints before assessing the interior and requires identical endpoint spellings. Endpoints are the first and last complete dot cells and are not replaced if ineligible. Of the 17 unequal-count fragment pairs, three have matching endpoints in each arm. The three strict pairs have no fully readable interiors; the padded arm has one, with identical interior letters and unequal cumulative cuts: H has seven internal cuts, V eight, with all H cuts shared.
- C418 explores a wider anchoring rule. Require every shared unique whole-word anchor of a paired fragment to be in the same order (reject any crossing); compare only adjacent anchor intervals. Under bang removal, the unequal-count fragments have four readable equal-letter intervals, two with the same and two with different cuts. Strict gives no such case there. An interval or fragment need not be a new independent record beyond C417; this study does not decide which boundaries were originally intended.

## Do the attested alternatives recover a short entry? (C419)

Use only the two changed-cut, equal-letter inner intervals from the C418 sensitivity arm, not their outer anchor words. Compare the two observed H/V tokenizations separately. A trial recombinant may hold their common cuts and choose independently which of their other, already attested editorial cut positions to retain. It may not insert another cut or change a letter. Excluding the two complete observed H/V partition lists, not their individual shared cuts, leaves only two new configurations, in one interval. No exact word or two-word match to the six frozen shared L entries occurs in either observed segmentation set or either recombinant. The strict arm has no qualifying comparison interval. The sensitivity offers finite low counts (12/16/16 single-word trials and 2/4/4 two-word trials in H/V/recombinant order, all with zero matches); do not extrapolate this to other locations, possible scripts, or actual plaintext readings. No original letter stream, position keys, or suggested assignments is released.
