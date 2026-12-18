# C1224–C1229: uncertainty in registered roles can preserve ambiguity across otherwise discriminating rosters

Continuation of the prospective pure label tests in `experiments/c1217-crossed-label-invariance-test`: README and expected SHA-256 `827a147b3e1ed22542c8fe0895a3588b0ee97b28c48f86067c8e45a55581cdab` and `16e039b57854a0d729b8df2a7065742427b98cfe4969017f5018c17e43aecfb7`. Presuppose the same fixed position IDs and attachment cohort throughout. Their object and operation classes can be uncertain across a finite list of permissible rosters fixed *without* using candidate labels. If the uncertainty instead changes what physical label position exists, first establish the shared registered cohort or mark the affected positions unavailable. No manuscript roster is scored.

## C1224–C1225: use the two hypothesis families that are actually available under uncertainty

With the correct roster independently known, compare its object partition with its operation partition. Without that knowledge, the object-only hypothesis permits the union of label-identity families from the object partitions of all permissible rosters. Operation-only permits the corresponding union of operation-partition families. Existence of a fit in the first union and existence in the second do not require the respective witness rosters to be the same. Conditional fits within a nominated roster are still useful, but those are not unconditional fits.

For the common position cohort, the distance between these unions is the minimum of the C1218 distance across **all** pairs (object partition from any permitted roster, operation partition from any permitted roster). A minimum computed only on the diagonal, using the two partitions from the same roster, can be too large. The independent preregistration of admissible rosters is essential; a new geometry chosen to make a promising label fit does not count.

## C1226: artificial crossing with a structural ambiguity

There are four anonymous positions. In the first possible roster, object classes are 0011 and operation classes 0101. In the second, object classes are 0110 and operation classes 0011. Within either roster the classes form a complete two-by-two crossing, with distance two, so each fixed roster is discriminating if the label identities are exact. Nevertheless an identity vector 0011 can be the object-only result in the first roster or the operation-only result in the second. The cross-roster minimum is zero.

Replicate each anonymous position twice as a design count. Each within-roster distance is then four, enough to tolerate one label substitution if that roster were known. The cross-roster minimum is still zero. This proves that collecting more repetitions of the same unresolved registration pattern need not improve identification. No role class or identity in the example corresponds to an actual manuscript object, action or glyph.

## C1227–C1228: selection rule and the smallest useful separate observation

The ordinary worst-case criterion with label erasures s and substitutions e remains distance greater than s+2e, but the distance needed under unresolved rosters is the cross-roster minimum. For an observed label vector, separately minimize the object repair score and operation repair score across their allowed rosters. Exactly one model within budget gives a selection; two give ambiguity. If neither fits, the observation is incompatible with both narrow models under the error assumptions. If the admissible rosters independently give exactly the same object partition, or independently give exactly the same operation partition, restricting to within-roster distances happens to give the same minimum; this should be justified, not assumed.

In the artificial case, independently confirming whether positions one and two are of the same object class selects between the two rosters. Equivalently, independently confirming sameness of their operation classes also selects between them. Only then are the within-roster distances the valid guaranteed separations. This single bit does not read any label. An unobservable relation cannot be entered as a negative, and a relation inferred from the tested label would be circular.

## C1229: scope

The smaller amount of useful effort here is to decide one genuinely ambiguous registration relation rather than collect additional label identities from the same unresolved roster. No authorized physical record supplies that decision for the manuscript. The empirical reading, true attachment, operation, class labels and semantic code all remain undetermined. Artificial role counts only.

`node replay.cjs | diff - expected.jsonl`
