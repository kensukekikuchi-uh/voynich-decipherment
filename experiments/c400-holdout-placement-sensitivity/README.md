# C400–C401: does relaxing relative placement let the two short entries share the fitted key?

Relaxing the two withheld entries' position relative to four fitted words creates a handful of equal-length candidates, but still no compatible joint extension. Testing the entries one at a time does not yield a compatible extension either. This is a check against one comparison text under deliberately narrow models, not a historical source claim or a reading.

## Shared setup

Run `node replay.cjs F75R MACER_JSON` using the [fixed historical f75r text](https://voynich.nu/q13/f075r_tr.txt) and [pinned Macer edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). Both inputs are checked against the same exact gates as C398–399. The four C398 direction–window pairs with a minimum of two training substitutions (two per direction) are frozen. The other two shared L entries are A and B in ascending L-number order, each an intact two-word phrase. The replay does not disclose the actual windows, words, or letter maps.

## Joint, while removing placement relative to the fitted positions (C400)

Put both phrases in the training pair's chapter as adjacent-word blocks. Neither may overlap the four occupied training token positions or the other phrase. Relative placement to the four training tokens is now free. Keep both A-before-B (primary) and B-before-A (sensitivity) separate and retain the order of words within each phrase. First count every placing irrespective of spelling. Then require the four respective word lengths and their four individual nonzero letter-frequency multisets.

| Training order | Phrase order | Nonoverlapping placements | Equal ordered lengths | Equal local frequency shapes |
| --- | --- | ---: | ---: | ---: |
| Ascending | A before B | 33,728 | 0 | 0 |
| Ascending | B before A | 33,728 | 4 | 0 |
| Descending | A before B | 103,259 | 1 | 1 |
| Descending | B before A | 103,259 | 5 | 0 |

The one locally eligible placement fails the joint character-count vector condition across its four held words **even without enforcing the training weights**. No joint candidate therefore reaches the training-optimum conflict stage. The `checkedKeys` field counts the locally eligible candidates subjected to the extension pipeline; its one case exits at the held-word vector gate, before comparison with the trained key. There are no cases pending under the fixed 10,000-assessment cap. The C399 ascending placements are a subset of the ascending/A-before-B arm, and the descending placements are a subset of the descending/B-before-A arm; repeating a position across directions is not new independent evidence.

## Each phrase separately (C401)

For each held phrase, search all adjacent two-word positions in the same chapter that avoid only the four training tokens; no second held phrase is required. There are 322 opportunities per phrase across the ascending training windows and 633 per phrase across the descending ones. After matched lengths and local frequency shapes, the A/B counts entering the extension check are 2/0 ascending and 4/1 descending. All seven eligible checks fail to extend any training-optimal map, with no unassessed cases. The empty local gate contributes no tested failure. `bothIndividual` counts training windows in which each phrase separately passes, not simultaneous compatibility. A successful individual match would not demonstrate simultaneous compatibility.

Each extension check preserves the frozen four-word training optimum under one injective letter map; a new symbol may only take an unused value. The held-out words allow no replacements or deletions, only within-word order change. The raw placements and order relaxations are finite deterministic comparisons. They do not identify a source language or explain the unobserved manuscript meanings.
