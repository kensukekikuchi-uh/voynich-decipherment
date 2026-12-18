# C723–C726: what the old window counts imply about actual comparisons

Use only the frozen C341–C342 aggregate and its hash-pinned wrapper for the strict numbered P records of the two historical f75r editions, H and V. The latter documents first-window selection, but is not executed. The relevant sense of a run is a contiguous group of admitted pure words inside one owned fragment under the old rule. This is not a line read from paper. No labels, original strings, source data or physical correspondences are accessed.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c341-real-record-boundary-transfer/expected.jsonl ../c341-real-record-boundary-transfer/replay.cjs | diff - expected.jsonl
```

## C723: two long windows on each side, one numbered row

For ten-word queries the old denominator array in **both directions** is (one query row, one exposed matching number, two target windows, one target row). The first item is a row count, not the number of candidate windows in the corresponding edition. Both editions therefore have two eligible ten-word windows on the very same numbered row. Either one run of length eleven or two runs of length ten account for them; no run under this rule can be any longer. The earlier literal lookup shows each side's first ten-word query appears somewhere in the other's two windows at that number. Therefore there is at least one fully identical literal ten-word sequence shared under the editorial rule, but the first windows need not be equal. If those two first windows differ, each must equal the other's second window. There can be one or two distinct common literal ten-word sequences, represented by one, two or four pairs of matching window occurrences. Three matched occurrence pairs are not possible with two windows per side. These counts are different from independent observations: all occur in the same numbered row.

One equal ten-word span also gives equal shorter subwindows at the corresponding offsets in those specific two spans: seven pairs of four-word windows, for example. They may overlap and may repeat a spelling. This does not establish that an earlier first four-word query used one of them. The longest possible literal common run is ten or eleven, not necessarily eleven, and any eligible common longer run is ruled out by the parsed window counts. The unparsed manuscript and other normalizations are outside this bound.

## C724 and C726: an opportunity bound before choosing what to match

Let W(k) count all admitted length-k windows, before selecting the first one per row. Each maximal eligible run of length ell contributes max(0,ell-k+1). Thus W(k) minus W(k+1) counts runs of at least k, and the corresponding second difference counts runs of exactly k. From the old W(2), W(3) and W(4), there are exactly 21 and 19 length-two runs for H and V respectively, and 34 and 41 runs of length at least three. Do not confuse these run counts with the numbers of eligible numbered records.

The reported eligible row counts at lengths 2, 3, 4 and 10 also nest within each edition. A row eligible at 3 but not 4 needs a length-three run; a row eligible at 4 but not 10 needs some run of length four through nine. Preserve these constraints and both possible long-run configurations. The replay enumerates the anonymous run-length count profiles. In these profiles H has 9–12 length-three runs and V has 7–13. H has 22–25 runs of at least four and V has 28–34. The unreported five-word search would therefore have between 36 and 39 candidates in H and 46–52 in V, at least seven more in V. These ranges describe the reported length and eligibility constraints; they do not require every other archived candidate count to be feasible simultaneously, and they are not a newly executed five-word search. No cross-edition physical alignment is assumed.

## C725: long two-way retrieval does not settle which spans are first

If both sides have a single eleven-word run and their first ten-word windows differ, the forced swap of their two ten-word windows means the two runs alternate between two distinct word types with opposite phase. The adjacent-window equalities give equality of every pair of tokens two offsets apart. This is a conditional consequence of that much narrower architecture, not a finding of alternating words on f75r. It can coexist with no eleven-word exact match. If either side instead has two ten-word runs there is no such overlapping-window implication. Synthetic examples exercise both possibilities and include earlier four-word fragments which prevent either first short query from finding a match in the opposing row, despite exact common short windows later in their ten-word spans. These examples are not guesses at the actual text or a physical orientation.
