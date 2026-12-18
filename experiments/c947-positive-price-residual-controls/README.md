# C947–C949: some structural controls still pass above the full-pooling price threshold

This concerns the same one published ten-word example, 15 candidate values of one extraction slot, and 228 fixed post-hoc exchange controls. It is a lower bound on the number that pass a permissive weighted criterion, not evidence about the Voynich text itself. No source text or exact repair masks were re-opened.

## Anonymous pins

- `experiments/c329-printed-example-distance/README.md` SHA-256 `6ce2edc77b734138c76ee5dfde9f1d99ef988423812ec8d1fa564b91c942dc0a`; `expected.jsonl` SHA-256 `d882408eaf293e941a2ef99f49582a9163a76dacfe261928c73e7604151e41ac`.
- `experiments/c334-boundary-only-limits/expected.jsonl` SHA-256 `2bba2b6405b2b5f21f7fa71401179f103b0f10bec5a990747357263f22b2f365`.
- `experiments/c942-positive-boundary-price/README.md` SHA-256 `1e2076c7e22ba1021733b4c70934b49b1fdcb1b1dc15c9dcf5d6dfe7fb730511`; `expected.jsonl` SHA-256 `f479bf8e7a13ae08ed59f81774fdbc9c01af5c18271106e46cda8331fc16a64e`.

## C947: move both exchanged groups inside one block

Fix any three-cut mask and injective map that are exact for a known-letter slot case. By C943 they serve all slot cases with at most one replacement. Three deleted cuts of the nine common cuts leave seven contiguous blocks. A control exchanges groups of two different known letters of equal multiplicity between two distinct words, without a collision with an already present letter. If the two words are in one merged block the exchange has no effect on its letter counts. If they are in different blocks, deleting every remaining common cut between them puts both into one block, where their opposite changes cancel. The construction is the same for all slot values: the exchange never touches the unknown slot. Unless the exchanged words are in the first and seventh blocks, at most five further deletions are required, for a total of at most eight.

## C948: at most 204 controls can exchange groups between the two end blocks

There are ten words and 36 characters including the extraction slot. Under unconstrained assignment of equally long words the 72 compatible assignments are the product of the factorials of the multiplicities of each length. The only integer partition of ten giving this product is 3,3,2,1,1; in particular, at most three words have any one length. The five internal blocks therefore contain at least seven characters. They contain at least one word each, and the five shortest possible word lengths are 1,1,1,2,2.

Write a,b for the counts of exchangeable known-letter groups in the two end blocks, with a <= b. They satisfy a+b <= 29, so at most ab controls can exchange between ends. If at least 205 can do so, the only numerical candidates are (13,16) and (14,15); both require exactly 29 groups at the ends. In this extreme there are exactly seven characters in the five internal blocks (five words of lengths 1,1,1,2,2), the unknown slot is internal, and every end letter group is one character. Each end word has length at least two, and at most one end word has length two.

Consider an end word of length p and an opposite-end word of length q. Their groups are now singletons within each word. If they share r known letters, then pq - (p-r)(q-r) candidate swaps are forbidden: neither exchanged letter can already be in the opposite word. Here p+q is at least five, so one shared letter forbids at least four swaps, and two shared letters in one word pair forbid at least six. The latter also bounds any higher r by monotonicity. The (13,16) product is 208, so in that case there can be no shared letter between ends if 205 are legal. The (14,15) product is 210; in that case there can be at most one end-word pair sharing exactly one letter, with p+q <= 6.

At least two of the three internal one-character words hold a known letter. Each such word can swap with every group at an end where its letter is absent, at least 13 choices. If its letter is present at both ends, it is the unique shared case just described; skipping the two words that contain it leaves at least 29-6=23 choices. These swaps are distinct from the terminal-to-terminal swaps and from each other. The two changed word bags identify the affected pair, and the different removed and added letters identify the exchange inside that pair. Thus at least 205 terminal-to-terminal swaps require at least another 26 controls, contradicting the archived total of 228. The 204 upper bound follows.

## C949: positive-price separation remains incomplete beyond 1/9

At least 228-204 = **24** controls can therefore use a repair of at most eight deletions and one replacement in every slot case. At most 18 controls in the whole family are global relabelings, so this includes **at least six structurally different exchanges**. In the weighted model with character cost one, all of these pass the ceiling of two whenever **0 < lambda <= 1/8**.

C945 established that all controls pass for 0 < lambda <= 1/9. This new lower bound extends beyond that full-pooling guarantee; it does not say exactly 24 pass, locate any controls or maps, or apply to another reading or manuscript. The option of a discount does not make these structural controls meaningful language.

## Replay

`node replay.cjs | diff - expected.jsonl`

The source-free script enumerates length-multiplicity possibilities and checks the arithmetic in the extreme-case contradiction. It does not reconstruct word lengths in order, individual letters, exchange locations, actual masks, or deciphered text.
