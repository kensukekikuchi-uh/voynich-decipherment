# C353–C360: an editorial filler is not an unread manuscript letter

**The historical format docs treat `!` as synchronization padding, not a glyph to fill.** Removing that padding under the documented-family reading exposes 28 more body-word positions in H and 23 in V on f75r, but still no exact complete L-to-P repeat. On f68r it makes four comparisons with identical letters and different spacing testable; all four have a boundary in only one witness, so a one-letter movement of a shared boundary is still untested.

## What the compiler says, and which release that covers

The four held source files' own `#` comments do not explicitly define the mark (C353; 494 hash-comment lines, including headings/empty comment lines, inspected, no literal or named `!` mention). Independently, [Stolfi's 1997 description of Landini's editorial notation](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/encodings/landini-marks.html) labels `!` a filler for alignment between versions; it can balance editorial matter or different lengths of an encoding, and can be removed in a clean representation. The same table distinguishes `%`, which marks a character or space present in another layer and absent in this one, and calls for an individual decision. Neither determines an ink feature by itself.

[Stolfi's EVA 1.6e6 release explanation, last edited 29 December 1998](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/) documents inserting `!` (occasionally also `%`) to align editions vertically, taking H from Takahashi with aligned line numbers, and commenting page headers with `##` in its file-per-text-unit distribution. The four public panel files already held for this research have that heading style, numbered witness codes and late-1998 editing metadata. This is documentary evidence of a **compatible format family**, not byte-for-byte identification of an archived release. The author archive and images were not fetched. Do not assume that unrelated EVA, IVTFF or other versions encode punctuation identically.

Earlier C311–C316 ask what would happen **if** a bang occupied one unknown letter. This gives a testable offset comparison, not the editor's documented interpretation. Here remove bang padding only inside an otherwise lowercase letter-bearing token, keep the dots and literal word order, and leave `%`, other marks and malformed segments unresolved. Preserve the previous C310 ownership rule, physical-fragment boundaries and brace sentinels for the f75r P body. Use the same complete L/S/X record rules for the separate short records. Nothing is filled from an image or inferred as a missing letter.

## f75r: two ways of judging the same cleanup (C357/C358)

Use the established [f75r historical file](https://voynich.nu/q13/f075r_tr.txt) alone. In each H/V record, plot the number of admitted L entries and eligible P words before and after deleting fillers. The legacy L group is not automatically the current catalogue's seven ring lines on an item-by-item basis.

| Witness | Eligible P words, strict → cleaned | Complete usable L, strict → cleaned | Cleaned L queries with same-length P vector | Any entire L phrase matches? |
| --- | ---: | ---: | ---: | --- |
| H | 232 → 260 | 6 → 7 | 7 | No |
| V | 262 → 285 | 7 → 7 | 7 | No |

Cleaned, all seven L records are jointly usable, six agree exactly across H and V (the additional jointly usable pair disagrees). Testing only those six shared labels against the same-numbered same-spelling P tuples present in both H and V still finds no whole-label match. Five of those six at least have the matching constituent word lengths. This is sampled recurrence in legacy writing, not evidence that a particular pictured person or object has no label.

Four-word row lookup illustrates the difference between a *fixed* query and a changed sample:

| Direction | Original query count | Candidate target windows, strict → cleaned | Correct row from original query set, strict → cleaned | Rechoosing first cleaned query, correct / admitted |
| --- | ---: | ---: | ---: | ---: |
| H→V | 22 | 80 → 115 | 18 → 18 | 22 / 33 |
| V→H | 28 | 61 → 96 | 16 → 16 | 19 / 35 |

With original queries fixed, V→H now has a usable same-numbered target window in 26 instead of 22 rows, but no extra correct row. The final column selects from additional eligible source positions and can change the first window; it is not a paired improvement in existing queries. At lengths 2, 3, 4 and 10, no additional true row is recovered by cleaning target windows **alone** with the frozen strict queries, although there is one extra V→H wrong row at two words. Historic numeric row labels are not independent identifications of original written units.

## f68r: additional admissibility exposes space disagreements (C359/C360)

Use the same [r1](https://www.voynich.nu/q09/f068r1_tr.txt), [r2](https://www.voynich.nu/q09/f068r2_tr.txt), and [r3](https://www.voynich.nu/q09/f068r3_tr.txt) segments. Preserve the 63 fixed individual-star S/X positions (exclude r3 X.1 and X.2 from all comparators; use X.1 V only as the previously pinned candidate check). For each site compare all unordered pairs of admissible witness records. An exact label includes word boundaries; a dots-only difference has the same concatenated letters but different actual dot positions.

| Cohort | Admissible pairs | Identical including dots | Dots-only difference | Different letters |
| --- | ---: | ---: | ---: | ---: |
| Both already strict | 200 | 151 | 0 | 49 |
| Newly admissible after padding deletion | 39 | 8 | 4 | 27 |

Positions with at least two eligible records increase from **50 to 63**. The four newly admitted dots-only pairs occur at three numbered positions, one per panel. All are “no dot vs one dot”; neither witness pair has a single dot on **both** sides. Thus C297's one-letter-versus-longer-boundary-movement question remains **untestable**, even though padding removal exposes examples of different editorial division.

In cleaned V the pinned five-letter candidate still matches none of the **63 other labels**. All 63 other admitted spellings (and the target) are still singletons, so neither exact recurrence nor rarity distinguishes the candidate's meaning on this sheet.

## Offline reproduction

From this directory in Bash, with Node.js 18+ and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

The replay pins canonical relevant H/V f75r numbered entries and fragments, relevant f68r star-label records with their ordinal and witness, and the single target V entry anchored by its canonical whole-panel record set. No digest of an individual short word is emitted or required. C357 counts whole phrase opportunities and matches; C358 reports candidate rows, separating original A, target-cleaned B and reselected C; C359 arrays are [all pairs, exact, dots-only, different letters]; C360 additionally tests boundary counts. The wrapper ran through in-memory file/hash/stdout adapters. These files do not contain original images, legacy letter strings, transcripts, proposed readings, or alignment keys.
