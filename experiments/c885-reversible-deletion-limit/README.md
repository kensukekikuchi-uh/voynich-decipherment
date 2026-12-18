# C885–C888: can a few skipped letters rescue reversible tiling under the fixed writing inventory?

Use the same anonymous f75r L word shapes, training size, held exposure and disjoint higher-map pair as C875–C879, and only the fixed fourteen writing units from the C290 method. The four training words are now assumed to tile both ways **exactly as they stand**. In the four held words one may delete characters at chosen original positions, retaining a nonempty subsequence per word, then try both orientations on the **same retained word**. There are no substitutions, insertions, cross-word tiles, arbitrary joins, or a different deletion pattern per direction. This is a mathematical lower-bound study, not an estimate of actual damaged letters or an assessment of which direction a scribe used.

## C885: an occurrence-level minimum conditional on the number of unseen types

The exact reversible training inventory contains eleven distinct glyphs, including all ten one-character units and one of the two restricted glyphs h/i. The other restricted glyph is the only type not in training that the fixed units can accept at all. The held words collectively have four out-of-training occurrences, representing u distinct types, with at least one such occurrence in each phrase. Every type outside the fixed unit alphabet must be deleted; this is a stronger condition than being unseen in training.

To keep an occurrence of the permitted restricted type in a reversible held word, its original word must already have at least two s or two n, respectively: deletion cannot make a type repeat. With at most one doubled type per word, a word whose own doubled type is the restricted glyph cannot keep it even once. There are only two doubled-type held words, so at most two of the four out-of-training occurrences can be kept. Also at least u−1 of them must be deleted since at most one distinct unseen type is permitted. If u=1 and that type is the permitted one, it cannot be present once in all four words: the higher-map phrase's two words have disjoint type sets. It must double in some word, leaving at most one slot where a novel occurrence could survive. If that sole type is not permitted, all four must be deleted. Thus the respective minimum lower bounds for u=1/2/3/4 are 3/2/2/3.

## C886: all four lower bounds are attainable in artificial profiles

Synthetic words preserve the anonymous training and held profiles, the two phrase factors and the novelty-occurrence margins, and are independently reversible in training. They include arbitrary symbols outside the fixed unit alphabet where required by the artificial case. Exhaust every nonempty retained subsequence of each original synthetic held word and check exact forward and reverse tilings by dynamic programming. The minima summed over the four held words attain 3/2/2/3. For u=2/3/4 the original synthetic held words need not be forward-tileable, and the proof does not assume that they already tile forward. These values are minima across admitted **anonymous shapes**, not measured minimal edits on the original labels.

## C887: if the original full set already tiles in one direction, the length split matters

Strengthen the antecedent to exact tiling forward on all original words as well as reversible training. C877 then forces the single unseen type to be i. In the high-nine/low-eight split, C877 gives two i occurrences in each phrase. The high pair is disjoint, forcing both i occurrences into its doubled word. In the low pair, placing i once in each word would require n in both words to tile forward, but that pair shares only one type. Its two i occurrences must therefore also be in the doubled word. None of those four occurrences can be made reversible by deletion, since no second n can be created. At least four deletions are required. In the high-seven/low-ten alternative the general lower bound is three. Synthetic forward-tileable cases attain both bounds. Selecting the exact correction counts says nothing about achievable phonetic values, and the physical length ordering of the two labels is unknown.

## C888: a single held word edit cannot fix the single-unseen-type case

If the sole new glyph is invalid entirely, all its four occurrences span multiple original words. If it is allowed, some held word doubles it. An edit confined to a different word leaves that doubled-type word non-reversible. Editing only the doubled-type word cannot help either: the other two novel occurrences either are both in another doubled word, or are in different words and at most one is in the only other held word with any doubled type. Thus at least two held words need edits. The synthetic three-deletion high-seven witness attains two changed words. No actual glyph was erased or claimed superfluous.

## Static replay

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c290-biological-word-coverage/replay.cjs ../c862-withheld-phrase-profile/expected.jsonl ../c875-fourteen-unit-direction-bound/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The older method is read only as hash-pinned metadata for the inventory. Dynamic programming and subsequence enumeration use only artificial strings built from anonymous patterns. Outputs give only counts. No historic recordings, images, glyph positions or translation pairs are obtained.
