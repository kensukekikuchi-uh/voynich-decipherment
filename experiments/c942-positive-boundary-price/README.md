# C942–C946: cheap mixed formatting repairs can erase the earlier acceptance threshold

This is a bounded analysis of **one selected published example**, the same reversed ten-word alignment and the same 15 assignments of one unresolved extraction slot from C329 and C334. The old printed example does not supply independent readings or separate examples. Nothing in the follow-up extracts it, decides the slot, or runs the old source-dependent searches.

## Pinned archived summaries

- `experiments/c329-printed-example-distance/expected.jsonl` SHA-256 `d882408eaf293e941a2ef99f49582a9163a76dacfe261928c73e7604151e41ac`.
- `experiments/c334-boundary-only-limits/README.md` SHA-256 `5f7abb4dec401e80922de3b05fd75745c32958ce5b944bf2876e543363569913`; `expected.jsonl` SHA-256 `2bba2b6405b2b5f21f7fa71401179f103b0f10bec5a990747357263f22b2f365`.
- `experiments/c516-formatting-repair-cost/README.md` SHA-256 `404d081201f563185e9817366d9d7dea13b611c3a1b12b2f74c6d6be31f051ad`; `expected.jsonl` SHA-256 `7064e03a83dbe73d2e0ae740cd3e1389e38447664c794af26d038c2863ee2252`.

## C942–C943: bound mixed costs using the two endpoints we actually have

Count each character replacement as one and each deletion of a common aligned boundary on both sides as a positive price lambda. Keep the reversed alignment, a single injective character remapping per slot scenario, and freely permuted letters inside each resulting block. There is no boundary movement in this test. Denote by F the fixed-boundary optimum, and by P the optimum after pooling all ten original words (deleting all nine common cuts). Because merging adjacent aligned blocks cannot make the optimum number of replacements larger, P bounds any intermediate replacement count from below and F from above.

| Pooled cost P | Fixed cost F=1 | Fixed cost F=2 |
|---:|---:|---:|
| 0 | 5 | 2 |
| 1 | 1 | 7 |

For the seven cases with P=1 and F=2, let b be the fewest common boundary deletions after which one character replacement suffices. **A three-cut witness can be carried across slot cases.** At least one of the five exact three-cut scenarios uses a known letter at the slot, since only one scenario inserts a new type. A perfect match in that known-letter scenario forces the fixed source to have 14 active character types: under injection the image of these observed types must be precisely the set of 14 target letters occurring in the exact result. The novel-letter scenario has 15 target types and cannot be exact even after pooling all words. Its pooled replacement minimum is therefore one, by the archived 0/1 histogram. All seven exact boundary-only scenarios, including all five with a three-cut minimum, use known letters. Choose an exact witness for any one of those five three-cut scenarios. The witness map has images only among the known letters, all of which are still observed outside the slot in every scenario. Keeping **both the same three cuts and the same injective map**, changing just the one output slot alters just that merged block and can be accommodated by a single character replacement. No retargeting, new cuts or knowledge of the actual mask or map is necessary for this existence proof.

For P=1 and F=2, b is accordingly between one and **three**, no exact boundary-only repair is possible, and the weighted optimum is min(2,1+b*lambda). We do not know b by case. Each of these seven improves for 0 < lambda < 1/3 regardless of its b. The seven P=0 cases can additionally use their own archived exact deletion-only repairs of three or six cuts. The one remaining P=F=1 case cannot improve at any positive boundary price. None of these improvements verifies a transcription.

## C944: outer count bands, not new minimum-cost searches

For a case with F=1, a mixed strategy using a replacement cannot strictly improve it; only exact deletion-only repair can. For the P=0, F=2 cases exact deletion is a known route when its price is below two; an intermediate one-replacement strategy may be better, but was not tested. For all F=2 cases with positive boundary price at least one, a mixed strategy costs at least two and exact deletion-only where available costs at least three. The archive gives five P=0 exact boundary repairs costing three deleted cuts, and two costing six. If t of the F=2 cases use three cuts as their exact deletion-only minimum, t may be 0, 1 or 2. Accounting for these unknowns gives:

| Price of one common boundary deletion | Number strictly better than the fixed-boundary character score |
|:---|:---|
| 0 < lambda < 1/6 | exactly 14 |
| 1/6 <= lambda < 1/3 | bounded by 12–14 |
| 1/3 <= lambda < 1 | bounded by 0–9 |
| lambda >= 1 | exactly 0 |

The middle intervals are conservative outer bounds; their endpoints are not claimed to be attained by the actual printed case. This does not reproduce the unknown case-specific mixed optimum. C516–C517 analyzed unit prices, and C519 counted exact deletion-only improvements. The result here concerns positive prices and the combined menu of deletions and replacements.

## C945–C946: a narrow acceptance rule loses separation even at positive boundary prices

At fixed original boundaries, 18 of the 228 already enumerated target exchanges met the rule "at most two replacements in every slot scenario"; those 18 are global relabelings. The other 210 structural exchanges did not meet it. C518 established that all 228 exchanges preserve the pooled result for each scenario: seven pooled-zero and eight pooled-one. Therefore when **0 < lambda <= 1/9**, *every* exchange satisfies **weighted minimum cost at most two in every scenario**, via deleting all nine cuts and then making at most one replacement. This extends the loss of separation to a positive price band, not just to completely dropping boundary costs.

The original and the 18 global relabelings additionally meet the rule throughout 0 < lambda <= 1/3 by the transferable three-cut construction. We do not show this wider guarantee for the 210 other exchanges. Neither result proves each weighted score or ranking is tied, or identifies anything in other historical candidate texts.

At higher prices, 129 exchanges have fixed minimum replacement cost at least three in **every** case. For any of their pooled-one cases, a score at most two would require both a deletion and at least one replacement, which is impossible for lambda > 1. Thus at 1 < lambda <= 2 at most 99 of 228 can pass; at least the 18 fixed-boundary passes remain. For lambda > 2, just one deletion exceeds the acceptance cap, and exactly those original 18 pass again. These higher-price statements are bounds from the same finite archive, not a search over mixed assignments. In fact the five three-cut exact scenarios require **at least five distinct labelled maps**. Changing the slot to a different known letter changes the pooled labelled target frequency vector. The same map applied to the fixed source would give one unchanged pooled vector no matter which cuts are retained, so it cannot be exact for two such slot assignments. Each of these maps has its own three-cut witness and is within one replacement of every slot scenario; their three-cut sets need not differ. The same frequency argument for the two further exact six-cut cases yields at least seven labelled maps in total, each with a witness of at most six cuts that transfers to all slot scenarios within one replacement. This counts assignments to fixed printed letter labels, not keys distinguished up to every relabeling, and does not identify any of them.

A better fit under discounted formatting is not a more reliable recovered word. The unresolved slot, physical layout, and language are still unverified.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay checks integer inequalities over the anonymous histograms and price bands. It does not load old files, images, original characters, or sound values.
