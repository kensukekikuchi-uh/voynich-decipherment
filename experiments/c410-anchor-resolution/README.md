# C410–C413: how many real anchor observations could distinguish a local key?

In this fixed comparison model, four additional correct word bags can in principle distinguish the 11 active source symbols. There is no selection of three available word types that guarantees distinction even among the much smaller 44,460-map comparison family. **The correct bags were not observed**, so the calculation supplies a lower bound and a planning result, not a local reading or a manuscript-wide key.

## Fixed inputs and assumptions

Run `node replay.cjs F75R F68R1 F68R2 F68R3 MACER_JSON`. Use the held historical records [f75r](https://voynich.nu/q13/f075r_tr.txt), [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt), [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt), and the [pinned Macer edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json). Historical whole-file digests are over normalized physical lines with final LF; the Macer digest is over the exact edition bytes. No network calls or writes.

As in C385–386, train on the same four shared f75r single-word L forms and compare to the same sorted prefix of 1,216 distinct ordinary Latin vocabulary types. A fit is a single injective letter assignment across the four slots, permitting rearrangement only inside each word. The four target word types must differ in their literal spellings. This yields 4,121 compatible ordered literal tuples, 3,705 different ordered bag tuples, and 44,460 distinct assignments to the active symbols. Distinct bag tuples have disjoint active map sets.

An extra observation would be an **independently known, correct unordered bag** for another source type entirely composed of these active symbols. Prospective types are the separate held L slots, strict same-P-number H/V ordinary types, and the separately numbered f68 S, S, and X categories, selected as in C402 and C405. Drop the four training types and deduplicate across groups when taking their union. The cross-folio comparison is only conditional on a shared key; the three f68 panels belong to one physical leaf, and none of their labels is given an identity or known meaning.

## Outcomes within the fixed family (C410, C411, C413)

Partition the maps by their hypothetical output bags on each selected source type. For a pair or triple of distinct source types, the expected bags are labelled by their source type, not by manuscript order. Complete family and query enumerations were independently checked; unexposed words and any capped runs do not produce scored partitions.

| Additional observations, combined candidate cohort | Queries | Queries separating every map | Best achievable worst-case remaining maps |
| --- | ---: | ---: | ---: |
| One type | 27 | 0 | 32 |
| Two different types | 351 | 0 | 6 |
| Three different types | 2,925 | 0 | Not calculated |

None of the individual types yields even one singleton bag outcome. Two of the 351 pairs have particular joint outcomes that would leave a single map if the independently confirmed bags were those values, but **no pair guarantees uniqueness**. With just the 18 ordinary P types, one and two additional observations have best worst-case remainders of 68 and 8. None of the 816 ordinary-only or 1,140 combined f75r-only triples guarantees separation. These are finite model-conditioned counts, not estimated chances, translations, or names.

## Without assuming the Latin comparison family (C412)

The four initial source strings still define the 11 active symbols, but their plaintext bags and all their target mappings are now unrestricted. To identify an arbitrary active-to-Latin injection from correct extra bags it is necessary and sufficient that every active symbol appears at least once and all active-symbol pairs have distinct count vectors across those bags. Otherwise, a missing symbol can use another unused target letter, or an indistinguishable symbol pair can swap target letters. If all nonzero vectors are distinct, matching them to target-letter vectors specifies the assignments.

An exact minimum set cover of these 11 presence requirements and 55 pair-difference requirements takes four types in every considered pool: one minimal set using only f75r P, the same P-only set in the enlarged f75r L/P pool, and two in the full cross-folio union. This certifies that four correctly assigned bags suffice for the **active alphabet**, even without the reference-family constraints. Coupled with the triple checks, four is also the conditional worst-case guarantee within the reference-family model for these candidate pools. No actual bags have been certified, and the observed candidate pools do not exhaust the manuscript or its possible writing systems. The archive releases no source words, predicted bags, positions, or fitted letter maps.
