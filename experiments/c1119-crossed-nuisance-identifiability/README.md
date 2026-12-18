# C1119–C1123: a class contrast blocked by free cell offsets may be identifiable with separate nuisance effects

Use the fixed metadata summaries `experiments/c257-illustration-support/{README.md,expected.jsonl}` (SHA-256 `b8b6e5fd453dc6ae52f58fe1f3d61171854be827841ae769283ccf68fd71d871`, `dcab9680cd2753466672e4a09c404c98d0c5b8ff6698dc8e9e705447b57ed9c9`) and `experiments/c926-class-feature-loss/{README.md,expected.jsonl}` (SHA-256 `6718b8e323bd9bfdcfbc6aefc084d0f38cab92c8401fc065955b160dde3a4672`, `77d0b6eb053046fc67d3438bb9dc5e0d91995f5b9133d3c0c8db3306bedd4390`). In the existing strict ZL design the H/P held comparisons are all in quire O. The training requirement asks for the same hand and Currier category as the held pair, with at least two training faces per class outside O. The qualifying P training faces are in only one other quire. Under unrestricted **joint** quire/hand/Currier cell offsets, C929 established that excluding all of O leaves no connecting class edge for P. Here we ask a different question under a smaller model, not retrying the same fit.

## C1119–C1120: a sufficient crossed comparison, if actually present

Assume that the expected feature is a class effect plus **separate** quire, hand and Currier main effects, with no interactions. Let P be observed in quire q1 and H in q2 with the same hand/Currier pair. That difference contains the wanted class contrast plus the q1–q2 effect. If some class X is observed in both quires at another shared hand/Currier pair, its difference gives exactly that quire effect. Subtracting it identifies the class difference from these four group means. This additional pair of X groups need not share a full cell with either P or H. Such a bridge is not sufficient under the old unrestricted joint cell offsets. It is sufficient under the new separable model, not necessary in all designs. The cancellation for this bridge also allows a shared hand-by-Currier adjustment, provided quire is still separable from it.

Conversely, if the qualifying P quire contains only P in the training incidence and all training P faces are there, P can be shifted by a constant while its quire effect shifts back, changing the requested contrast without changing any prediction. The strict training rule by itself does not rule out that configuration.

## C1121–C1122: same published summaries, both outcomes possible

The replay constructs two anonymous artificial metadata completions with 194 faces, the reported class totals, 21 cells, 26 occupied groups and the same five mixed support groups. They reproduce the old eligibility summaries (ZL four pairs before training filtering, three H/P pairs on four faces after, one held quire; no eligible pairs in the two other artificial versions). Both satisfy the qualifying training hand/Currier rule, and P's qualifying training faces remain in one quire. Moving just two artificial single-class H groups into the P quire and the comparison H quire, with a common hand/Currier pair different from the one used by the P/H training comparison, constructs the crossed contrast without adding a mixed cell. The additive separate-nuisance design identifies H/P after excluding O in this completion but not the other one. Free cell means still fail in both synthetic completions. These anonymous configurations prove the published summaries alone cannot decide this extension; they are not estimates of the actual incidence.

To determine the structural question would require only the occupied anonymous rows (class, quire, hand, Currier) and the frozen definition of which quire and faces are excluded. For a group-level linear design, the contrast is estimable precisely when appending that contrast row does not increase the exact rank. No raw word, line, face feature value or fitted classifier is needed for that structural check. The actual occupied row design was not obtained here.

## C1123: limits

The separate-effect assumption is a stronger statistical pooling assumption, not a claim that hands and quires in the text really behave that way. In particular it does not undo possible class interaction or establish classifier performance. This checks existence of a possible contrast, not an independent manuscript reading, depiction identity or semantic prediction.

`node replay.cjs | diff - expected.jsonl`

The replay uses artificial metadata and exact integer rank. It reads no original face data or strings.
