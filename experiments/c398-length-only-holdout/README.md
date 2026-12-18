# C398–C399: can a nearly compatible window survive a literal ordered holdout?

Removing the within-word shape filter from C390 creates four direction–window pairs, two per direction, only two character replacements away under the fixed comparison rule. None leaves a length-compatible placement for both additional entries under the separately specified same-chapter order rule. This is a limited near-fit comparison against one Latin reference, not a match to manuscript plaintext.

## Fixed inputs

Run `node replay.cjs F75R MACER_JSON`. Use the [fixed historical f75r file](https://voynich.nu/q13/f075r_tr.txt) and the [pinned Macer edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) with the same edition body normalization as C385. The replay compares canonical H/V records and exact edition bytes to the old pins. It requires the six same-number shared H/V L entries, four single-word and two two-word entries, under the unchanged padding normalization. It never reveals candidate positions, strings, or mappings.

## Length-only gating, then a shared assignment (C398)

Use the four single-word L records in ascending or descending L order. The reference order is always forward in each chapter, with no chapter crossing. Check consecutive four-token positions and, separately, positions with each of the three successive spacings from one to three tokens, including consecutive positions. Keep all positions with the same ordered word lengths as the corresponding four entries. This no longer requires the same within-word letter-frequency shapes (C397 shows why that filter can miss a correct position). Scoring maximizes the four-word total of retained letter occurrences under a single injective letter assignment, with arbitrary letter rearrangement **inside** each word. The difference from the query's letter count is the minimum substitution count.

| L order | Geometry | All positions | Length-eligible | Minimum edits | Positions at most two edits |
| --- | --- | ---: | ---: | ---: | ---: |
| Ascending | Consecutive | 13,670 | 7 | 4 | 0 |
| Descending | Consecutive | 13,670 | 7 | 3 | 0 |
| Ascending | Distances 1 to 3 | 362,853 | 187 | 2 | 2 |
| Descending | Distances 1 to 3 | 362,853 | 187 | 2 | 2 |

No positions have minimum zero or one. The previous within-word gate remains a separately counted subset with minimum three for both broader geometries and no consecutive opportunities. The updated result should not be reported as “at least three edits” for the broad length-only comparison.

## Put both withheld entries in order (C399)

Freeze all four direction–window pairs with minimum distance at most two, not just one optimal key. Place the two formerly unscored L records as two adjacent-word windows in the same chapter, not overlapping any training position or each other. Preserve the complete order of the six L records; the descending case reverses the record order but preserves the order of words **within** each two-word record. This is one deliberately restrictive placement rule.

Two ascending training windows admit 2,811 paired placements and one of the two descending training windows admits 1,275. None of these pairs matches even the four ordered held-word lengths. Consequently **zero** reaches the stage where a training-optimal assignment could be held fixed and extended to unseen symbols. Do not conclude that an extension was tested and failed at the letter-key stage. The program contains the prespecified constrained assignment check and hard cap if a length- and local-shape-eligible pair exists. The `needsNewSymbols` values count occurrences, not distinct symbols. The two entries still contain symbols absent from the training cohort, so they were never an ordinary fully exposed fixed-key holdout. Nothing here compares alternative ordering rules, determines a source language, or establishes a meaning.
