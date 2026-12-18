# C896–C905: which output rules could reconcile the two historical star-label forms?

C808–C810 preserve the already audited anonymous f68r group-label shapes. Historical H and U contain the same complete form P+x; V contains P+y. P has four distinct symbols; x repeats one of them at an unknown ordinal j, and y is not in P. The recorded prefix is shared, not independently read from ink today. No source character, true prefix repeat position, astronomical referent, official translation or correct target word is established. This unit checks several **different** ways someone might try to make the two observed forms share one output.

## C896/C897: separate a common codeword, a globally silent type, and an omitted position

For one context-free letter-to-string map and the same linear direction, equality reduces to equality of the terminal codewords: cancel the shared prefix for the common forward direction, or the shared reversed-source suffix for the common reverse direction. This holds even with variable lengths, empty codewords, and a codebook that is not uniquely decipherable. Distinct terminal codewords cannot be rescued merely by abandoning fixed output length.

If the only allowable map is to retain a symbol literally or make its entire **type** silent, both x and y have to be silent. The occurrence of x inside P disappears as well. Two silent types are necessary and sufficient for equality, and the shared result then has three symbols, or fewer if other types are also silent. In contrast, allowing one separately selected **position** to be dropped in each form can retain all four prefix symbols. V must drop its fifth position because y is absent in the other form. H/U can drop its fifth position too, or its fourth only if the repeated x is adjacent at the end. The only deletion at the same ordinal in both forms is fifth/fifth. No ordinal is independently fixed in the historical record.

## C898: a future proposed target can be screened without an aligned spelling

For a proposed exact target string T, keep the same reading direction and let each positive codeword length be at most B. Do not require distinct source codewords here; agreement forces x and y to share one. If its length is L, the suffix of length L must also occur at a nonoverlapping earlier offset o, both measured in the common output. In zero-based indexing the exact feasibility conditions are

- 1 ≤ L ≤ B;
- j−1 ≤ o ≤ (j−1)B;
- 4−j ≤ |T|−o−2L ≤ (4−j)B;
- the substring of length L at o equals the suffix of length L.

They are sufficient as well: split the preceding part into j−1 positive pieces and the intervening part into 4−j positive pieces, each bounded by B. Assign those three pieces to the three different other source types. This does not assume target positions were known in advance. If silence is allowed, use zero as the lower bound on L and on each remaining piece length. An all-distinct T forces both x and y silent, so |T|≤3B is necessary and sufficient under that free silent model. For a five-letter all-distinct target and B=2, the retained codeword lengths would be 1,2,2 in some order. No T is supplied, selected, or validated here.

## C899/C900: distinct positive codewords and independent orders are a different problem

Now require all five source codewords to be nonempty and distinct. Same-direction fixed-end equality is impossible by C896. If the source glyph order may be reversed separately, the prefix-cancellation argument does not apply in the mixed direction. Reversing a source word means reversing its source-glyph order, **not** reversing each codeword's internal characters. The comparison still requires two literal output strings to match. The following minima are across all abstract codebooks, not any attested alphabet assignment or target length:

| Allowed order/phase | j=1 | j=2 | j=3 | j=4 |
| --- | ---: | ---: | ---: | ---: |
| Fixed ends, direction chosen separately | impossible | 10 | 8 | 9 |
| Circular cut per form, same direction | 8 | 9 | 9 | 8 |
| Circular cut and direction chosen separately | 7 | 8 | 8 | 7 |
| Arbitrary source order | 7 | 7 | 7 | 7 |

For the two circular rows, the same minima result whether cuts must be at source-symbol boundaries or arbitrary output phases are separately allowed. These contracts were checked separately, not treated as equivalent for other purposes. A code's ordinary linear unique decipherability is not a rule about unknown cuts inside outputs; no such extension is assumed here.

The finite test enumerates all positive lengths for the four prefix symbols at each hypothesized output size. Equal whole-output length forces both terminal codewords to have equal length. Equate every pair of aligned output-character positions in a union-find over codeword coordinates. If two equal-length source codewords are forced to share all their coordinates, reject. Otherwise injectively name the connected components in an unrestricted output alphabet; the abstract assignment witnesses feasibility. It gives exact lower and upper bounds at each searched length including the displayed minima. For j=1 with fixed ends and opposite directions, an equal-length terminal/first codeword appears at a compared end, forcing the terminal alias at any length. Under arbitrary reorder, subtracting the common prefix-symbol multiset makes the two terminal codewords anagrams. Distinct anagrams require at least length two, counted twice, plus three other positive lengths, giving seven. A toy order attains this bound for every j.

## C901: the short-code boundary case does not determine a decoding

At maximum codeword length two, fixed ends and either source direction, only j=3 with output length eight passes. Among 256 finite index/length/direction choices, two opposite-direction assignments pass; they are equivalent by swapping the two artificial output symbols and simultaneously reversing both orientations and the codeword internals for the other contract. The two resulting output repetition patterns are reverses of each other. This yields a conditional restriction on a putative eight-letter spelling: the minimum model uses exactly two different output symbols, not eight distinct letters. No actual spelling was tested.

In the minimal synthetic codebook every individual output letter and every adjacent pair in the eight-character output is a codeword. It has 34 segmentations, 10 using exactly five units. Those are alternative factorizations of the output, not ten historical interpretations, and the witness codebook is not uniquely decipherable.

## C902: a state-dependent trailer helps only if terminal outputs are prefix-compatible

Keep the same linear source direction and a deterministic common start. The prefix output is the same before the disputed input. Suppose that step emits distinct strings a,b, and an end-of-input rule can append trailers t_x,t_y without rewriting what was emitted. After cancellation, equality requires a·t_x=b·t_y, hence a,b must be prefix-comparable. If b=a·d, equality requires t_x=d·t_y and is attainable with freely chosen different trailers. This sufficiency assumes the terminal can leave two different post-terminal states with the indicated trailers; a fixed same trailer cannot rescue distinct emissions. Distinct same-length outputs and a prefix-free pair cannot be made equal at all by appending. This is a precise condition on an extension of C810, not an observed terminal state or an escape from noninjectivity of the **whole** map.

## C903/C904: two illustrative exact spellings, not historical identifications

C285–C288 distinguishes a tentative parent-constellation interpretation from a cluster interpretation. To show how the constraints would be used, take the illustrative exact strings `taurus` and `pleiades`. These are examples of names, **not** independently known historical readings or spellings and not a claim that an earlier scholar proposed those exact outputs.

With nonempty **distinct** codewords, even arbitrary order cannot make either exact target work. Subtract the output-character multiset of the four common source glyphs. The two different terminal codewords must be anagrams. Distinct anagrams require at least two different output characters in each codeword, and the codeword for x occurs twice in H/U. Thus at least two different characters must repeat in the target. Each illustrative spelling has only one repeating character type. Neither the astronomical referent itself nor a different spelling is ruled out. If instead x/y may share a codeword and the same fixed direction applies, their common codeword must be empty for these examples: their last (or first for common reversed source order) output character is unique, not repeatable by x. With an output-length cap of two per codeword, the three remaining prefix sources can spell the six-letter example but not the eight-letter one.

A different model permits individual original positions to be omitted, with a single common dictionary of distinct nonempty codewords of length at most two and the original ends otherwise retained. Each example needs at least two omissions in total across the two different forms, where the direction of each form can be chosen by the model. An unmodified H/U form would emit its repeated x at an endpoint, but both endpoints of either target are unique; so a single omission, if sufficient, would need to be in H/U. Deleting an x from H/U would make equality of output-character counts require an empty codeword for y. Deleting any other type from H/U would instead force the codeword for x to be as long as the sum of the removed type and y, at least two letters. Its two copies cannot fit a target with just one type repeated exactly twice. Finally, deleting both terminal positions retains the same four source symbols and permits literal chunks of lengths 2,2,1,1 or 2,2,2,2 respectively; a distinct codeword for the unused y is free. These are per-position examples, not evidence the observed glyphs were silent or excluded.

## C905: accepting the other recorded terminal can change the outcome without settling the text

As a separate candidate procedure, allow the disputed final glyph to be harmonized to one of the two already recorded forms. Then apply distinct nonempty codewords of maximum length two in the fixed word direction. Harmonizing to the H/U form cannot fit either illustrative literal: the endpoint codeword would occur again earlier, while the corresponding endpoint character of each example is unique. Harmonizing to the V form gives five different source characters, and both examples admit partitions into five different positive codewords of length at most two. The conclusion also holds when both source words are reversed, using a different codebook that assigns the five chunks in the reversed source-slot order. It does not assert that one codebook fits both directions or both illustrative targets. Selecting an existing variant based on this target property does not tell which terminal the source actually used, and does not distinguish the two candidate referents. It is not an independent correction.

## Static replay

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c808-shared-state-restrictions/expected.jsonl ../c808-shared-state-restrictions/README.md ../c287-seven-star-label/README.md > observed.jsonl
cmp observed.jsonl expected.jsonl
```

Input scope is the exact old anonymous result and the two associated prose files, used only as metadata. It contains no newly opened transcription or image. All comparisons and codebook assignments in this replay are artificial; none supplies a manuscript reading.
