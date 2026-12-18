# C319–C321: one uncertain slot does not recover a whole label, and the records are not independent votes

A narrow sensitivity check on the legacy [f75r historical file](https://voynich.nu/q13/f075r_tr.txt) still finds **no complete L entry copied into the admissible P fragments**, even allowing one printed exclamation mark either to disappear or to stand for one letter. Separately, both of the isolated one-slot agreements on f68 have the **same** direction: a marked V spelling and an unmarked H spelling. No new original glyph, label referent or translation follows.

## f75r: one mark, two explicit scenarios (C319-A)

This follow-up came after the strict no-match result in C309/C310. Use H and V separately, with the same seven numbered L records, 46 main P openings and their owned continuation fragments. An L entry must be complete clean lowercase dot-separated writing terminated by equals; unaccepted entries are missing. P words need literal dots on both sides on the same physical fragment. Comments are barriers and words across wraps are not joined. A potential window now has **exactly one** exclamation mark in total, an otherwise lowercase spelling, and at least one ordinary letter in the affected word. Scenario D drops that one mark; scenario W holds it at its position as one unspecified letter. All other letters and word boundaries must agree with the complete query. Neither scenario is declared the correct historical convention.

| Query set | Admitted L queries | Noisy P windows of same word count, across queries | Compatible word-length vectors: D / W | Exact after D / W |
| --- | ---: | ---: | ---: | ---: |
| H, one word | 4 | 104 | 8 / 24 | 0 / 0 |
| H, multiple words | 2 | 74 | 2 / 2 | 0 / 0 |
| V, one word | 4 | 92 | 4 / 32 | 0 / 0 |
| V, multiple words | 3 | 105 | 3 / 5 | 0 / 0 |

Window totals count opportunities for each query, not independent P fragments. The requested corroboration in clean C or F writing at the **same numbered P record** had no conditional hit to validate. Its denominator is zero: C and F did not disprove a candidate. Multiple marks, impure boundaries and text outside the screened fragments were not recovered or ruled out. The historical group's relation to the seven short lines described in the modern catalogue is still not established item by item.

## What do the historical section headers say about the witnesses? (C320-P)

These are published source credits, not conclusions inferred from letter similarity:

- **f75r P:** the header credits V to John Grove and explicitly notes that the compiler restored some forms based on other versions. It does not say that any particular alignment mark or C311/C312 comparison was changed in that way.
- **f75r L:** U is credited to J. Stolfi from a scan, V to Grove, who posted the transcription to the Voynich list. This is a different section from P. The P revision statement cannot automatically be assigned to individual L entries.
- **f68r1 S and f68r3 X:** the headers credit U to Stolfi from a scan and V to Grove. **f68r2 S** also credits R to Roe working from British Library microfilm. See the discrete [r1](https://www.voynich.nu/q09/f068r1_tr.txt), [r2](https://www.voynich.nu/q09/f068r2_tr.txt), and [r3](https://www.voynich.nu/q09/f068r3_tr.txt) files.

The absence of an H or F attribution in these local header lines is not evidence about all documentation elsewhere. A particular editor or source can contribute information, yet that does not make every pair an independent reading of the original ink. An attribution to a different person is not a blinded independent test of meaning.

## f68: which witness supplied the unmarked comparison? (C321-P)

Use the C315 fixed 63 individual-star positions, excluding both f68r3.X.1 and X.2. The fourteen same-position marked/clean witness pairs all have equal length. Of **four V-marked/H-clean** comparisons, two match on all other letter positions. The remaining **ten comparisons** in the other eight observed witness directions have no such fit. These are descriptive counts after C315, not probabilities or proof that one editor is correct. The two positive positions are on different panels of one leaf; both use the same marked/clean witness direction and have only one compatible clean witness each.

## Offline reproduction

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

The replay checks canonical source digests for P openings/owned fragments and L queries on f75r, selected provenance comments in the four files, and C315's admissible marked or clean historical star records. Its provenance parser verifies specified header statements, not every source in the manuscript's historical transmission. C319 class arrays = [eligible L, queries with D, D windows, queries with W, W windows, token-count opportunities, D-length opportunities, W-length opportunities]. Corroboration arrays = [no C/F, C only, F only, both] for actual hits. C321 directional arrays = [pairs, equal length, actual one-slot fit]; the arrow points from the marked to the clean witness. No source words, figures or manuscript transcriptions are distributed. The wrapper was tested with in-memory filesystem/hash/stdout adapters, not a newly launched shell.
