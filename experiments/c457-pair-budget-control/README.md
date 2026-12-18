# C457: hold the number of eligible pairs fixed, not the number of window starts
As another controlled calibration, match the count of admitted position **pairs** to the checked f75r arms. Artificially sample that count from the eligible pairs of one fixed known Latin edition. This is not the probability of detecting a target phrase in the manuscript, and is not a p value. It matches a count, not an historical episode, a row-to-chapter mapping, or the geometry of any actual selected starts.

Run `sha256sum -c SHA256SUMS`, then `node replay.cjs ../c404-four-word-recurrence/expected.jsonl | diff - expected.jsonl`. The replay reads only the exact-byte-pinned previously audited aggregate C404/C406/C407. It neither parses nor reads any historical or reference text.

## Pair-budget contrast
The C406 reference universe contains M=1,525,966 different unordered pairs of nonoverlapping four-word starts in the **same normalized chapter**. Exactly one pair matches all four words and 36 pairs differ at exactly one corresponding word slot. In C404 H and V denote historical editorial records, not independent manuscripts. Take m to be either (1) its audited same-P-number disjoint stratum or (2) the broader count of all eligible pairs except the same-number, same-fragment overlapping stratum. These are two separate pair budgets, not matching actual groups or physical distance.

Under a uniform sample of m pairs without replacement from the reference universe, including the one exact pair has probability m/M. Including at least one of the 36 variants has probability 1−C(M−36,m)/C(M,m), where C denotes a binomial coefficient. The miss ratio is equivalently the product of (M−m−j)/(M−j) for j=0 through 35, and the replay uses exact integer products. This probability does not require independence of textual endpoints or of pair inclusion. The sampling unit is a distinct **pair**; there is no requirement that the pair sample be induced by a set of selected window starts, or look like an actual chapter or manuscript folio. It contrasts with both start-selection experiments in C407 and C454.

| Manuscript opportunity budget only | m | Known reference exact repeat detection | Known reference one-slot variant detection |
| --- | ---: | ---: | ---: |
| Strict H, same-number disjoint | 12 | 0.000786% | 0.028306% |
| Strict V, same-number disjoint | 16 | 0.001049% | 0.037740% |
| Padding H, same-number disjoint | 27 | 0.001769% | 0.063678% |
| Padding V, same-number disjoint | 54 | 0.003539% | 0.127317% |
| Strict H, all numbers excluding the overlap stratum | 1,753 | 0.114878% | 4.053587% |
| Strict V, all numbers excluding the overlap stratum | 3,059 | 0.200463% | 6.969241% |
| Padding H, all numbers excluding the overlap stratum | 4,430 | 0.290308% | 9.937296% |
| Padding V, all numbers excluding the overlap stratum | 6,384 | 0.418358% | 14.008912% |

Percentages here are rounded, and the exact reduced fractions are included in the replay output. In particular the absence of detection among a small number of tested locations can be quite unsurprising even for a fixed known edition with real repeated language. This statement is about the stated mathematical experiment only. It neither estimates the unknown manuscript's recurrence, decodes a word, establishes which reference text matches it, nor adjusts for how surviving transcription records were actually chosen. No original passages, coordinates or individual words are present.
