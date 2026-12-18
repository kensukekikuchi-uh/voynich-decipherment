# C906–C910: which matching rules distinguish the two illustrative star names?

C896–C905 describes two recorded f68r shapes, P+x and P+y. P has four different glyphs; x repeats one of them and y is a fifth. The repeat coordinate and a true common historical spelling are unknown. The illustrative Latinized strings `taurus` and `pleiades` show how specified matching rules behave; they are not asserted to be historical spellings, translations, or a scholar's exact proposal.

## C906: mandatory opposite directions change the exact omission problem

Use a common dictionary mapping different glyphs to different positive strings of length one or two. Omit original positions separately in the two distinct recorded forms, retaining nonempty sequences. Reverse only the retained source glyph order when specified, not the inside of a codeword; neither circular shifts nor any further edits are allowed.

For each nonempty retained-position set and each permitted direction, enumerate all one-/two-character partitions of the example target. A fit requires compatible bindings and different codewords for different glyphs in the two views together. A source glyph completely unqueried by the two retained strings is unconstrained: its codeword can be chosen outside the used set. These minima count deleted positions across the two normalized forms, not historical mistakes or two independently correct readings.

| Illustrative target | Same direction, j=1/2/3/4 | Mandatory opposite directions, j=1/2/3/4 |
| --- | --- | --- |
| `taurus` | 2 / 2 / 2 / 2 | 3 / 3 / 3 / impossible |
| `pleiades` | 2 / 2 / 2 / 2 | impossible / impossible / impossible / impossible |

The old two-omission construction allows the same direction. It does not imply that two omissions are sufficient under a mandatory direction flip. An impossible cell is restricted to that exact literal and model.

## C907–C909: an arbitrary-order exact test, and a prefilter that can still fail

Allow any ordering of the original source glyphs, but no omission or rewriting, with the same bounded, distinct positive codewords. An exact partition of the target into five codewords must use four different chunks and one repeat for H/U, and five different chunks for V. Full compatibility holds exactly when the set of four from some H partition is a subset of the set of five from some V partition. Assign the repeated chunk to x, the other three to the other prefix sources, and the remaining V chunk to y. The prefix coordinate j does not constrain this artificial order-free contract.

Subtracting the output-character multiset of the four common source glyphs implies that the two different terminal codewords are anagrams. Thus a necessary prefilter is two disjoint occurrences of a repeated block of length at least two, plus at least one different anagram of that block somewhere. At target length seven the doubled block must be exactly two characters, and the three other common codewords must be three different single characters. Hence with only two possible output characters the minimum is eight (the C901 example attains it), whereas with three output characters a seven-character example works.

The repeated-substring and anagram prefilter does not determine compatibility. The artificial string `aaababc` has two disjoint `ab` occurrences and a `ba`, and at cap two it has two H-shaped and five V-shaped partitions. Yet none of their sets has the required inclusion. No actual manuscript target was searched with this prefilter.

## C910: the ranking by raw count changes with the repair rule

At a fixed common direction and code cap two, count the different partitions into distinct chunks, not the possible values of any omitted glyph or complete codebooks:

| Illustrative target | Omit both terminal positions: four different chunks | Harmonize to the all-distinct V-shaped form: five different chunks |
| --- | ---: | ---: |
| `taurus` | 6 | 4 |
| `pleiades` | 1 | 10 |

The rankings are opposite. Neither count is a probability, nor evidence that one referent is correct. Selecting an editorial variant after seeing these counts cannot authenticate the disputed historical glyph.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c896-terminal-codeword-contracts/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

Use only the fixed anonymous prior aggregate, the illustrative strings, and small artificial patterns. There is no source transcription, image, historical target, or semantic result.
