# C1067–C1071: shared word types restrict where the two historical editions can agree exactly

| Pinned archival unit | README.md SHA-256 | expected.jsonl SHA-256 | replay.cjs SHA-256 (static only) |
| --- | --- | --- | --- |
| `experiments/c501-site-disagreement-and-consensus/` | `1b81a70dcbca73826cab1bdbf828abc4f8fcfd490d5b1e889cc3f4afee3b0d04` | `3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492` | `d82ec110faefc8d1048a4d35678a6cf07cdbb0239e5b2ee5fdadaad2d0dc2cfa` |
| `experiments/c287-seven-star-label/` | `e6f070a495c9572878dd556d06559a20a753fc6eb21c461fc3416fe1d3b91b0f` | `31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057` | `82136283995492ed25a53dedc5ada92ef80e09cd123dc4c97c356cecd5920bac` |
| `experiments/c323-positional-proxy/` | `dfe8bbc4fdcf5d26b7d2d267ad39e957e97c3c77b5c0c622043734a0acc95f88` | `b8b0775e51a37b072b22ccf45c2f7d1fda4726f2778a9a7a98d19843a206f439` | `23eb10adfdb09552c08ac1d4c05167503068fb8ffb351a6a2657af5486f4e60c` |

Use only the fixed anonymous scope for f68's individual-star labels. The three panels are on the same folio; they and their historical transcription codes are not independent manuscripts. The earlier recorded group and curve are excluded. The archives share the canonical S/X record pins and the complete lowercase-word/dot admission gate; C323 splits each admitted record at dots for word types. The numbered r3 cutoff excludes group and curve, and C501 shows that the small difference in parser treatment of a hypothetical zero-numbered r3 row adds no admitted label to the earlier comparison. We did not run those original programs or access new material.

## C1067–C1068: the shared-word ceiling limits exact same-number label matches

Across the admitted cohorts the positional proxy records 58 H word types, 55 V word types and 77 in their union. Thus 36 word types occur in both. Separately, V's 52 admitted individual-star complete labels are all different. Every recorded H/V complete label agreement at the same number has exactly one word: the old scope records no complete agreement in comparisons involving a multiword label. Each such agreement therefore supplies a **distinct** shared word type. Their count is at most 36. In the other direction a shared word type may occur in a multiword label, at another number, or at multiple H sites. The word-type overlap alone never validates a registered number or equals a wrong-location retrieval count.

## C1069: pair-count implications for the same-number comparisons

At r1, H/V are compared at 24 or 25 sites. A disagreement in a triple implies at least two pair disagreements. There are ten differing pairs overall. If the one two-version site is H/V and disagrees, it uses one pair and leaves at most four disagreements in the triples. Otherwise those triples can contribute at most five. Hence H/V disagree at most five times in r1. At r2 each comparison site has all four versions; one H/V disagreement creates at least three differing pairs at that site. The 30 different pairs there cap H/V disagreements at ten. There are 18 H/V comparison sites at r2. At r3, C506 bounds H/V disagreements between one and five out of seven comparisons. Thus the total H/V comparison denominator is 49 or 50, and no more than 20 can disagree.

Consequently **29 to 36** of the 36 shared word types are accounted for by agreeing complete labels at the very same number (30 to 36 if the lone two-version site in r1 is H/V). Between zero and seven shared words are not accounted for by this specific kind of exact same-number agreement; the type may still participate in a different comparison or at the same position as part of a multiword label. Nothing here bounds wrong-number token hits from above. Since at least 13 H/V comparisons must differ while r1 and r3 contribute at most five each, r2 contains at least **three H/V disagreements** (four if the H/V denominator is 50). This was not forced by the r2 panel's pair margin alone.

The replay enumerates only anonymous equality partitions and count allocations given these constraints. Its possible endpoints are not reconstructions or claims of sharpness under every unobserved lexical or physical condition.

## C1070–C1071: pooled rate comparison, not accuracy

Of all 200 admitted witness pairs, 49 differ. In the 49-H/V scenario, the H/V mismatch rate is at least 13/49, while the other pair categories pooled are at most 36/151, so the rate gap is at least 199/7399 (2.69 percentage points). When the H/V denominator is 50, those bounds are 14/50 and 35/150, giving a minimum gap of 7/150 (4.67 points) for that scenario. H/V therefore differ at a higher rate than the pooled other pair categories within this frozen sample. This neither says H/V differ more than **each** other pair category nor supplies uncertainty based on independent trials. It also cannot say which transcription is closer to the ink, where the spellings differ, or what any label means.

`node replay.cjs | diff - expected.jsonl`

The source-free replay uses fixed anonymous margins, arithmetic and enumeration of possible record-equality partitions. It does not reopen old inputs, infer the underlying words or execute any of the source-dependent replays.
