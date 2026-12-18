# C1678–C1683: correlated recorded errors and false majorities under a fixed site model

Use only C501–C506 README SHA-256 1b81a70dcbca73826cab1bdbf828abc4f8fcfd490d5b1e889cc3f4afee3b0d04 and expected 3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492. This reanalysis exhausts anonymous spelling-equality partitions for the already comparable positions, with frozen panel occupancy (one two-version and 24 three-version r1 sites, 18 four-version r2 sites, one two-version and six three-version r3 sites), disagreement counts 10/30/9, and on r3 precisely two comparable multiword sites and four pairs involving a multiword record. Under the archived method those four pairs all differ: each multiword record belongs to a singleton spelling class. It works at the level of recorded complete-label equality without inferring anything about actual ink or physical defects.

C1678. Suppose one latent correct literal spelling per site and at most two of the admitted records can differ from it. This is an additional assumption, not an estimate. At any site the spelling classes are identical-record blocks. Select one block to be correct if the truth must be recorded, or optionally select none when an unobserved truth is allowed. The count of records in all other blocks is the error count; reject a choice if it exceeds two. Allow two errors to disagree, or use the distinct alternative model in which two erroneous records at a site must be the same wrong spelling. This latter condition is a restriction on recorded equality, not on the identity or reproduction of a defect.

C1679. Conditional sharp bounds under these four models for the 166 records at 50 comparable sites are:

| Latent-truth model | Two errors | Wrong records | Wrong strict-majority sites |
| --- | --- | --- | --- |
| Recorded truth required | Different wrong spellings allowed | 20–33 | 0–9 |
| Recorded truth required | Same wrong spelling required | 20–33 | 0–9 |
| Unrecorded truth allowed | Different wrong spellings allowed | 20–36 | 0–10 |
| Unrecorded truth allowed | Same wrong spelling required | 20–35 | 0–10 |

The replay keeps joint possibilities within the anonymous partition abstraction; marginal intervals do not say that every pair of interval values can coexist. All intervals concern latent choices consistent with the given constraints, not directly counted known errors.

C1680. Since a strict majority at a four-record site requires at least three records, it cannot be false with at most two errors. A three-record 2+1 split can have the minority correct and both majority records wrong, whether or not two erroneous records must agree. Even a two-record unanimity can be false if the truth is allowed to be unrecorded. No majority adjudicates the actual ink without independently established truth.

C1681. For a fixed compatible matrix of anonymous spelling partitions, count sites at which a strict majority could be made false by choosing some permitted latent spelling at that site. This is a vulnerability count distinct from the number false under a particular choice of truth. Across admissible matrices, ordered as the four table rows, the possible vulnerability counts are 0 through 9, exactly 9, one of 1/4/7/10, and exactly 10. None forces a single majority to be wrong, because each model can choose a compatible truth assignment with none wrong. The distinction, especially the hole in the third case, is a property of the restricted count model.

C1682. The unconstrained minimum number of comparable sites requiring a wrong record is the old C501 minimum of 12 comparable sites with at least one recorded disagreement, not a new result. Capping the latent error count at two makes the lower bound 13 affected sites when different wrong spellings are allowed, or 18 when the two errors must have the same spelling. In r2, four-record tuples with all distinct values cannot meet that cap. The largest remaining number of disagreeing pairs in a four-record site is five (classes 2+1+1); thirty therefore require at least six affected there rather than the old unconstrained five. Requiring the two erroneous records to agree reduces that maximum to four. Reporting numbers of wrong records, wrong majorities, affected sites and possible shared causes as interchangeable would be incorrect.

C1683. There are also 11 singly admitted records among the earlier eligible positions. With recorded truth required they add no wrong records in this model. With unrecorded truth allowed they can add between zero and eleven, giving maxima of 47 and 46 among 177 records for the different-wrong-spellings-allowed and same-wrong-spelling-required branches respectively. The strict-majority comparison is still restricted to the 50 comparable sites. A lone record's truth is not known and does not give a corroborated majority. None of the numeric bounds is an observation of a transcription error, a count of defects in the object, a statement about independent texts or a verified reading.

Run node replay.cjs and compare stdout to expected.jsonl. The replay has no input reads. It enumerates new abstract block assignments, not any old program or manuscript data.
