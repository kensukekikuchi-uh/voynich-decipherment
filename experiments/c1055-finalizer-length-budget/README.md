# C1055–C1060: a nonerasing variable-length code with a bounded finalizer has an exact length budget

| Fixed prior archive | README.md SHA-256 | expected.jsonl SHA-256 |
| --- | --- | --- |
| `experiments/c808-shared-state-restrictions/` | `9ea629db9a67b93fdbc4e7e648851f3f86370dc38aabec98615203ee4ecda742` | `948ef094781ecd3c27e689fb2a1280a603ac0cb3a471926f7c7b6ee31a9c2e3d` |
| `experiments/c896-terminal-codeword-contracts/` | `996c5c31cc96e53e1d8d553ec140a7c0967ef2d5f39b885510ec53cb9ba8cd89` | `287065be07f865bbc5278dd1d4ba4607dc532a09710523b8be8a5c8dcc540fc2` |

The historical candidates share four prefix positions and differ at the fifth. H and U supply one recorded terminal, V the other. The recorded common prefix is not a fresh reading of the ink. C810 treated fixed one-character output; C902 already derived a prefix condition for a state-dependent append-only finalizer. We use C902 as a prerequisite, not as a new result. Here we exact-count the length budget for this additional variable-length model.

## C1055–C1056: model and known condition

A deterministic left-to-right system consumes one input character per step with a common initial state and no lookahead. It emits a string per step, never rewrites output already emitted, and may append a trailer depending on its post-terminal state. The first four steps therefore give identical output in the two forms. At the fifth step the two distinct inputs must emit **different** strings in the common pre-terminal state. As shown in C902, cancelling the common prefix leaves equality of the terminal emission and trailer concatenations. Thus one fifth emission must be the other followed by a **nonempty** string D. The short-emission branch must append D followed by exactly the other branch's trailer. If both trailers must have identical length, or both fifth emissions have identical length, equality is impossible. Same-state common trailers and prefix-free alternative emissions also cannot help.

## C1057–C1058: exact budgets when no consumed symbol is silent

Bound each of the five ordinary emissions in each form by length B and require nonempty emission for every consumed symbol. Let both trailers have lengths between L0 and E inclusive, allowing L0=0 or requiring L0=1. First-four output length P can range from 4 to 4B. The long fifth emission has length ell between 2 and B, since the shorter emission is positive and different. The long-emission branch's trailer length v ranges from L0 to at most E−1; the other branch must append at least one additional character. Consequently a common output can exist only if B≥2 and E≥L0+1, and its length must lie in the exact interval
`[6 + L0, 5B + E - 1]`.

Every integer in that interval is possible in the relaxed model with freely chosen states and trailers: set D to one character, choose P, ell and v in their respective integer intervals to reach the selected length, then divide an arbitrary target of that length into those pieces. Split the common P into four positive steps of at most B each. Emit the first ell−1 characters of the long fifth piece from the short arm, and put its last character at the start of that arm's trailer. Give the long arm the remainder as its trailer. Choose two distinct post-terminal states. This construction does not force the fourth and fifth input symbols into one state or one context-free code. It is injection only between the different terminal alternatives at their common pre-terminal state; extension to a full per-state alphabet requires enough spare eligible codewords.

So a shared **five-character target** is impossible under this nonerasing model, regardless of how large the upper budgets are. At B=2 and E=1 the lengths are 6 through 10 inclusive, and the trailers cannot both be positive. At B=2, E=2 and positive trailers the lengths are 7 through 11. In particular, merely adding a variable-length and state-aware suffix facility does not preserve a five-character output with these other constraints.

## C1059–C1060: silence and what remains unobserved

If consumed symbols may emit an empty string, the first-four total can be zero, and different fifth emissions may have lengths zero and one. Then the exact interval becomes `[1 + L0, 5B + E - 1]` provided B≥1 and E≥L0+1. The same construction uses potentially empty prefix pieces and a potentially empty short fifth emission. Conversely, for a possible target length within the lower-bound constraint, the trailer cap must be at least max(L0+1, target length minus 5B plus 1), and this bound is attained in that freely chosen model. A fixed context-dependent codebook, a restricted set of states/trailers or a fixed independently transcribed target could narrow this interval; we have none here. The historical five is an **input** length, not independent evidence of an output length. No historical symbol, celestial referent, direction or semantic output is newly verified.

`node replay.cjs | diff - expected.jsonl`

The replay uses only the fixed anonymous input shape and artificially enumerated integer budgets. It does not run prior source tools or consult historical strings, records or images.
