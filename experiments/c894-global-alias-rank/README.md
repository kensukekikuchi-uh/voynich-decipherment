# C894/C895: what a single common glyph alias could change in the f75r control

Use the same C875 fixed writing-unit grammar and C862 anonymous f75r label constraints, not the original words. Here every source type has one context-free output character (not a multi-character tile such as sh), with no omissions, insertions, changes of word boundary, or rewrites after tiling. Different source types may now acquire the same output symbol. The original repetition and overlap constraints are applied before the alias. All artificial witnesses below leave every already exposed training glyph unchanged.

## C894: distinguish number of collapsed types from altered occurrences

Define rank loss as source alphabet size minus the number of different output symbols, not the number of positions changed. With eleven training types and u outside-training types, the source alphabet has 11+u types. All output types that can be tiled belong to the fixed 12-letter inventory, so rank loss is at least u−1. For u=1 rank loss zero would be an injection; it would preserve the original multiplicity profiles, shared glyph relations and training-versus-held novelty counts, so the already verified C875 bidirectional obstruction applies unchanged even after renaming types. Thus the lower bounds for u=1,2,3,4 are respectively 1,1,2,3. The fixed exact tiling is applied to the output, not to the original symbol names.

These bounds are sharp over artificial completions of the archived margins. For u=1 a new symbol occurring four times can be identified with an ordinary training symbol, so four positions of the toy are changed with rank loss one. The other examples each identify one to three unused types with already available symbols, leaving every learned type fixed. The synthetic examples use matching local count profiles, held pair factors, and four outside-training occurrences. This is not a measured change count, alias count, or proof of a shared sound value on the real manuscript.

## C895: a narrow restriction on the target of the only new type

Suppose exactly one type is novel and the eleven training symbols must be left unchanged. A single alias writes the novel type as one of those eleven. If it became h or i, at least one held word would then contain that restricted type twice: the novel type has four occurrences but the two words of the higher-map phrase share no type. In the original doubled-novel word the complementary s or n occurs at most once. Mapping the novel symbol only to h or i cannot add another s or n there, though one is required on either side in order to tile both orientations. Thus an alias target capable of this rescue must be a letter that already has a single-character unit. In the toy profile all ten such choices work, and the one non-singleton-capable training letter does not. No actual alias choice has been tested; on a real candidate one or all of these ordinary choices could still fail.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c290-biological-word-coverage/replay.cjs ../c862-withheld-phrase-profile/expected.jsonl ../c889-circular-cut-bound/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The C290 code is used only as hash-pinned static metadata for the published inventory. The other inputs are prior anonymous results, not transcriptions, images, source words, or an independent reading.
