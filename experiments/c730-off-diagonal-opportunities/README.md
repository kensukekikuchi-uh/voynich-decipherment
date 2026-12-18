# C730–C733: count the candidate row and window opportunities separately

Use the older C341–C342 numbered H/V row lookup archive. This is a denominator audit, not a new lookup of any original words, a reading of physical positions, or a comparison of independently produced manuscripts. Verify the earlier method by its exact bytes; never execute it on original data.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c341-real-record-boundary-transfer/expected.jsonl ../c341-real-record-boundary-transfer/replay.cjs | diff - expected.jsonl
```

## C730–C731: a row without competitors is not a negative control for other rows

At a given word length consider all queried source row IDs and all target row IDs that contain at least one eligible candidate window. If there are q source rows and R target rows, of which e have the same number on both sides, the number of off-diagonal row-link opportunities is qR minus e. It is an opportunity count before comparing literal text, lengths, incidence or any other property. The two directional inventories at each tested length are transposes of the same set of possible H/V row links, not separate samples.

| Words | Off-diagonal row link opportunities in either direction |
| --- | ---: |
| 2 | 1,936 |
| 3 | 1,054 |
| 4 | 594 |
| 10 | 0 |

At ten words neither version has an eligible wrong-numbered target row, so zero wrong-row hits is structurally forced and does not test whether any method rejects competitors. The archived same-numbered literal success is a separate piece of evidence. At four-word E1, the prefilter row and window inventories are the same as in the earlier fixed four-word search, so the off-diagonal row-link count is also 594. The number of off-diagonal row links that actually pass the E1 length-comparability step is not given by these figures. Zero wrong-number hits there is not a binomial false alarm experiment.

## C732: the corresponding potential windows need not be symmetric

If the target contains W admitted window occurrences, the number of off-diagonal query-to-window opportunities is qW minus the sum of the window counts on corresponding target rows. In V→H every eligible H row is exposed, so that last sum is exactly W. In H→V the H query rows are a subset of the eligible V rows. Each V row excluded from the common set needs at least one window, which bounds the sum on included rows from above. To bound it from below, use the nesting of H's eligible IDs at successively stricter lengths 2, 3, 4 and 10; every H row at a given threshold is exposed in V at that threshold. The one ten-word row contributes at least 12 minus k V windows of length k, since its two ten-word windows imply one length-eleven run or two length-ten runs. Nested eligible V row counts can further raise the window minimum. At two words there is just one eligible target number outside the correspondence set. At least 34 V rows with three-word windows are inside the set, leaving at most seven V runs of length at least three outside it, and the outside runs cannot reach ten. Thus they supply at most 42 four-word windows. The inside count of two-word windows equals its number of four-word windows plus its number of runs of length at least two plus its number of runs of length at least three.

| Words | H→V possible off-diagonal window opportunities | V→H off-diagonal window opportunities |
| --- | ---: | ---: |
| 2 | 7,784–7,848 | 6,600 |
| 3 | 3,634–3,689 | 3,230 |
| 4 | 1,686–1,731 | 1,647 |
| 10 | 0 | 0 |

The forward numbers are bounds, not a claim that all endpoints can be realized with the archived strings. Candidate windows overlap on the same row; a candidate window is not an independent negative sample.

## C733: two directed false counts are not two independent error totals

A wrong-numbered row link can appear in one or both directed result lists. The aggregate counts determine that the number of distinct H/V links in at least one list lies between the larger directional count and their sum, also capped by the number of distinct opportunities. For instance, the two-word literal 6 and 5 false row counts imply that 6–11 distinct off-diagonal links are present in either list, not necessarily 11. The exact intersection is not in the archive. This distinguishes the count of directed candidate outcomes from the set of row pairs offered as possibilities; it does not adjudicate true physical position, read wording, or rule out a role correspondence.
