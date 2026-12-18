# C306 and C308–C316: what repeated writing and alignment marks actually support on f75r

**At eight locally aligned positions in the legacy transcriptions, a one-slot placeholder is consistent with a doubled letter in record F. Relative to the F transcription, the two placements in that repeated letter cannot be distinguished. No original glyph is identified as missing.** All 22 fitting witness comparisons involve these eight positions; they are not 22 independent manuscript observations. Among 28 written disagreements at other tested positions, none shows the same single doubling. On a different folio, two fitted star-label comparisons give unique positions relative to one clean witness apiece and neither lies in a double-letter run. This identifies properties of these editorial comparisons, not an underlying glyph, language or general transcription rule.

## 1. Can a short separate entry be found verbatim in the ordinary writing?

The [Q13 catalogue, f75r](https://voynich.nu/q13/index.html) describes 46 ordinary lines in three paragraphs and seven short lines within a ring near the top. It does not tie them to named figures or instruments. The [legacy f75r file](https://voynich.nu/q13/f075r_tr.txt) has its own P group and a seven-item L group. Its heading calls the L items labels and makes a tentative remark about nymphs; **matching counts do not prove an item-by-item crosswalk with the catalogue's ring.** We compare the legacy groups internally, without a diagrammatic or semantic assignment.

C309 accepts a complete L entry only if it consists of lowercase words separated by single dots, with final equals, after trimming and removal of simple brace comments. Consider H and V separately. The initial P search uses the first physical line of each of 46 numbered P records. A usable P word must be bounded on both sides by a literal dot within the same physical fragment. Replace each balanced brace comment with a nonword sentinel, exclude any unbalanced fragment, and never bridge an uncertain word, row or witness. A hit requires the entire L word sequence with its boundaries, not a substring of some word.

C310 followed the initial no-match result. It also considers subsequent nonempty, noncomment physical fragments owned by the preceding P header; any header, comment or blank line resets previous ownership. Words in different fragments are **not** joined. This adds 21 fragments to each witness's 46 openings. We separately count all possible windows that also have the query's vector of constituent word lengths.

| Historical witness | Clean P words: openings + extra | Admitted L: 1 word / multiple | L queries with any same-length-vector window: 1 / multiple | L queries with any exact match |
| -- | --: | --: | --: | --: |
| H | 143 + 89 = 232 | 4 / 2 | 4 / 1 | 0 of 6 |
| V | 164 + 98 = 262 | 4 / 3 | 4 / 2 | 0 of 7 |

The six L entries admitted in both witnesses agree in full spelling at their six common positions. Among the multiword L entries only **3** H and **13** V length-matched P windows exist in total, counting opportunities separately for each query. This is not a full-page negative: missing words, outer fragments, uncertain text, untested renderings and paraphrase are outside the count. A failure to copy a string is not a failure to depict the same subject.

## 2. Does a literal exclamation mark denote a recoverable missing letter?

Treat `!` as an editorial mark whose interpretation is **tested**, not as manuscript ink. In the first physical line of each of 46 P records for H, C, F and V, select triples with clean, internally dot-bounded left and right words. The center must either be purely lowercase or have lowercase letters and one or more exclamation marks and nothing else. Compare the ordered flank pair only if it is unique among eligible triples in this numbered locus in each witness. C311 compares centers with **one already-clean witness and one marked witness**. No flank or second witness is repaired to generate a comparison.

- Removing every `!` gives equality in **0/32** eligible witness pairs, representing 11 distinct (locus, ordered flank) positions. This does not show that an editor did or did not use the mark for alignment.
- C312, a follow-up to that result, keeps the positions: 28/32 pairs have the same length when a mark counts as one slot; in **22/28** of them every unmarked letter agrees in position. These 22 come from eight of the nine same-length positions. All have **one** mark. In each case at least two placements of the mark among the same ordered clean letters give the same fit.
- The marked-to-clean directions for the 22 fits are H to F (8), C to F (6), and V to F (8). The unmarked form in these fits always comes from F; H, C and V do not give three independent confirmations of that form. Highlights by witness and repeat length are descriptive follow-ups to the pooled result.

C313 explains the ambiguity for one slot. Deleting position i or position j (i < j) in the same word yields the same residual string exactly when all letters from i through j are identical: comparing the positions between the two cuts forces each adjacent pair there equal, and conversely a deletion anywhere in a constant run yields the same string. Consequently a compatible one-slot deletion has exactly as many placements as the length of the identical-letter run at the chosen position. **All 22 observed fits lie in a run of exactly two identical transcription letters in F.** This proves neither the number of original ink strokes nor a sound value.

## 3. Does the same difference recur without the marks?

C314 was specified after the doubled-letter observation. Exclude the **entire** eleven (locus, ordered-flank) positions at which C311 compared a clean center with a marked one. At the remaining unique anchors compare two already-clean centers, without deleting marks to manufacture eligibility. There are 159 pairs at 48 positions: 131 identical, 28 different. The 28 inequalities at 12 positions include **zero** cases where deleting one letter from a run of exactly two equal letters in the longer center gives the shorter. This is an anchor-disjoint comparison on the same physical folio, not an independent manuscript. The notation itself may preferentially put alignment marks at precisely such differences, so this is **not** evidence that scribes never varied repeat length.

## 4. Can the double-letter result transfer to a different folio?

C315 uses the already held legacy [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt) and [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt) files. The 63 numbered **individual star** positions are externally fixed by the record number. Do not use the star group X.1 or its neighbouring curve X.2. On each numbered position compare a single-word record with exactly one bang and at least one ordinary letter to a different, fully clean one-word witness at the same position. Both must end in equals; simple brace comments are removed. These labelled positions do not use flanking words to establish alignment. Available witness codes and text type differ from f75r, and record F is not represented.

| f68 panel | Positions | Positions with a one-bang spelling | With a clean comparator | Eligible witness pairs | Fit in actual slot | Fit in an exact double run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| r1 | 29 | 5 | 3 | 6 | 1 | 0 |
| r2 | 24 | 4 | 3 | 7 | 1 | 0 |
| r3 | 10 | 4 | 1 | 1 | 0 | 0 |
| Total | 63 | 13 | 7 | 14 | 2 | 0 |

All 14 pairs have the same length including the marked slot. Only two have all other letters in agreement. In both fits, the clean letter at the slot forms a **run of length one**, so the one-deletion position is unique within that pair. This C316 run-length and corroboration diagnostic followed the initial counts. Each of the two fitting marked records has **only one** compatible clean witness, not two confirmations. Neither a uniquely aligned editorial pair nor the absence of a double-run fit here identifies the original manuscript glyph. The f75r double-run result did not repeat under this different folio's fixed test.

## Reproduce offline

In this directory, with Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

The program checks the three f68 canonical label-input digests (including admissible bang spellings), plus 385 physical f75r input lines and two canonical f75r source digests (H/V L and P plus owned P continuations; all four witnesses' P opening lines). H/C/F/V are literal source codes, not assumptions about independent scribes or editors. The C309 classes list [admitted L entries, entries with a match, number of matching P windows]. C310 class arrays contain [admitted L, L with a length opportunity, L with an exact hit, total length-matched windows, total exact windows]. C311 pairs are [eligible, equal after removal, unequal]. C312 arrays are [eligible, same length, observed slot mask fits, at least one mask fits, observed fits uniquely, observed fits nonuniquely]. C313 gives directions marked to clean and run sizes; C314 pairs are [all, identical, different, one double-letter change]. C315 sites = [total, single-bang available, clean comparator present for marked record, any actual fit, any exact double-run fit]; pairs = [eligible, equal length, actual fit, fit in exact double run, equality after removing the mark]. C316 siteRuns counts sites with fit runs of 1 / 2 / >=3, and markedSupport counts marked records with [some compatible clean comparator, at least two agreeing comparators, differing supplied letters]. Interrelated witness pairs are not votes or p-values. The wrapper was tested through in-memory filesystem/hash/stdout adapters, not a separately launched shell. No word strings, text transcriptions, images or proposed translations are distributed.
