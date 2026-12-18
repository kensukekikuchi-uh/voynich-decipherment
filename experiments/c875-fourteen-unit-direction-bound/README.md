# C875–C879: a direction constraint from the fixed fourteen writing units and the archived f75r label margins

The literal units are fixed by C290's already archived method: ten single ASCII letters plus the four printed multi-character units evaluated there. In that inventory the only letters that cannot stand alone are h and i; h is covered only as sh, and maximal i-runs require in or iin. The resulting alphabet has twelve types. This check borrows only the fixed unit inventory, not C290's running-prose denominators or any assumption that its P lines and the later L cohort are identical.

The separate fixed f75r L cohort used in C750–C756 and C862–C865 has six entries with eight word slots: four single training words and two two-word held entries. The training words have eleven distinct recorded glyph types. The held words contain four occurrences outside that inventory, at least one in each entry. Each word on this label cohort is either all distinct or has exactly one type doubled, with no larger multiplicity. Among the held four components only two have any repeat. These are previously archived anonymous constraints on normalized transcription, not measurements of new original material.

## C875: all words cannot be exactly tiled independently in both orientations

Here reversal means reversing the letters within each normalized word before applying the same finite set of units; no tiles cross a word boundary and no letters are skipped. If h is available in both orientations, every h must have s both before and after it. A reversible maximal i-run similarly needs n on both sides. Either condition makes a singleton-capable letter repeat. No word in this cohort can then contain a repeated h or i, nor both kinds at once, because that would introduce a second repeated type. An all-distinct word cannot carry either non-singleton at all.

If all four training words tile both ways, the eleven training types must be the ten singleton-capable symbols and one of h/i; only the training word with a doubled type can contain the restricted glyph. Covering the other words under the same inventory requires the single remaining letter type to account for all four out-of-training occurrences. It is the other of h/i. But two held words have no doubles, and each of the two doubled-type held words can supply at most one such glyph if it must tile both ways. Four cannot fit into those two available occurrences. Thus the six fixed entries cannot all tile reversibly under that model. This is not a direction decision for the manuscript or a disproof of all forward parses.

## C876: even allowing a direction choice per word restricts the novel type

If every word tiles in at least one of the two directions, there is exactly one new type, as the eleven training types are already present and the full tile alphabet has cardinality twelve. That new type accounts for all four out-of-training occurrences. In an exactly tiled word two h characters would require two s characters as well, violating the fixed one-doubled-type upper bound. If the new type were h, there would have to be one h in each of the four held words. This contradicts C863's independently reproduced fact that the two words in the higher-map phrase are disjoint in glyph types. In fact the unique new type must repeat in at least one held word even without naming it.

Thus h must be in the training inventory, and s must accompany it. Also n cannot be the new type: if n were absent from the training inventory, i would necessarily be present there and could not tile. The new type must be i or one of the eight singleton-capable letters other than s and n. This statement is conditional on full coverage of these eight words, not an observation that any one word passes.

## C877: if the training words tile both ways and every label tiles forward, which way can the held words behave?

Under that stronger antecedent the new type must be i. If the higher-map held phrase has seven letters, its all-distinct words contain one i occurrence and the other phrase contains three. The first therefore has a reverse failure at an all-distinct word, and one of the two words in the second contains at least two i occurrences, also incompatible with reverse under the shapes here. If the higher-map phrase has nine letters, the length-nine and length-eight phrases each have two occurrences of the new type under the archived profiles. In the lower phrase, sharing its doubled glyph with the all-distinct word would leave the two other local singletons in the same profile class, raising the observed factor from six to twelve. Thus no glyph in that phrase occurs more than twice; the length-nine phrase also has maximum total multiplicity two. In either phrase, two occurrences in one word force a reverse failure, and one in each includes that phrase's all-distinct word, which also forces a failure. Thus each held phrase then has at least one reverse failure.

A synthetic witness using the known A-only triple case and separate s and h positions gives full forward coverage, reversible training, and precisely one reverse failure per held phrase. It follows the fourteen-unit inventory, C755's anonymous training shapes and profile symmetry constraints, and the 9/8 held shapes, overlap, factorial products and exposure counts. It does not reproduce the original page or its experimental target dictionary.

## C878 and C879: why this does not reject complete forward coverage

A second synthetic construction uses a compatible training profile whose exchangeable pair appears in just one of the three B slots. Assign h and i to that pair with its required neighbors s and n in that slot. All remaining training slots and all held words use just singleton-capable letters. The sole new type is an artificial singleton-capable symbol other than s or n, and the held shape and exposure constraints are kept. Exact dynamic-programming tiling shows complete forward coverage with exactly one reverse failure (the special training B slot). The same construction works for any of the eight permitted singleton alternatives by permuting their names. Together with the previous i example this shows the nine possibilities allowed by **these anonymous margins** are attainable without proving any actual forward fit for the fixed published inventory.

Reversing every word of either artificial witness preserves the aggregate count profiles and swaps the two orientation verdicts. Thus neither single orientation is forced by these anonymous margins. The countermodels emit only counts. Neither a glyph value, a phonetic reading, a meaning nor the actual direction of the writing follows from these results.

## Replay

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c290-biological-word-coverage/replay.cjs ../c750-l-label-shapes-and-overlap/expected.jsonl ../c862-withheld-phrase-profile/expected.jsonl ../c870-ordered-slot-selection/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The C290 code is read and hash-checked as metadata for the literal fixed units, not executed. The other inputs are anonymous aggregate proofs of the cohort and shapes. The replay never loads an image, historical page transcription, body words or an independent semantic answer.
