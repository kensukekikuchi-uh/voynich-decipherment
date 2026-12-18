# C385–C390: can four attractive word matches survive additional constraints?

Four identical H/V one-word entries of f75r can be made to match thousands of four-word lists from a broad comparison vocabulary. Each compatible four-word list admits a map shared by its own four words. Neither extra entry could be scored with the fitted maps unchanged; after permitting new letter assignments, neither matched a contiguous window under the separate extension rule. This is a chance-match stress test using a Latin herbal reference without verified manuscript pairings, not a claim that the two works are linked or that a historical relationship has been excluded.

## Inputs and fixed rules

Replay with `node replay.cjs F75R MACER_JSON`. Provide the [fixed historical f75r file](https://voynich.nu/q13/f075r_tr.txt), verified by its canonical H/V P/L records, and the [pinned Macer JSON](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json), verified against the exact edition bytes. The program makes no network or file changes and prints only aggregates. The reference parser removes the editorial footer and first body token, then uses the remaining 13,901 normalized body tokens in 77 chapters. Nothing is reconstructed from unreadable manuscript characters or from images.

For the f75r cohort, remove simple editorial comments and synchronization padding `!` in otherwise eligible complete L entries. Keep the same numbered, wholly matching H/V spellings; freeze ascending L order and treat the four one-word entries as fit slots and two other multiword entries as withheld from the fit. The shared cohort was independently verified unchanged if L padding is not removed. No object identification or translation is presumed.

Use a fixed injection from observed source symbols to Latin letters, with no edits, no erasures, and arbitrary reordering **within each word**. A glyph's ordered vector of multiplicities across the four word slots acts as its signature. Compatibility requires equality of the multiset of nonzero vectors. Characters with identical vectors can be assigned in any permutation. The target pool is normalized **body types**, not chapter titles, sorted by SHA-256 of the fixed prefix `C385-reference-order-v1:` plus the type (lexicographic tie break); test nested prefixes. Each exact fit uses four different literal types.

## Arbitrary vocabulary fit and the number of keys (C385/C386)

| Pool types | 76 | 152 | 304 | 608 | 1216 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exact ordered four-type fits | 0 | 1 | 19 | 387 | 4121 |

At 1216 there are 3705 distinct ordered tuples of within-word letter bags (some distinct spellings give the same bags). Eight nonzero source signature classes leave 12 possible active-symbol maps per tuple, hence **44,460 distinct active-symbol maps**. A fixed active map deterministically yields one ordered tuple of bags, so the sets of maps for distinct bag tuples are disjoint. That is a measure of ambiguity, not a sample of gold alternatives.

## Withheld entries: exposure and a separate extension test (C387/C388)

Neither of the two withheld entries is fully exposed by the fitted active alphabet. There are four occurrences of unseen symbols across them. **No strict fixed-key holdout was scorable**; this is neither a success nor a scored failure.

Separately, allow assignments for the unseen symbols, preserving the entire fitted map and the global injection. For each of the two entries, search all 13,824 adjacent two-token windows of the reference, without crossing a chapter. In the replay output order, seventeen and seven windows match the respective whole-phrase character count vectors (over both word slots), not merely the two words’ individual repeat shapes, before enforcing the fitted map. These are counts of positions, not distinct bags (eleven and seven) or phrase-only maps (1584 and 42). None extends any of the 44,460 fitted active maps even for one entry. This permissive after-the-fact compatibility test is not a blind translation or a test of other window definitions.

## Order restriction for the four fitted entries (C389/C390)

In ascending L order and in the reverse order, check in-chapter four-token positional sequences. Contiguous windows number 13,670 per direction; among them none fits even the four separate word-multiplicity shapes. If the distance between successive tokens can be 1, 2 or 3 (including contiguous), there are 362,853 windows per direction. Twenty-two forward and ten reverse windows fit the local shapes, none a common exact map.

For those locally eligible windows only, score the minimum equal-length letter replacements under one shared injective map with arbitrary within-word order. Maximize the retained occurrences over a weighted assignment of the two active alphabets, with zero-overlap dummy columns or rows to equalize their sizes. The minimum is three replacements in each direction; none needs only one or two. Contiguous has no eligible window, so its edit minimum and edit threshold counts are undefined. These negatives are limited to this reference, short cohort, and fixed geometry. They do not establish a writing system, reading, or translation.

All aggregate branches were independently reimplemented and replayed on the fixed inputs. Research releases only the program, aggregates, and digests, not the input files, literal vocabulary, fitted letter maps, or positions of candidate words.
