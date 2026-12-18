# C969–C974: how much would it take to force one spelling per comparable site?

Input is only the frozen C501–C506 anonymous proof unit: `experiments/c501-site-disagreement-and-consensus/README.md`, SHA-256 `1b81a70dcbca73826cab1bdbf828abc4f8fcfd490d5b1e889cc3f4afee3b0d04`, and `expected.jsonl`, SHA-256 `3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492`. It concerns the same 50 numbered sites with at least two admitted editorial records, 166 records at those sites, and 49 differing pairs of 200 pairs. The 13 other sites and the group/curve labels are outside the test. The witness letters identify versions, not independent objects and not a gold standard for what was written.

## C969–C970: whole-record agreement cost, not a sum of pair disagreements

For a site with k admitted records, group identical spellings as in C501, using its comparison basis without editorial dots. Replace any complete record spelling to force one common spelling, without deleting any sites or introducing an independent truth label. The minimum number of replaced records is k minus the size of a largest equality block. Choosing a largest block attains the minimum; retaining a smaller block or creating a new spelling cannot keep more records. A record may contain multiple written parts; cost one is not one glyph correction, one observed scribal mistake, or one change to a transcription algorithm.

The replay enumerates only feasible anonymous block counts from the old occupancy and disagreement aggregates. For r3 it keeps the two comparable sites containing a multiword record and the four mismatching pairs involving such a record. A site with q of those records among k requires q singleton blocks and has choose(k,2)−choose(k−q,2) pairs touching them. These are the previously recorded mismatch restrictions, not a new admissibility rule.

| Panel | Comparable sites | Admitted records at those sites | Possible minimum whole-record changes |
|---|---:|---:|---:|
| r1 | 25 | 74 | 5–7 |
| r2 | 18 | 72 | 10–15 |
| r3 | 7 | 20 | 5–6 |
| Combined | 50 | 166 | 20–28 |

All integers in the listed cost ranges occur under the specified anonymous constraints. The combined bounds allow independent choices of anonymous tables across the three panels on the same physical sheet; they do not make the panels independent samples. The 49 differing pairs are consistent with a much smaller required count of changed **records**. Dividing each panel’s cost by its comparable record count gives a forced ordering, r1 at roughly 6.8–9.5%, r2 at 13.9–20.8%, and r3 at 25–30%. In C502 the rate of affected *sites* could rank r2 and r3 either way. These denominators answer different questions, and neither is a physical error rate. No particular record is nominated as wrong.

## C971: choose a fixed anchor version only as a counterfactual

On r3, H and V are admitted at all seven sites, while U is missing at the one H/V-only site. Changing records to H's spelling would cost the H/U disagreement count plus the H/V disagreement count, with the symmetric formula for V. For U, anchor where U is present and use the cheapest local agreement at the H/V-only site. The new labeled enumeration reproduces the old 15 possible joint disagreement-count vectors and tracks the extra disagreement of the H/V-only pair where relevant.

Each of the three anchored variants has an anonymous cost range of 5–9 whole records. Each can cost from zero to four extra relative to a freely chosen largest block at each site, and those comparisons use the **same** feasible arrangement for the fixed and free alternatives. Even if the full anonymous arrangement were known and one were allowed to choose its cheaper anchor after seeing it, the best of H and V would cost 5–7 records in total (0–2 extra); allowing the U variant makes this 5–6 (0–1 extra). This is an oracle choice per arrangement, not a fixed recommended witness. Equal ranges do not prove equal real costs, and choosing the cheaper witness cannot verify an ink reading. This condition is not the earlier hypothesis that a single version is the only faulty witness everywhere.

## C972–C974: exact count checks and why deletion changes the comparison

For sites with two or three records, twice the whole-record agreement cost equals the number of differing pairs plus one if all recorded spellings are distinct. The feasible all-distinct counts are 0, 2 or 4 in r1, and 1 or 3 in r3. This checks their possible costs directly. With four records the feasible equality patterns give at most three differing pairs per required changed record and at least two; thus r2's 30 differing pairs imply an agreement cost between 10 and 15, with both ends attained in the anonymous model.

Deleting rather than changing records can achieve the same numerical cost if retaining just one copy is permitted, but at an all-distinct site no deletion-only strategy can keep two comparable records and make them agree. Across panels between one and twelve sites must have all spellings distinct in the anonymous tables; at least one is unavoidable under the archived r3 constraints. A protocol that drops those sites will shrink its set of opportunities. Having fewer unresolved disagreements after deletion is not a recovery of the omitted evidence.

No historical truth, correct glyph, exact mapping, or semantic reading was adjudicated. The measure is the cost of imposing internal agreement within each comparable site, not a rate of incorrect writing.

## Replay

`node replay.cjs | diff - expected.jsonl`

The standalone replay uses anonymous integer partitions and labeled equality patterns only. It does not open old transcripts, original strings, location identities, or older replays.
