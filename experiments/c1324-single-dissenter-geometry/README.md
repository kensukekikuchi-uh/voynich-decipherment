# C1324–C1331: whether one editorial witness can account for the old r3 disagreements

Static inputs C501–C506 `experiments/c501-site-disagreement-and-consensus/README.md` and expected output (SHA-256 `1b81a70dcbca73826cab1bdbf828abc4f8fcfd490d5b1e889cc3f4afee3b0d04`, `3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492`) and C1308–C1315 `experiments/c1308-joint-star-consensus-and-drop/README.md` and expected (SHA-256 `b94a7ced46a7484e6220f081ad0680e67e6459d8d580dbb006538c319678e455`, `23c97637303b524384b0ffbba893f7eaf61a4f4eda885614c4e5c8e76961c0f9`). The admitted r3 cohort has six H/U/V sites and one H/V-only site, with the seven-star group and the curve excluded. C506 already gives 15 possible pair-count vectors and their individual bounds. C611 already noted that in r3 only H or V can be the exception for a global single-exception model, on four discordant three-version sites plus the discordant H/V-only site (`experiments/c611-global-witness-exception/README.md`, SHA-256 `c82b8b2fcde3ce6d0e35177d5103fc316fe8ea0ec8526b362f15bea8dbe346c3`). The two compatible pair vectors below display that earlier case explicitly. The local refinements are the conditional lone-version counts, the best-drop residuals, and the difference between the triple-only subset and the full comparable cohort. It does not read any of the sites.

## C1324–C1325: one common outlier on the entire comparable cohort?

A narrow claim that one fixed editorial version accounts for every literal pair disagreement means every disagreeing pair is incident to that version. Removing it would leave no different-spelling pair on the *remaining comparable cohort*. This is an editorial incidence property, not attribution of error: two copies may share a wrong spelling.

U cannot have this incidence property on any feasible vector because H/V differences are always at least one. H could have it only if U/V is zero, possible solely for the C506 vector (HU,HV,UV)=(4,5,0). V could have it only if H/U is zero, possible solely for (0,5,4). Both vectors force the profile of five different-spelling sites, one absent strict majority, and a differing H/V-only site. In both, all four discrepant triple sites have the indicated version as their lone spelling and the other two versions agree. The H/V-only disagreement has no independent majority and cannot by itself be adjudicated in favor of either version. On all other thirteen feasible vectors every single-version removal leaves at least one disagreeing pair with two comparable records. These are anonymous possibilities, not 2/15 historical evidence.

## C1326–C1327: distinguish triple-site outliers from pair-only disagreement

Let Y be the number of all-distinct three-version sites, so Y equals the no-majority count minus the H/V-only disagreement bit d2. Among the remaining three-version sites, let h,u,v count the 2–1 splits whose lone forms come respectively from H, U and V. These satisfy
`HU = h+u+Y`, `HV = h+v+Y+d2`, and `UV = u+v+Y`.
The joint C1308 profiles and C506 vectors therefore determine h,u,v for each anonymous possibility. Dissecting two-copy disagreement as if it were a 2–1 split would add false outliers. Each editor can have from zero to four lone forms among the feasible projected profiles, not necessarily simultaneously. At each fixed (D,M,d2), every nonnegative integer division of D−M across H/U/V is permitted by the archived anonymous model: the four profiles respectively admit 1, 10, 3 and 15 such divisions. These counts are not a distribution of actual sites.

If all four discrepant triple sites have the same lone version, the pair-only bit must be one and there are no all-distinct triple sites. In addition to the two whole-cohort extremes, the vector (4,1,4) permits all four triple-site disagreements to have U as the lone record, with one H/V-only disagreement still present after removing U. That vector also permits a different joint site profile with an all-distinct triple, so the triple-only U explanation is possible, not forced. This distinguishes “all triple-site disagreements” from “all editorial disagreements.”

## C1328–C1329: all-distinct sites remain unidentified

All fifteen pair vectors permit an anonymous profile with no all-distinct triple. Across the full feasible set Y may instead be one, two or three. Thus neither “there were no all-distinct sites” nor “there were some” follows from the published pair margins alone. Equality of the three pair counts does not repair this deficit. A useful permitted next summary would need to keep third-witness eligibility and the two-version-only status separate before counting lone readers.

## C1330–C1331: what the certificate does not establish

This is a comparison of literal transcription choices under the single frozen eligibility cohort, not a verdict that H, U or V made an error. A genuine independent reading would need a trustworthy physical crosswalk and separate adjudication on held sites, with uncertainty and inaccessible cells kept out of the score. The actual pair vector, lone-reader table and physical spellings are not recorded here. No original source, old replay or raw transcription is read.

`node replay.cjs | diff - expected.jsonl`
