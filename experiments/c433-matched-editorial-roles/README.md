# C433–C435: editorial boundary cues and record roles within one historical folio

Two existing leading-form cues behave differently in a very small aligned text sample, across panels and across historical P and S fields. Their performance depends on the available text and version, and no result identifies the underlying meaning of a word.

Run `node replay.cjs F75R F68R1 F68R2` with the held historical [f75r file](https://voynich.nu/q13/f075r_tr.txt) and [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt) and [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt) files. The replay verifies normalized whole-file digests and performs no network or file writes. F68r1 and r2 are two parts of the same physical folio, not two independent historical attestations. The P and S codes describe the file structure, not a verified function of an illustration. No cue identities, words, fitted maps or coordinates are released.

Cue A is the fixed initial motif learned on the low f75r P fold, and B the fixed initial motif from the strict f68r2 S training in C427. Keep the `!` normalization as a separate sensitivity and do not reselect either cue. A separate scored C433 result does not replace the unavailable H/V P comparison in C395.

## Two boundary checks in historical H/F P (C433)

Use exact same-number H/F word cells only when the two records have matching numbers of fragments and usable equal-sized dot-interior segments at the same ordinal. Exclude the same C432 union: lower-numbered f75r P and r1/r2 S literal types from both strict and bang-removal branches. This is broader than the strict r2 S training type list used for exclusion in C434–435. Within one aligned fragment join neighboring, agreed, complete words of length four or more; rejected cells break the run. All evaluated cuts are shared editorial separators, not observed original ink.

| Panel and rule, strict | Agreed internal cuts | True positives | False positives |
| --- | ---: | ---: | ---: |
| r1, A (one or two positions of cue) | 4 | 0 | 0 |
| r1, B leading symbol | 4 | 3 | 1 |
| r1, B two-symbol cue | 4 | 2 | 1 |
| r2, A (one or two positions of cue) | 5 | 0 | 0 |
| r2, B leading symbol or two-symbol cue | 5 | 1 | 7 |

The r1 comparison comprises only five successive agreed eligible words in one run, not many independent cuts. The r2 comparison comprises 12 such word positions in seven runs. Both padding arms give the same confusion counts. The lack of A predictions is not a successful zero-false-positive decoder. Two-symbol rules require two characters of lookahead; any unavailable prediction contributes no predicted cut in the all-gap table.

## Same-version lexical comparison and length sensitivity (C434–C435)

Compare the r1 same-version H P versus H S roles, and separately strict inter-version agreements (P H/F versus S H/V). Retain distinct complete types with at least four characters. With the fixed r2-derived cue, the strict r1 H P set has 13 distinct types and the full two-character B cue occurs 7 times at the beginning and 2 internally. The r1 H S set has 26 types, with 1 initial and 8 internal occurrences. Neither count wraps at the end of the word. The inter-version comparison is only corroboration: agreement comes from versions of the same manuscript, and P and S use different counterpart records. R2 is the cue's training panel; its counts are descriptive, not independent transfer. No strict r2 H/V S types remain after excluding its training types, so that column cannot be assessed. The replay explicitly separates whether literal r2 training types are excluded.

For a small post-hoc length diagnostic in r1, exclude the literal types shared by the roles and the r2 training types. Among types where the cue actually occurs as a linear adjacent pair, compare all cross-role pairs whose source-word lengths are the same. In the strict H-only comparison, 11 pairs have outcomes **1 both initial, 7 P-only, 0 S-only, 3 neither**. The inter-version comparison gives **0, 3, 0, 2** in five eligible pairs. The padding sensitivity does not change these pair counts. Pairs reuse word types and are not independent tests. This small descriptive role difference does not establish a general formation rule, a sound value, a shared key, or any deciphered passage.
