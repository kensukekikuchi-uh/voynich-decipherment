# C764–C768: the old map counts constrain which components form a phrase

Use the frozen C388 aggregate, its exact archived method, and the four anonymous component multiplicity patterns proved in C752. The two extra f75r L items have no independently known interpretation and the older fitting alphabet does not fully cover either one. This audit cannot obtain a new glyph value, true phrase, or source text.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c385-lexicon-size-and-extension/expected.jsonl ../c385-lexicon-size-and-extension/replay.cjs ../c750-l-label-shapes-and-overlap/expected.jsonl | diff - expected.jsonl
```

## C764: divide by the bag pairs, not by positional windows

The older search counted 17 and 7 eligible adjacent two-word windows of the comparison corpus, deduplicated to 11 and 7 ordered pairs of character bags. It then enumerated 1,584 and 42 phrase-only injective maps across those distinct bag pairs, without reaching the enumeration cap. For each compatible target bag pair the number of maps is the same, as it is the factorial product of the source phrase's identical paired-profile classes. Thus the two multipliers are 144 and 6, not counts of maps preserving the first four labels' fitted key. The archived output order is a sort of the result arrays, not the original order of the two historical entries.

## C765–C766: two component partitions remain

Call the all-distinct three- and four-character components D3 and D4, and the four- and six-character components with one doubled character R4 and R6. For each component pair, enumerate the different ways characters can be shared between the two bags; no actual letter names are needed. Compute the factorial product of the multiplicity classes across both coordinates. Only two ways to divide the four components into two pairs yield both observed multipliers.

| 17-window phrase, multiplier 144 | Shared characters between its two components | 7-window phrase, multiplier 6 | Shared characters between its two components |
| --- | ---: | --- | ---: |
| D3 with D4 | 0 | R4 with R6 | 1–2 |
| D3 with R6 | 0 | D4 with R4 | 1 |

Consequently the higher-multiplier phrase must contain D3 and its two components share no encoded characters. The lower-multiplier phrase must contain R4 and its two components share at least one. Each alternative retains the count of letter occurrences in both entries. No result assigns a component to first or second position or proves that the doubled character of R4 is a shared one. Entry-internal overlap is not evidence of sharing letters between the two entries.

## C767–C768: what is still missing for a holdout

Under either permissible pairing the two component shapes of a phrase differ, and the four shapes are all different. Thus the two orientations of each phrase would use different local screening gates, and the two phrases cannot select a common position window even if both orientations are allowed under that gate. No new orientation or ordered ground-truth test was run. The already archived active-key test has zero extensions to even one whole phrase at its frozen rules.

The older exposure summary counts four occurrences of symbols absent from the training inventory across the two phrases, and at least one such occurrence in each phrase. At most two of the four component word slots can therefore be entirely covered by that inventory. The lower bound is zero: abstract examples can place a novel character in each word slot or concentrate novel characters in one slot of each phrase while keeping the same component shapes and phrase-level exposure counts. The replay records artificial endpoints only. Coverage by a training inventory is not knowledge of a character's value; no individual component's actual exposure or translation has been verified.
