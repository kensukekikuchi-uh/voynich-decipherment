# C322–C326: a position claim transfers to another leaf, but not to a unique letter pair

**Five different pairs of transcription characters learned from f75r also satisfy the position rule on f68r. None is supported by as many as three distinct words for both roles in each f68r witness.** Word edges in these samples are informative. They do not identify the two drawn shapes, establish that they make the same sound, or translate a word.

## The published claim and our narrower proxy

In the [accepted Cheshire paper, prose next to Figs. 22–23](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=14), the author distinguishes a standing form at word beginnings or inside words from a sitting form at word ends, and discusses s/z sounds according to pronunciation. The relevant paragraph is about **word** edges, not sentence edges. It gives no fixed mapping from the two illustrated forms to the H/V transcription alphabet. An additional search of the accepted manuscript’s machine-readable prose for EVA, European/Extensible Voynich Alphabet, Currier and related transcription terms found no explicit standard-code assignment for either form. The author’s own romanized chart is not a crosswalk to these historical H/V records. Figures were not visually recoded; a correspondence that might be established by a separate palaeographic comparison is not excluded.

Ask a necessary question under an explicit extra assumption: if each illustrated form were represented consistently by one distinct lowercase ASCII transcription character, how many ordered pairs could have its reported positional behaviour? For a hypothetical standing X, no X may end any admitted word. For a sitting Y, no Y may occur before the end. A one-letter word contributes one ending and no nonfinal occurrence. Counts are **distinct word types per witness**, not repeated tokens. A type containing a letter both ways contributes on both sides and can disqualify it.

## Fix pairs on f75r; test on f68r (C323-T)

Training uses 46 H and 46 V numbered P records from the [legacy f75r file](https://voynich.nu/q13/f075r_tr.txt). Use C310's conservative rule: a pure lowercase word must have dots on both sides in the same physical fragment, never crossing a brace comment, a doubtful token or a wrap. The 232 and 262 admitted occurrences give 104 H and 113 V different word forms.

The test data are the same 63 numbered individual-star positions used in earlier experiments on a **different physical folio**: S on [r1](https://www.voynich.nu/q09/f068r1_tr.txt) and [r2](https://www.voynich.nu/q09/f068r2_tr.txt), and ten X positions on [r3](https://www.voynich.nu/q09/f068r3_tr.txt), excluding the seven-star group and the curve. Use only H and V, split complete admissible labels on dots and deduplicate types across all three panels. This yields 58 H types, 55 V types and 77 types in their union. This leaf was already studied for other questions, but these positional outputs were not used to select the training pairs.

The two training floors were fixed in advance: the appropriate position must be represented by at least one or five distinct f75r words **in both witnesses**, with no forbidden position anywhere in either witness. The test first checks for any contradiction. If none, it checks that both characters actually appear in both held witnesses.

| Training floor | Standing choices | Sitting choices | Pairs trained | Contradicted on f68r | No contradiction, but a role unseen | Survive, >=1 per role and witness | Of survivors, >=3 per role and witness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 type | 8 | 1 | 8 | 1 | 1 | 6 | 0 |
| 5 types | 7 | 1 | 7 | 1 | 1 | 5 | 0 |

These are **pairs of transcription characters that can imitate the positional rule**, not five independently deciphered letters, nor five choices from the published table. Ordinary position-dependent spelling or the distribution of two distinct sounds can produce the same positional observation as two forms for one sound. Different transcriptions of one folio are not independent manuscripts.

## A rotation comparison, not a translation test (C324-R)

After examining the real positional counts, we quantified an artificial comparison: leave training fixed and uniformly rotate each distinct held word over its original letter positions. Use one rotation for the same spelling wherever it occurs in H or V. These rotations preserve lengths, letter counts and each word's cyclic order, but no longer privilege its actual ending. They are not a null model for natural language.

For a fixed pair X,Y, exposure in each witness is necessary. In a word containing Y twice there is no permitted rotation. With one Y the end must be that position, giving probability 1/L; this also prevents X from ending there. With no Y, the factor is (L−count(X))/L. Multiply factors over the union of 77 distinct original word types and add pair probabilities by linearity. No independence is assumed between candidate pairs.

| Training floor | Observed surviving pairs | Mean surviving pairs under the artificial rotations |
| --- | ---: | ---: |
| 1 type | 6 | 0.041397 |
| 5 types | 5 | 0.034366 |

These numbers are **expected pair counts, not p-values**. They show that the actual positions differ from this particular rotation model. The comparison was chosen after C323 and cannot establish a unique character identity, sound or language. The replay returns the exact reduced fractions.

## Is there a second clue that the two forms alternate? (C325-A)

As a separate diagnostic, a held short word ending in Y would be more interesting if a longer word in the **same witness** retained its initial stem, replaced Y by a candidate X and added a short suffix. This property is not required by the paper: related words need not both be present. Freeze the floor-five candidate pairs; require a stem of at least two letters and a suffix of one to three. First count longer words sharing the stem **regardless** of what character they place at the old ending.

One H short type and two V short types qualify. **None has any longer partner sharing that stem under the frozen length limits**, even before requiring X. Thus this dataset offers no test of alternation. An empty opportunity set is not evidence that the two shapes never alternate.

## Reproduce offline

Require Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

The wrapper verifies canonical source digests for the f75r records and three f68r panels. C323 hold arrays are [contradicted, unexposed, survives threshold one, survives threshold three]; the final cell is a subset of the preceding one. C325 per-witness arrays are [short types ending in candidate Y, short types with a longer partner, longer pairs, standing-switch pairs, unchanged-Y pairs, other-letter pairs]. The wrapper was tested through in-memory filesystem/hash/stdout adapters, not a shell run. No word strings, raw transcriptions, manuscript images or sound table are distributed.
