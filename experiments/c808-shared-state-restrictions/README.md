# C808–C810: does a shared letter rule survive the two recorded star-label forms?

Reuse the previously checked anonymous five-position shapes from the old group-label comparison. H and U have the same full form. V agrees with their first four characters, which are all distinct, and differs at the terminal character. In H/U the terminal repeats one of the first four; in V it is a fifth distinct input. The specific characters, independent true referent and true physical terminal remain unknown. The three historical renderings are not independent samples.

## C808: a shared injection can impose one more edit, and duplicate copies determine which one

C806 allowed a separate injective map from each recorded input to output symbols before single-position substitutions. Test the stricter model allowing one shared injective map for all historical renderings, with the same position-specific edit loss. Models may use unused output symbols outside a test target; no restriction to a fixed target alphabet is introduced. Enumerate all 52 possible equality partitions of five target positions, not named target words or corpus frequencies, for each of the four possible positions of the H/U prefix repeat.

For 42 target partitions the minimum aggregate edit count is unchanged, for ten it is one higher under one shared map, and none require a difference larger than one. The ten are precisely the cases where the target's terminal position is the only occurrence of its output character, while the prefix position repeated in H/U belongs to a target equality block with another prefix position. An equivalent count is 15 partitions of the four-position prefix, minus five among which the relevant prefix position is itself a singleton. These cases total one, six, and three by target distinct-letter counts two, three, and four respectively.

For such a target with k distinct output characters, a representative from each of its k-1 prefix classes can be kept in all three views even when the repeated source symbol is assigned to the terminal output: the source symbol at the other position in its prefix block can represent that prefix class. A shared map then keeps the two H/U terminal outputs or the one V terminal output, but cannot keep both kinds, because the two terminal inputs differ. The three-copy edit-minimizing choice preserves H/U's terminal and treats V's terminal as the extra edit. Counting each of the two **different normalized forms** only once leaves the same ten extra-edit partitions and an extra minimum of one, but now there exist two separate equal-cost common-map optima, one preserving either terminal in turn. The apparent preferred correction depends on re-counting the repeated copy, not on distinct evidence about which historical reading is right. These minima do not count physical mistakes.

## C809: position roles help only after the shared-map requirement is relaxed

Consider fixed maps keyed by initial, interior (positions 2–4), or terminal role. If the three historical versions use the same role-keyed injection, the terminal situation is unchanged: two distinct inputs at the same role cannot yield the same terminal output. Conditioning that terminal rule instead on the exact four preceding input characters still gives the same context in both forms.

Allow different injective maps for each version and role. Now an exact target pattern is possible if and only if the three interior target positions are pairwise distinct. The three interior inputs within each form are distinct; initial and terminal each give just one assignment per role. Different roles are allowed to share output symbols, and the injections can be extended into sufficiently many available symbols not fixed from elsewhere. The criterion allows 17 of the 52 anonymous partitions (nine with three distinct outputs, seven with four, one with five). This is not evidence that the model actually uses different role dictionaries or that any of these targets is a real word. Separating interior positions into different roles would also change this count.

## C810: shared prefix history cannot decide the disputed terminal

In a deterministic left-to-right symbol system starting from the same state and consuming one input and emitting one output per step, the two forms take exactly the same first four transitions. They therefore enter the terminal step in the same state. If the symbol-to-output transform is injective with that state fixed before the terminal input is read, their different terminal inputs force different terminal outputs. Adding arbitrary states based only on previous inputs or outputs, fixed position, or other identical context does not change the induction. A pure suffix append would leave the already different fifth character in place. The stated proof does not extend to a general variable-length system with empty emissions, delayed emission or rewriting of earlier outputs, or to selecting the terminal state from the disputed symbol.

To permit an exact shared output while keeping the terminal transforms injective within context, an external signal distinguishing the two views must make at least two terminal contexts already available before the terminal is consumed. This can suffice in an artificial compatible pattern: map all four prefix characters identically in both views; let the first terminal-context map preserve the repeated input, and let the second terminal-context map exchange the two terminal inputs before emitting. All per-context maps are injective, yet the resulting outputs can agree. The two contexts are not a claim about the number of model states or a verified external context in the actual manuscript. If a model chooses the context from the disputed glyph and sends both different inputs to the same value, it is not injective over those inputs taken together. No independently confirmed context, physical reading, language or meaning is available.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c803-ordinal-reuse-and-repetition/expected.jsonl | diff - expected.jsonl
```

The preceding aggregate is hash-checked. The replay uses only anonymous partitions, matchings and deterministic-rule implications; it does not execute a source-dependent predecessor. Verification used in-memory file, hash and stdout adapters. Independently verified manuscript readings: zero.
