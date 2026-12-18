# C554–C560: distinguish unchanged writing from a different editorial split in the f116v comparison

Only the older C256 and C259–C261 aggregate checks are used. Denote their same two fixed manuscript-script query words by **a** and **b** in recorded order; these are placeholders, not the original spellings. The source is a mixed-script locus, not an independently aligned translation. IT lacks the required usable query, so it remains unscored. No numeric position addresses, character strings or marked source words are opened or emitted.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c256-mixed-line/expected.jsonl ../c256-mixed-line/replay.cjs ../c259-spacing-control/expected.jsonl ../c259-spacing-control/replay.cjs | diff - expected.jsonl
```

The matching transcription pins and prior method bytes provide provenance; neither earlier program is executed.

## Changing only cuts cannot re-create the forward sequence (C554–C555)

The earlier search found no exact forward string a+b in either ZL or RF's admitted pure-token runs outside f116v, even admitting starts and ends inside tokens. Moving, inserting or erasing any number of editorial word boundaries inside a fixed run preserves its concatenated characters. Therefore such a change alone cannot create a forward occurrence in that same scope. This argument does not cover crossing marked breaks or unreadable text, changing letters, or selecting another scope.

The reverse joined string b+a has one hit in ZL and two in RF, and every hit starts and ends on token boundaries, preserves the boundary between b and a, and adds exactly one internal cut in a. It is written b,u,v with u+v=a. Merging u and v once makes that recorded occurrence into two reverse-order tokens. A merge is necessary because the archived form uses three tokens. This is compatible with zero exact reverse adjacent-token pairs in the earlier strict token comparison. It is not evidence that the original manuscript orders its text in reverse.

## Counts depend on how much opportunity the comparison demands (C556–C557)

In the original exploratory control, alternative letter strings had to match the rare whole-token frequency and length of a and not already follow b as complete words. More restrictive comparisons then required actual opportunities to split in that same edition. All surviving controls have no qualifying b-preceded split in the edition in which they participate.

| Comparison rule | ZL alternatives, then descriptive rank | RF alternatives, then descriptive rank |
| --- | ---: | ---: |
| Earlier frequency and length rule | 25, 1/26 | 321, 1/322 |
| At least one observed split | 4, 1/5 | 19, 1/20 |
| Same split count and count with an admitted predecessor | 3, 1/4 | 0, no comparator |

These are tie-inclusive ranks, not p-values. The split shape was selected after observing the reverse hits. The sets of observed-split controls have 19–23 distinct literal types across editions when same-type overlap is unknown, not 23 independent tests or evidence that every control was tested in both. The reverse hits occupy one numeric face/panel identifier in ZL and two in RF, yielding 2–3 identifiers across editions; numbered subpanels can refer to the same physical side. No cross-edition coordinates or independent manuscript event count are claimed.

## Whole-word counts alone give a different comparison (C558–C559)

Within the same C259 scanned runs, a is a whole token three times in ZL and once in RF. Its spelling also occurs as the join of two consecutive tokens once in ZL and three times in RF. A one-token interval cannot be the same transcript interval as a two-token interval: there are zero versus one interior token boundaries, and each token has nonzero length. So each version has four distinct within-run spelling intervals if either segmentation is allowed. Intervals can still overlap in other ways. Equality of total counts across editions does not align them or identify the cause of the different counts.

The whole-token form of a never follows b in either edition. Across **all four** observed one- or two-token intervals the b-preceded proportions are therefore 1/4 and 2/4. Restricting to the splits gives 1/1 and 2/3. All splits have an admitted preceding token; the availability of a preceding pure token for whole a was not counted. Conditional on having such a predecessor, the combined rates are bounded by 1/4 through 1 in ZL and 1/2 through 2/3 in RF. This is sensitivity to a descriptive denominator, not a causal effect of moving a cut.

## Reversing an entire token block is a different operation (C560)

Because b+a occurs and a+b does not within the same scanned scope, the two concatenated strings cannot be identical. They have equal length and the same pooled character multiset. Thus converting one of the observed reverse strings to the forward string with fixed-length character replacements alone needs at least two replacements, though the exact distance is not exposed. Separately, in a deliberately narrow artificial operation set, merging u,v and then exchanging the two whole adjacent token blocks transforms a recorded b,u,v hit into a,b. No single allowed operation can do both: a merge alone preserves the joined spelling, and exchanging whole token blocks alone leaves three tokens. The two-operation result is an artificial transformation of a fixed hit, not a model of manuscript reading.
