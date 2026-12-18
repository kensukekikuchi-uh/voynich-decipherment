# C529–C534: what can one more known symbol unlock in the held f75r sample?

This is an anonymous count audit of C415 with the fixed 11-symbol training inventory and five observed inactive symbols, in the agreed H/V word positions and four-word windows. It refers to symbols as defined by the frozen transcription method, not confirmed ink shapes or character values. No actual symbol identities or order are recovered.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c409-conditional-coverage/expected.jsonl ../c409-conditional-coverage/replay.cjs | diff - expected.jsonl
```

Only the prior aggregate and the exact method bytes are opened. The latter are hashed as evidence of scope and not executed.

## A different symbol for every window still has a ceiling (C529)

No agreed four-word window is covered with the 11 active symbols alone. If one additional symbol is enough for a window, that window's set of remaining symbols is exactly that singleton. So the five sets covered by adding one symbol alone are pairwise disjoint. The unique best one-symbol result covers four of 37 strict windows and six of 44 with padding removed. Each other singleton covers at most three or five respectively. Even with the freedom to choose a **different** symbol for each separate window, at most 16/37 or 26/44 could be covered with one extra. At least 21 or 18 out of those fixed window totals would still require two or more. C533 tightens this.

## The same rare omission can be delayed in both arms (C530–C531)

With four of the five observed additional symbols available, word and window coverage have one common maximum. Omitting that particular anonymous symbol loses precisely three word positions and two windows relative to hypothesizing all five as available. Any other omission loses more of each. Therefore at most two windows can require all five at once.

C415 compares the same aligned fragments and cells. A strict eligible spelling remains at the same index with padding removal; the active alphabet is fixed. The strict five inactive symbols are also present in the padding arm, which contains only five, so they are the same five. Counts of positions containing any given symbol cannot decrease. The unique least-count symbol stays at three word positions and two windows in the wider arm, so it is the same symbol, and even the sets of those positions do not grow. A window needing all five must be in that shared two-window subset; in those retained windows the spellings and alphabet are unchanged. The exact number of all-five windows remains unknown and is at most two.

If any maximizing k-set for 1≤k≤4 contained this least-count symbol, removing it could reduce word coverage by at most three and window coverage by at most two. The observed maxima increase by more at each of these four steps for each measure in each arm. Thus **every** maximizing k-set at these budgets excludes that symbol. This is a result for the frozen coverage objective, not an empirical recommendation about which sound to discover.

## Some optimal budgets do have a common nested path (C532)

Padding removal adds two words already covered with zero new symbols, so any strict symbol selection gets at least those two additional covered positions. The unique strict budget-one word winner covers 73 positions and the unique wider winner covers 75. Therefore the same anonymized symbol wins in both arms; it simultaneously maximizes windows in each. On top of the initial inventory this symbol alone covers 44 additional word positions in either arm. If the optimal budget-three choice omitted it, adding it would raise the budget-four maximum by at least 44. The recorded differences are only 23 and 24, so the budget-three choice contains the budget-one winner. At budget three and four each arm has a common word/window optimum, and its budget-three set lies inside its four-symbol set because both omit the previously identified rare symbol. The resulting optimal nested chain in each arm goes through budgets 0, 1, 3, 4, 5. Budget two has no single set realizing both maxima. This does not show that the budget-three sets are the same between arms, or recover the original word sequences.

## Tighter ceiling using uniqueness at budget two (C533)

Subtract the baseline count already covered; positions requiring exactly one new symbol contribute to that symbol's singleton count. Let a be the unique highest singleton count. For any second symbol j, choosing the leader and j covers at least the sum of their singleton counts. Hence that other count is at most the budget-two maximum minus the budget-one maximum. If two different second symbols reached exactly this bound, their respective pairs with the leader would tie for the budget-two maximum, contradicting its uniqueness. The least-count symbol contributes at most three singleton word positions and two singleton windows. Combining these constraints yields:

| Eligible comparison positions | Total | Upper bound covered by zero or one extra symbol, even with a separate choice per position | Lower bound requiring at least two |
| --- | ---: | ---: | ---: |
| Strict word positions | 155 | 116 | 39 |
| Padding-removal word positions | 165 | 121 | 44 |
| Strict four-word windows | 37 | 15 | 22 |
| Padding-removal four-word windows | 44 | 18 | 26 |

These are bounds from aggregate optima, not a recovered histogram or a claim that an endpoint is attained. Knowing all five hypothetical values would only make the particular eligible coverage computable. Complete coverage would not verify a character value, an original boundary or plaintext on this or another leaf.

## A larger one-symbol window count does not require new words needing that symbol (C534)

The two arms share one best one-symbol augmentation. In padding removal, ten newly eligible word positions and seven newly eligible four-word windows are added. Exactly two of the new word positions already use only the original active symbols. Coverage with the old best augmentation also grows by exactly two word positions, so **no** new word position requires exactly that single extra symbol. In contrast, zero four-word windows are covered at base in either arm and coverage with the common best augmentation grows from four to six. Exactly two new windows therefore need just that extra symbol.

In the fixed cell alignment, each of those two new windows must contain a word position that was not admitted under strict normalization. Otherwise the strict window would already have been admitted. All words in one of these windows require a subset of the one extra symbol, and there are no newly admitted words requiring exactly that extra symbol. Thus each new one-symbol window contains one or both of the two newly admitted word positions that were already covered by the initial 11 symbols. This is a consequence of scope, not new manuscript content or a sound value. The cells involved and whether the windows share any of the newly admitted positions are not inferred.
