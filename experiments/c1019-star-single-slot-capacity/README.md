# C1019–C1028: capacity of a one-character ordinal slot, even when the rest of the label may vary

C1013's negative compared whole recorded labels. This is a test of an **embedded** ordinal code: the rest of each label is unrestricted, but a single lowercase ASCII character of its terminal word must injectively distinguish the local ordinal positions. We first fix the position of that character and then allow it to vary by label. We use only the static historical-record methods and anonymous counts in C287 and C323. Nothing is read or measured in the manuscript.

## Pins and the same-cohort check

| Archived unit | README.md SHA-256 | expected.jsonl SHA-256 | replay.cjs SHA-256 (static method only) |
|---|---|---|---|
| `experiments/c287-seven-star-label/` | `e6f070a495c9572878dd556d06559a20a753fc6eb21c461fc3416fe1d3b91b0f` | `31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057` | `82136283995492ed25a53dedc5ada92ef80e09cd123dc4c97c356cecd5920bac` |
| `experiments/c323-positional-proxy/` | `dfe8bbc4fdcf5d26b7d2d267ad39e957e97c3c77b5c0c622043734a0acc95f88` | `b8b0775e51a37b072b22ccf45c2f7d1fda4726f2778a9a7a98d19843a206f439` | `23eb10adfdb09552c08ac1d4c05167503068fb8ffb351a6a2657af5486f4e60c` |

The r1 historical S-record canonical pin is identical in both methods. Both use numeric r1 S labels, strip simple brace comments, and admit only a nonempty lowercase ASCII word or dot-separated lowercase ASCII words with a terminating equals. In C287 the V subset supplies 26 whole admitted labels among 29 numbered r1 positions. In C323 the V held collector includes those successful complete r1 labels, removes the equals sign and splits them into word types at dots. Consequently the last word in each C287 admitted r1 V label belongs to the C323 held V word set. Deduplication does not remove a word from that set. This check is explicitly for r1; no broader R3 key alignment or new manuscript geometry is assumed. The archived programs were inspected only for their canonical pins, admission and use of those admitted records. Neither was run.

## C1021: the last-character capacity is at most 19 on the pinned sample

C323's pre-specified floor-one training screen has eight standing candidates and one common sitting candidate. Of its eight pairs, one is contradicted, one has no contradiction but lacks exposure, and six pass with both roles observed in each version. The test scores contradictions **before** exposure, so the unexposed pair also has no forbidden ending of its standing candidate in the admitted V types. The seven noncontradicted standing candidate letters are distinct and absent from every admitted V word ending. The last character of each of the 26 admitted r1 V labels is consequently drawn from at most 26 minus seven, or **19** lowercase code characters. No identity for those letters is supplied.

Assign those 26 labels distinct local ordinals. If a proposed code uses only the last character to distinguish ordinals, the most favorable possible assignment of ranks cannot make 26 distinct rank values from at most 19 distinct symbols. At least **seven** labels fail that narrow injective model, regardless of what else appears before the final character. Even using only the higher training floor’s five passes and its unexposed noncontradicted pair would still force at least six exceptions. The actual number of distinct r1 endings may be smaller than 19. If the shared sitting candidate does not occur at any of those r1 label endings, there is one more excluded character, but that additional absence is not provided in the anonymous aggregate.

## C1022–C1024: an earlier fixed slot of the terminal word

For those same passed pairs, the common sitting letter Y never appears before a word ending within the admitted V sample. Any designated earlier slot of the label's **terminal word** therefore has at most 25 possible symbols. Even if all 26 labels have that slot, a single-character injective code there needs at least one exception. If s terminal words are too short for the designated slot, they already cannot instantiate this model; the joint lower bound is max(1,s), not 1+s. This conclusion also applies if the selected slot is always nonfinal within the terminal word, but not if a position may sometimes be the final position of that word or the end of an earlier word in a multiword label.

A retrospective test with the actual number of distinct observed ASCII values at a **pre-fixed** slot would strengthen the capacity statement, without revealing complete spellings. This is not evidence that the slot is really ordinal: no independent order, reading or number is established. It does not reject a multi-character ordinal, a noninjective scheme that depends on another cue, dynamic slot selection, a changed transcription alphabet, or no numerical component at all. In particular, the bound is about the frozen recorded encoding and does not claim that six distinct physical glyphs have been found.

## C1025–C1028: allowing the one-character slot to vary opens an exact but unscored test

Allow a different position of the terminal word to supply the single character in each label; keep the requirement that distinct ordinals have distinct chosen characters. For each admitted labeled position, the allowable choices are the distinct characters occurring anywhere in its terminal word. Make a bipartite graph between positions and those eligible letters. A matching assigns a different chosen letter to each accepted rank; any such assignment can be converted to the relevant inverse code on these positions. Thus the exact minimum number of exceptions for this permissive **local** model would be 26 minus the maximum matching size. No actual rank order is needed to test capacity: every position in r1 is presumed to have a distinct rank and may choose any allowed letter. A requirement for a code that also works outside this panel can only add constraints.

All 26 letters must be present for a perfect matching, but that alone is insufficient. An artificial cohort with two labels that can choose only the same letter, and the other 24 collectively exposing all 25 remaining letters, has no perfect matching even though all 26 letters are observed. The replay checks such a fixture with a list of synthetic terminal words. It does not match any real labels.

If there are no exceptions, all seven standing characters known to be absent from endings would have to be selected as codes at seven different labels where those characters can only be nonfinal in their terminal words. Hence at least seven labels must offer some such letter in a multi-character terminal word. A different label must offer Y in its word-final position, although that terminal word may have just one character. If only Q labels offer any of those seven choices, at least max(0,7-Q) exceptions are necessary. Missing letters in the overall union supply a separate lower bound; the two counts cannot simply be added.

The one noncontradicted but unexposed standing candidate is absent in at least one of H and V: the shared Y is exposed in both, and this candidate cannot occur in a forbidden terminal position. If its missing witness is V, then there is at least one exception even for completely flexible positions in V's terminal words, since no such admitted V word could contain that candidate. The archive does not say which witness is missing its exposure. A hypothetical anonymous matching size or absent-letter count would not need to publish the words, but neither is available here. This extension does not give a score for the actual variable-slot model, assign rank values or interpret any label.

## Replay

`node replay.cjs | diff - expected.jsonl`

The new in-memory replay checks arithmetic with anonymous archived counts and verifies one artificial matching fixture. It does not read the older methods at runtime, run old code, access any words, or reproduce the original observations.
