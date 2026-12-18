# C1129–C1133: more calibration pairs do not replace replication of the target contrast

Use `experiments/c1119-crossed-nuisance-identifiability/{README.md,expected.jsonl}` (SHA-256 `e6a5b16045fc54e124bca563ad42aecb253096c98a5d4f37226b941b75db1364`, `7e29396d45e202329985e49567bb1e5ca2a55657fe77feac6b772aa06a4f4d55`) and `experiments/c257-illustration-support/{README.md,expected.jsonl}` (SHA-256 `b8b6e5fd453dc6ae52f58fe1f3d61171854be827841ae769283ccf68fd71d871`, `dcab9680cd2753466672e4a09c404c98d0c5b8ff6698dc8e9e705447b57ed9c9`) for the old structural question only. C1119 gave a four-group bridge that can identify the H/P contrast with separable nuisance, but the historical bridge was not observed. This extends the anonymous local bridge and asks about unknown individual face errors. It is not a model fitted to manuscript features.

## C1129–C1130: exact distance for the local repeated bridge

There are two quires. The target groups are P in the first and H in the second, both with the same hand/Currier category j0. A separate class X gives matched pairs across the two quires in m other distinct hand/Currier categories. Allow separate quire effects and a free joint hand-by-Currier effect for each category; the noiseless model predicts exactly the same feature value for all faces in a given class-cell group. The recorded faces counted for different groups are distinct. Write nP,nH for target group counts, and a_i,b_i for the two sides of each calibration pair.

The minimum face-level Hamming distance between two additive predictions with genuinely different P−H contrasts equals
`min(nP,nH, sum_i min(a_i,b_i))`.
If the difference between the two quire effects is unchanged between predictions, at least one target group must change; changing just its class effect attains the cheaper target group size. If that quire difference changes, at least one side of every calibration pair must change. Shift one quire effect, choose each independent calibration-category intercept to keep the larger side fixed, and change the target class effect oppositely to keep both target predictions unchanged. This attains the sum of the smaller calibration sides. The two cases exhaust the alternatives, including no calibration, when the contrast cannot be identified.

## C1131–C1132: robustness depends on both sides of the design

To recover the contrast uniformly under one arbitrary unknown face replacement in this exact model, the distance must be at least three. Thus both target groups must have at least three scored faces, **and** the calibration sum must be at least three. Two target faces per side cannot be repaired by adding arbitrarily many calibration pairs. The historical strict training rule asks for at least two faces per class overall with the matching hand/Currier category outside the held quire. It does not guarantee three faces in each fixed target group, and the H faces can be spread over different quires. Nor does it establish the matched calibration groups.

If multiple lists describe the same calibration category, deduplicate physical faces and combine each side's counts before taking the minimum. Treating repeated measurements of the same face or repeated uses of one observation as new disjoint faces overstates distance. The displayed result is exact only for the freely adjustable local nuisance effects and stated counts. Additional genuine constraints from the rest of a fixed design can increase the minimum over alternatives, but they are not supplied here. A different assumption with bounded interactions or natural within-group variations requires its own robustness model.

## C1133: what was and was not checked

The replay checks the formula over synthetic replication counts and small parameter changes. No actual feature, group incidence, face error, subject classification or manuscript reading has been established. This does not claim that such a validation sample exists or authorize acquiring it.

`node replay.cjs | diff - expected.jsonl`
