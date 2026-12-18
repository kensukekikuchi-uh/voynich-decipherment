# C975–C978: which editorial versions would have to be allowed to change?

This extends C969's whole-record consistency cost and C611's separate one-exception model. It asks how allowing edits only in named versions constrains **forced editorial agreement**. It does not treat a version's unedited spelling as correct, and no true misreading or historical author is identified.

## Existing anonymous pins

- `experiments/c501-site-disagreement-and-consensus/README.md` SHA-256 `1b81a70dcbca73826cab1bdbf828abc4f8fcfd490d5b1e889cc3f4afee3b0d04`; `expected.jsonl` SHA-256 `3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492`.
- `experiments/c611-global-witness-exception/README.md` SHA-256 `c82b8b2fcde3ce6d0e35177d5103fc316fe8ea0ec8526b362f15bea8dbe346c3`. This is also the scope record for the separate group-label inclusion.
- `experiments/c969-star-record-agreement-cost/expected.jsonl` SHA-256 `1254dc22f33a0e7d799f5cd258ba0ab6b1b6ec0638c79896072316eda93471be`.

## C975: an uneditable conflicting pair makes agreement impossible

The graph has vertices H, R, U and V. Include an edge if and only if the two versions have at least one spelling disagreement at an admitted same-position **individual-star** comparison. This keeps the same fixed 50 comparable sites and their 166 admitted records. Adding the separate group region later adds one site and three admitted records, not a change in any of the other sites’ admission. Suppose edits can be made in the allowed set E of versions, while all other versions' records remain as they are. Then agreement can be forced at every comparable site if and only if E meets every graph edge. Otherwise two fixed records already disagree somewhere. Conversely, when it meets all edges, the fixed records at each site are unanimous whenever at least one is present, so editable records can be brought to that local spelling. Where no fixed record is present the model permits choosing a spelling locally. It neither presumes a shared correct witness nor insists that each site has an unchanged anchor.

Enumerating the anonymous equality partitions with the inherited occupancy, pair disagreements, and r3 multiword constraints gives 11 possible labeled edge sets across the three panels. The smallest allowed edit-version set can have size 1, 2 or 3 depending on the anonymous arrangement (respectively 2, 8 and 1 distinct masks). A two-editor setting is not known to suffice in the real case; three always suffice in this formal model allowing unanchored sites to choose a spelling. The prior one-editor possibility H or V is recovered, not established. The one universally present disagreement edge at this scope is H/V. Thus permitting changes only to **R and U** cannot possibly reconcile these records. All other pairs of editable codes could suffice in some anonymous completion, but none in all completions.

## C976: keep the group label separate, then see what it changes

The earlier group-label record reported equality between H and U and a different form in V; R has no group record. If included, this adds H/V and U/V edges. H/V was already forced by the individual-star data. U/V newly makes the **H and R** editor pair impossible, because H and R together cannot change the two now conflicting uneditable records U and V. At the enlarged scope the only size-two candidate edit sets are HU, HV, RV and UV. The earlier V-only possibility remains only a mathematical option, not a verdict. There are nine enlarged anonymous labeled edge sets (one, seven and one with minimum edit-set sizes of one, two and three). The minimum actually rises only in the two anonymous shapes lacking U/V: the H-centered star rises from one to two, and the graph containing every other edge rises from two to three. Neither shape is identified as the actual graph.

## C977–C978: costs can increase when editable versions are restricted

At a site with any fixed records, the common fixed spelling is compulsory if the edit set is feasible. The cost counts all recorded spellings not equal to it. If there are no fixed records, the largest equality block is optimal as before. Summing over sites and keeping only feasible anonymous arrangements gives:

| Editable versions (all others fixed) | For individual stars only | Also include separate group label |
|:---|:---|:---|
| HR | 20–24 | Impossible |
| HU | 20–33 | 22–35 |
| HV | 20–33 | 21–34 |
| RU | Impossible | Impossible |
| RV | 20–24 | 21–25 |
| UV | 20–33 | 21–34 |

These are conditional whole-record costs, not numbers of edits in the physical manuscript, and not a recommendation to trust the other versions. The single added group position costs two replacements when H and U must adopt fixed V, and one when V can adopt a fixed H or U spelling. No comparisons from outside the frozen sites are brought in.

A single newly verified disagreement between the two uneditable versions can reject any specified pair of editable versions, but no further such record has been scored here. The 11 and nine graphs count solutions of an anonymous consistency model, neither observed graph frequencies nor independent trials. The approach supplies no correct spelling or translation.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay enumerates anonymous equality partitions, graph masks, and constrained costs. It cannot expose the identities of affected sites or use original data.
