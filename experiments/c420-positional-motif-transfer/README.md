# C420–C425: a held-region prefix effect, and what it does not predict

A two-symbol form selected in part of f75r occurs at the start of each of the eight held word types with an opportunity to show it. Holding the actual first symbol fixed removes all variation in that check. In the f68 samples, that first symbol is absent from the eligible types. These observations describe a local transcription pattern, not a two-symbol sound, language, or decipherment.

## Inputs and split

Run `node replay.cjs F75R F68R1 F68R2 F68R3 MACER_JSON` with the [fixed f75r file](https://voynich.nu/q13/f075r_tr.txt), the same held [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt), [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt), and the [pinned Macer edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) for a C393 sensitivity only. Historical checks hash the whole normalized physical lines; the Macer digest is over the exact source bytes. No original ink or image is consulted.

Use distinct literal words of length at least four from conservative shared H/V f75r P cells (matching editorial row, fragment ordinal and dot-cell alignment). Fix the division between numbered positions 23 and 24, excluding any exact training type on the opposite held side. Keep strict and separately within-word bang removal arms. Original file numbering is not a date or a physical separation measure.

## Training-only choice and opposite-side observation (C420)

Choose a two-character motif separately for first and last positions in each direction, using only training types. A candidate needs at least five training types in which it occurs among the cyclic phases; select the one with highest positive edge count excess over uniform rotation. The held test requires at least 15 novel types and five with a nonzero chance of the motif under that artificial rotation. Use a fixed multiplicity multiplier of four, even if fewer branches are scorable. `trainingEligibleMotifs` counts the motifs that meet the five-type opportunity gate and have a positive training excess.

Only the initial-motif branch trained on low-numbered positions can be tested. It has 29 training types and 26 strict novel held types. All eight types with any rotation opportunity show the motif initially; the expected count under ordinary rotation is 1171/840. Under the artificial null of independent uniform cyclic rotations of the distinct held types, the exact upper tail is 1/1,411,200, or 1/352,800 after the fixed family factor of four. The suffix and reverse-role branches fail opportunity gates, not the effect test. Bang removal adds one held type without changing the eight or the exact tail, not an independent replication.

## Conditioning on the actual first symbol (C422, C423)

The same eight positive types occur in six different held numbered rows; deleting any one row retains six to eight positive types. In this post-discovery diagnostic, only keep rotations that retain a word's own initial symbol. The expected number is then **eight**, with no type having a nonconstant outcome, so there is no qualifying conditional test. All eight occurrences of the motif's leading symbol are initial, and none has another follower in this held sample. This is evidence of edge positioning relative to the unconditional control, **not** separate evidence for a two-symbol unit beyond its first symbol.

## Out-of-leaf opportunity (C421, C423)

Freeze the strict lower-side initial choice and test same-number shared one-word H/V forms from f68r1/2 S combined and f68r3 X separately. These are historical file fields; adjacent catalogue panels are not separate physical leaves. Keep words of length at least four and exclude literal types found in either f75r arm. The strict S and X samples have 31 and 4 types; the padded samples have 34 and 5. Neither has a type with the first symbol anywhere, hence there is **no** admissible rotational test of the two-letter motif in these panels. The X field also fails the fifteen-target-type minimum. This is not a negative transfer test conditioned on motif presence. The [general writing-system prose](https://www.voynich.nu/writing.html) describes label recurrence and proximity, not a letter-distribution measurement that establishes this comparison.

## Is the earlier coincidence control driven entirely by this leading symbol? (C425)

None of the four observed C393 L words uses that first symbol. Keep the originally drawn and scored C393 controls and exclude any control quartet using it anywhere. Do not redraw samples or select a replacement pattern. The replay independently recomputes the original scores before applying the descriptive sensitivity subset; the reference remains the dictionary of 1,216 Latin types. Each frozen C393 control arm has 1,024 scored quartets before filtering; there is no resampling or rescoring after filtering.

After this exclusion, 130 of 435 controls exceed the observed 4,121 fits in the main arm, and 163 of 377 do so in the active-letter-count arm, with one tie in the latter. The arms can overlap and the subset was chosen after the positional diagnostic; these counts are not p values. This specific leading symbol does not explain away frequent accidental matches, and no candidate meaning is recovered. The replay prints only aggregate counts, not motifs, original records, vocabularies, or fitted mappings.
