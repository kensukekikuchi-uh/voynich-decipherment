# C621–C624: which independently known answers must preserve multiplicity?

This is a hypothetical answer-design check over C402–C403, C405 and the prior C575–C578 conditional twelve-map ambiguity. The same unknown one-to-one source-to-target character map is assumed over the two folios; **the initial four correct full unordered count bags are still hypothetical and retained unchanged outside any loss model**. We do not change those initial answers to presence-only. Only the later candidate answers are weakened: a presence answer names the set of characters occurring in a word without saying how often each occurs. No true later answer or manuscript spelling is recovered.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c402-anchor-identifiability/expected.jsonl ../c402-anchor-identifiability/replay.cjs ../c405-cross-panel-conditional-anchors/expected.jsonl ../c405-cross-panel-conditional-anchors/replay.cjs ../c575-folio-erasure/expected.jsonl ../c575-folio-erasure/replay.cjs | diff - expected.jsonl
```

## C621–C622: three answers per folio if presence is enough at all

Count profiles remain indistinguishable within the same size-two class (one pair A) and size-three class (three pairs B) until additional independently known answers differentiate them. Full counts separate any two unequal counts. A presence answer can only separate them when precisely one count is zero, and therefore never adds a separation missing from the full counts. In the prior archive, each folio has exactly one additional candidate type capable of separating A by counts. Neither of these types separates any B pair even by counts. If that one type contains both A characters, all its presence counts are one on A and the entire folio's presence answers cannot distinguish the two A symbols.

The three B characters have only binary signatures on each individual presence answer. One answer can separate at most two of the three B pairs. If two different nonzero B masks survive in actual presence answers, their union covers all three B pairs. Thus on each folio a unique map is possible under presence-only exactly when its one required A type still separates A and at least two distinct B distinction patterns survive; then three types suffice and fewer cannot. There is no case in this limited model where exactly four presence answers are necessary instead. To tolerate either whole folio being absent, with the original truth still retained, requires at least six folio-specific answer slots, three per surviving-source design. Neither actual survival condition is observed.

## C623: the number of literal types and the number of source slots differ

The precise historical candidate spellings and their binary masks were not restored. The archive gives one shared fully eligible literal type between the two folios, with an exact two-B-pair mask. Thus six folio-specific slots can use no fewer than five distinct literal types. In the anonymous count-mask problem a five-type arrangement is possible: let the shared literal retain its distinguishing presence mask and, on each folio, use one other type with a different two-B presence mask plus its respective A type. The older marginals guarantee two distinct count-based two-B masks even within r2, but they need not survive as presence splits on the actual terms.

For contrast, assigning all five ambiguous source characters positive counts on each abstract type can preserve the same exact count masks while making every presence mask uninformative. The replay enumerates the earlier twelve anonymous count-mask scenarios and checks count-to-presence possibilities against 1,024 small numerical profiles. These are possible projections when only the archived masks are constrained; they make no claim about actual word lengths, spellings, extra character availability, or the correctness of the underlying decipherment hypothesis.

## C624: one of the two exact answers is especially important

In f68 the only two-type minimum with full counts is the A-only plus B-all-three pair. Weakening either answer cannot make a previously insufficient pair sufficient. If the B-all-three type returns presence only, it cannot distinguish all three B characters, so the two-slot plan fails. If the B-all-three answer retains full counts, the A-only answer could be supplied as presence rather than full counts **only** if its two source characters have different binary presence; the archived type's actual presence is not known. This is a way to specify the needed quality of an independent answer, not a new answer.
