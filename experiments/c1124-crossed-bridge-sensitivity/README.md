# C1124–C1128: how strongly a crossed comparison depends on separable nuisance effects

C1119–C1123 (`experiments/c1119-crossed-nuisance-identifiability/{README.md,expected.jsonl}`, SHA-256 `e6a5b16045fc54e124bca563ad42aecb253096c98a5d4f37226b941b75db1364`, `7e29396d45e202329985e49567bb1e5ca2a55657fe77feac6b772aa06a4f4d55`) constructed anonymous configurations where a four-group contrast can identify H/P in a separable nuisance model, but not under unrestricted cell offsets. Here quantify how such a bridge responds to a violation of separation. None of the actual group means or the availability of the bridge was determined.

## C1124–C1125: derive a sensitivity bound, not an identification claim

Write j for the joint hand/Currier category. The four hypothetical means are P at (q1,j0), H at (q2,j0), X at (q1,j1), and X at (q2,j1). Under class effects and separable quire and category effects, their signed contrast D = P(q1,j0) − H(q2,j0) − X(q1,j1) + X(q2,j1), equals the H/P class difference P−H. Add an interaction eta(q,j) as another nuisance. Then D equals that class difference plus eta(q1,j0)−eta(q2,j0)−eta(q1,j1)+eta(q2,j1), i.e. the change in the quire contrast between the two hand/Currier categories.

When the four cells are distinct and the only interaction constraint is that each cell's eta has absolute value at most epsilon, the possible bias has the exact local range [−4 epsilon, +4 epsilon]. The endpoints are attained by choosing the four signs accordingly. A separately justified bound on the **change of the quire contrast** would apply directly. If both comparisons use the same joint category, the interaction cancels exactly, but that requires the direct mixed cells absent in the stated training problem. Unrestricted interactions reduce to the old free-cell nuisance model and cannot justify this bridge by themselves.

## C1126–C1128: what a signed interval would actually establish

If each of the four measured group means is instead given by an interval, compute the low endpoint of D by taking low endpoints at positive signs and high endpoints at negative signs, and conversely for the high endpoint. Enlarge by 4 epsilon on each side. This gives the exact local class-contrast interval when the four mean intervals and four interaction bounds are freely compatible with otherwise free local nuisance terms. Additional linked observations can narrow it, so do not claim the resulting interval is exact for the full historical study.

A positive sign is protected within this model only if the lowest allowed D already exceeds 4 epsilon; a negative sign has the reverse inequality. With exact given means, the smallest epsilon for which zero is possible is |D|/4 in the local model. These are sensitivity thresholds, not an estimate of manuscript variance. A future diagnostic could hold X fixed and measure it at j0 in both quires as well as at j1; its double difference would measure the interaction contribution directly under this model. The old archive has no such crossed observations. Neither independent scalar feature values nor interaction bounds are available. This audit fits no classifier and confirms no word, illustration subject or manuscript reading.

`node replay.cjs | diff - expected.jsonl`

The replay checks signed endpoint arithmetic on synthetic intervals and interaction bounds. It accesses neither source files nor previous source-dependent programs.
