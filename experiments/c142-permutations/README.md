# C142-T | Would different character links work just as well?

**The eight true character identities from the two published Chinese items gave no segmentation advantage in this test.** With a cap of 12 letters per non-marker slot, they could not all use identical spellings. Yet 23,019 of the 40,320 assignments of the eight slots allowed all eight links in every transcription. Being able to match seven after relaxing one link, as in [C140-W](../c140-width/), is not strong evidence for the actual correspondence.

## What is being changed?

Keep the two Han examples, the same eight character positions on each side, and all other constraints from [C139-J](../c139-joint/README.md). Number both sides in the same character order. The identity assignment requires literal spelling equality for each of the eight characters shared once by each example. A reassignment changes which of the eight positions in the bee passage is paired with each position in the rooster passage. It does not change any manuscript letters, positions in the source, or the marker layout. Test all 8! permutations, including identity. No words are required to retain the supplied transcription boundaries. In ALL, the **same** assignments or omitted link must work in all transcriptions; actual letter boundaries may differ.

Rank first by feasibility with all eight, then by the number of different single links that can be dropped to make the remaining seven jointly feasible. Both occurrences of a dropped link become independent nonempty slots. The identity has two such choices at cap 12, and one at cap 8, across all three files. Having all eight deletion options available is necessary but not sufficient to certify full feasibility.

|Cap 12|All eight feasible|Strictly better than identity|Tied including identity|At least as good|
|---|---:|---:|---:|---:|
|ZL|23,587|36,453|3,633|40,086|
|IT|23,804|35,871|4,095|39,966|
|RF|23,253|35,961|3,991|39,952|
|ALL|23,019|35,797|4,131|39,928|

None reached the predeclared top 5% counting all ties (2,016 assignments). A stricter cap of 8 gives a markedly different comparison: 3,977 in ALL are at least as good, still outside 5%; no assignment admits all eight across the files. The ALL full-feasibility counts at caps 39, 40 and 361 are 38,430, 39,150 and 39,396.

## Exact check

For each possible link, enumerate all equal interval pairs satisfying the width cap and leaving room for the preceding and following slots. For any two retained links within the same marker gap of either text, require the intervening letters to fit the exact number of slots at widths 1 through the cap. These constraints are necessary, and sufficient by filling the free intervals between consecutive retained links. A finite-domain search intersects interval-index masks and branches on a smallest remaining domain; identical future domains are equivalent. An independent implementation reproduced both the earlier C139 results and the new complete assignment digests and counts.

This is a retrospective diagnostic of two examples chosen with knowledge of their texts. Permutations are deterministic controls, not exchangeable samples for a statistical test. A character could in fact have alternative spellings; the analysis tests the consequences of imposing literal identity, not all proposed encodings. It does not translate anything.

## Replay and output

From this directory using Python 3.10+ and the sibling dependencies from C139-J:
- `python3 -I -B assignments.py --toys` checks 5,642 assertions against direct segmentation on small cases.
- `python3 -I -B assignments.py --aggregates` checks the published ledger and gate.
- `python3 -I -B assignments.py IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE` runs the full test on authorized local inputs. No downloads or writes. The research runs were in memory; this packaged filesystem adapter is separate.

Line one of expected.jsonl holds the two earlier C139-J commitments. In line two each aggregate gives the digest of all 40,320 rows, identity summary, five feasibility totals, and two omission summaries (caps 8 and 12). A row before hashing consists of feasibility flags in cap order 8, 12, 39, 40, 361, then two omission masks in rooster order (first link in low bit). The identity summary here gives only the respective **counts** of set bits. An omission summary gives the histogram 0–8, identity count, strictly higher and equal counts using omissions only, then strictly better and tied counts using the two-part rank. Digests use compact ASCII JSON with sorted keys and final LF. No individual links, interval data, manuscript letters or source strings are included.
