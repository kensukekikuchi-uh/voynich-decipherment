# C862–C865: anonymous length and overlap constraints on the two withheld f75r phrases

C379/C380 and C385/C388 use the same fixed H/V P/L canonical page projection, with matching SHA-256 `371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d`. The C379 cohort audit confirmed that strict L and internal synchronization-padding removal give exactly the same six shared numbered entries, not just the same number. This check concerns the **two multiword** entries, not the four singles in C858 or any P prose. There are four word slots, 17 positions and nine within-word trigram positions. There can be no one-letter slot, because otherwise the trigram count would be greater than 17−2×4. Both entries have two words. C380's distinct within-word permutations sum to 402 over the four slots. Neither original replay is executed and no original slot order, letters or addresses are accessed or reconstructed.

## C862: identify the anonymous exchangeable classes

C388's scored rows contain 11 and 7 distinct ordered target-bag tuples, with 1,584 and 42 phrase-only injective maps respectively. The replay builds the full two-slot character-count vectors and enumerates all permutations within each equal-signature class, without hitting its map cap. These are therefore 144 and six maps **per** bag; the aggregate rows are sorted and do not give physical entry order. The count-vector encoding cannot alias at base sixteen: if all four words have length at least two and total 17, any single word has length at most eleven, and matched candidates have the same lengths.

The only non-singleton factorizations of 144 as a product of factorials are 3!×4! and 2!×2!×3!×3!. The second case needs at least 14 positions: only two distinct signatures can have profile weight one, so assign those to the larger classes and assign weight at least two to the other two. That path leaves at most three of 17 letters for the other two-word phrase, impossible. The high-map phrase therefore has one size-three and one size-four class plus any singletons. The other phrase has one size-three class plus any singletons.

## C863: only two anonymous length splits survive

Enumerate unordered four-tuples of multiplicity partitions with lengths at least two, total 17, and sum of permutations 402. Enumerate every two-plus-two split of each template, and every way that a type in one word can also occur in the other word of the phrase. A candidate survives only if its two-slot class factorials multiply to 144 and six in the respective phrases. Only one word template passes. The two allowed splits, with each phrase's word lengths listed without physical order, are:

| High-map phrase | Low-map phrase | Shared distinct glyphs within the high-map pair | Shared within the low-map pair |
| --- | --- | --- | --- |
| 3 and 4 (total 7) | 4 and 6 (total 10) | 0 | 1 or 2 |
| 3 and 6 (total 9) | 4 and 4 (total 8) | 0 | 1 |

In the high-map phrase the length-three word consists of the three-class members once each. The other word has the four-class members once each; a length-six version contains one additional distinct glyph twice. The low-map phrase has six or seven distinct types in the first split, and six in the second. The tabulated profile arrangements are anonymous mathematical possibilities, not recovered readings. The two total lengths are necessarily different. This gives a length-only reason for the previously noted disjoint eligible-window sets, without implying independent positions.

## C864: an independent aligned answer would need both words to select a map within a known bag

Starting from all 144 within-bag keys without either class already resolved, the exchangeable classes occur in separate words in either high-map split. At least two distinct values in the size-three class and three in the size-four class would have to be observed at independently fixed corresponding positions to remove the within-bag ambiguity. A single word cannot settle both classes. A shortest contiguous read across the boundary includes two letters of the three-letter word and as far as the third class-member from the boundary in the other word. Counting letters only, its length is exactly five for the shorter split and five, six or seven for the longer split, according to the positions of the repeated extra type. No such ordered answer or word boundary is newly verified. This supplemental ordered correspondence would constrain a known bag, not follow from the old arbitrary-order fit.

## C865: a limited real candidate filter, not a reading

Under one fixed letter-to-letter injection with the admitted word split, the two words of a phrase share exactly as many distinct target symbols as source symbols. Thus a proposal that both multiword labels share a target letter within their own pair, or that neither pair does, is incompatible with this restricted model: exactly one pair shares at least one. The admitted tokenization and injection matter; arbitrary resegmentation, erasures or many-to-one mappings are not excluded.

The old aggregate also says both phrases contain at least one occurrence outside the fitted source inventory, with four such occurrences in total. Each phrase has at most three of them. The high-map phrase therefore contains at least four already exposed distinct symbols if its length is seven, or at least five if its length is nine. This does not identify which symbols, give them values, or improve the old joint exact extension outcome of zero for the fixed Latin contiguous comparison.

## Static replay and provenance

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c379-short-entry-letter-coverage/expected.jsonl ../c379-short-entry-letter-coverage/replay.cjs ../c385-lexicon-size-and-extension/expected.jsonl ../c385-lexicon-size-and-extension/replay.cjs > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The old files are used only as pinned anonymous aggregates and method metadata. There are no original spellings, phrase addresses, or manuscripts in these files. The inferred length and overlap constraints do not establish what either label says.
