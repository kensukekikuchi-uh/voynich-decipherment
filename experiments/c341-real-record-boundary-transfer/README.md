# C341–C342: transferring four words between real f75r transcription records

**A single boundary repair recovers none of the missing four-word matches in these historical records.** Allowing one spelling replacement under a very permissive character-renaming comparison raises correct row retrieval from **18 to 21 of 22** in H→V and **16 to 18 of 22** in V→H. This is recovery of a *numbered text locus*, not a word's meaning, an original-letter choice, or a reading of the page.

## Test actual recorded differences, not planted ones

[C339](../c339-known-text-boundary-calibration/README.md) used a positive control in a known Latin edition: same-phrase lookup after a planted one-letter boundary change. Here use the actual [legacy f75r page](https://voynich.nu/q13/f075r_tr.txt), in its two historical representations H and V. Treat the 46 numbered P records in each as positions. A P opening owns following nonempty, noncomment physical fragments until any header, blank line or comment; a word must have dots on both sides in one fragment. Comments are nonword barriers, and uncertain strings or wraps cannot be crossed.

For a source row, choose the **first** eligible 2-, 3-, 4- or 10-word window. Search all eligible windows of that length in the other record, without favouring the corresponding row. A positive is at the *same numeric locus*, not a known semantic counterpart. Report eligibility of that target row separately: if it has no eligible window, its miss cannot be used to refute a match.

Compare literal whole sequences (L), exact ordered word-bag incidence under a single injective character relabeling scoped **to a window** (E), E or one boundary repair in the query (S), and E or erasing the same one boundary in both sequences (M). Count distinct candidate rows rather than different windows within one row.

| Query length | Direction | Queries / corresponding rows exposed | Same-row hits L / E / S / M | Wrong-row candidates L / E / S / M |
| --- | --- | ---: | ---: | ---: |
| 2 | H→V | 44 / 44 | 39 / 40 / 40 / 40 | 6 / 39 / 85 / 162 |
| 2 | V→H | 45 / 44 | 30 / 31 / 31 / 31 | 5 / 33 / 79 / 137 |
| 3 | H→V | 31 / 31 | 28 / 28 / 28 / 28 | 0 / 0 / 0 / 3 |
| 3 | V→H | 35 / 31 | 23 / 23 / 23 / 23 | 0 / 0 / 0 / 2 |
| 4 | H→V | 22 / 22 | 18 / 18 / 18 / 18 | 0 / 0 / 0 / 0 |
| 4 | V→H | 28 / 22 | 16 / 16 / 16 / 16 | 0 / 0 / 0 / 0 |
| 10 | Both, per direction | 1 / 1 | 1 / 1 / 1 / 1 | 0 / 0 / 0 / 0 |

The two-word relaxation adds one correct row per direction relative to literal matching, but substantially more wrong row candidates: moving or erasing one boundary added **no** correct row over incidence alone. Three words show no real gain, and a one-boundary merge adds rival rows. Four-word exact same-row hits were all unique, but strict, repaired and merged incidence did no better than literal lookup. Ten words are underexposed: the two directions operate on the same single numbered P locus, not independent successes.

## Fixed four-word sensitivity to one spelling change (C342-H)

Do not increase the edit budget for each miss. Check the same initial four-word queries and full candidate set while limiting the difference to at most **one character substitution** after fitting a single injective symbol map within the window (possibly with target padding for an unmatched source symbol). Among length-compatible groups, compute the exact minimum substitutions by weighted matching: for each possible letter pair, sum how many can be retained across the corresponding groups. Within each word, or merged word pair, its character order is unrestricted. Compare unchanged four-group boundaries (E1), and E1 or deleting the same one boundary on both sides (M1). Zero-substitution variants recover exactly E and M above.

| Direction | All source queries | True row with any eligible target four words | True row with equal length vector, intact or after merging | Correct row, 0 → ≤1 substitution | Wrong rows at ≤1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| H→V | 22 | 22 | 22 | 18 → 21 | 0 |
| V→H | 28 | 22 | 19 | 16 → 18 | 0 |

All resulting correct rows were unique within the same sample. M1 produced the same correct counts as E1. Thus allowing a character replacement had an effect here; boundary flexibility alone did not. This condition is a matching sensitivity bound, not independent attribution of an erroneous manuscript glyph. Some V forms were restored with reference to other historical versions, as recorded by the compiler; this table does not identify which ones. A separate mapping is optimized for each query, candidate window and boundary setting, even when testing alternatives for the same query. No common mapping was trained across rows, and no test on manuscript meanings, original shapes, or unseen pages is claimed.

## Offline reproduction

In Bash with Node.js 18+ and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" | diff - expected.jsonl
```

The expected canonical digest pins H/V numbered openings and owned physical fragments. C341 per-method arrays and C342 arrays = [unique true row, true plus rival rows, wrong only, empty, summed wrong row candidates]. They are reported for the full admitted source set and the subset with an admissible same-numbered target window. The wrapper ran in memory via file/hash/stdout adapters. No source text, location-specific matches, images, symbol assignments or translations are distributed.
