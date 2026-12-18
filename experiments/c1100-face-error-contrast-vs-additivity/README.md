# C1100–C1106: estimating an H–T contrast and testing the additive model have different fault tolerance

| Fixed aggregate archive | README.md SHA-256 | expected.jsonl SHA-256 |
| --- | --- | --- |
| `experiments/c926-class-feature-loss/` | `6718b8e323bd9bfdcfbc6aefc084d0f38cab92c8401fc065955b160dde3a4672` | `77d0b6eb053046fc67d3438bb9dc5e0d91995f5b9133d3c0c8db3306bedd4390` |
| `experiments/c520-contrast-support-and-anchor-gaps/` | `cc810dfb0fc252d5ae24c7310b1dac7e0d1439a3878fe4623213167abc6d10c9` | `398e5b5388e4ece2638025372121dbba5ecf2efe94077bc5c059286493017a07` |

The archived metadata design has exactly one independent multiple-cell check of additivity: the H–T contrast at the two HT mixed cells, in quires A and H (quire H is distinct from illustration class H). Its other mixed-cell edges are BT, CT and HP; S is disconnected. C928 addressed a known missing face value, and C521 considered a whole quire as the fault unit. Here consider an **unknown individual face error** under a sharper idealization: in the absence of error every scored face has exactly its class-by-cell expected value. This deliberately ignores natural variation within such a group. No empirical feature values, exposures or face errors are supplied by the archives.

## C1100–C1101: two distances in the same design

This distance comparison requires at least one valid scored face in each of the four H/T class-by-cell groups. Let mA and mH be the smaller of the two scored class group sizes in each HT cell. For a conditional additive model the noiseless value is class effect plus cell intercept. A rival nonadditive model in this check may have separate class-by-cell values whose H–T difference varies between the two cells. Equip predictions with Hamming distance, counting numbered scored face outputs whose scalar value differs.

- **Test whether the additive contrast holds in both cells.** Relative to any additive prediction, an alternative with different H–T contrasts in the two cells must change some class mean in an HT cell. Because each class-cell output is repeated exactly over its faces by assumption, the two predictions differ at at least min(mA,mH) faces. Changing just the smallest group in these cells attains the bound and breaks the cycle equality. The issue is testing additivity, not estimating a contrast already assumed common.
- **Determine the H–T contrast assuming additivity.** Changing the H–T contrast forces at least one mean to change in **each** HT cell, so any two such additive predictions differ at at least mA+mH faces. This bound is attained. Shift class H and P by the same nonzero amount, leave B, C and T fixed, offset the HP cell and each single-class cell, and in each HT cell keep its larger side fixed using its own intercept. Only its smaller group changes. This construction uses the archived graph, not an assumption about individual faces.

For an unknown single arbitrary erroneous face under either candidate explanation, exact distinction in the worst case requires distance at least three. Distance at most two permits a hybrid received record within one replacement of both predictions; distance at least three rules that out by the triangle inequality.

## C1102–C1104: the actual count margins permit robustness only on the narrower question

Among six class-T faces, at least one belongs to each of the four T-containing mixed cells. The fixed anonymous HT T-side counts may be (1,1), (1,2), (2,1), (1,3), (3,1) or (2,2); H counts by these groups are not published. Thus the possible anonymous pairs of distances (test, contrast estimation) are **(1,2), (1,3), (1,4), (2,4)**. The old metadata do not specify which occurs or even whether all four groups have a valid scored face. The artificial completions do not infer a feature value or a face identity.

Testing additivity cannot be uniformly correct under one unknown arbitrary face error in this exact model: its maximum possible minimum distance is two. Estimating H–T **conditional on additivity** can be robust to one such error if at least one HT cell has two scored faces from each class (so mA+mH≥3); that is not guaranteed by the counts. The same data can therefore support robust estimation under a stipulated model without robustly testing the model itself. A known erasure is weaker and is a separate question. This analysis does not establish robustness of all illustration contrasts or a classification model's accuracy.

## C1105–C1106: what could actually be checked

The relevant minimal numeric inputs are the four scored face counts by HT class-cell group, after a frozen feature-validity rule, and an explicit defense of the model that noiseless repeats are exactly equal. The stored layout does not determine those valid feature counts or natural within-cell variation. The result is neither an assertion of an observed face outlier nor an identification of any drawing or word. A statistical test with real measurement variability requires a different error model.

`node replay.cjs | diff - expected.jsonl`

The replay embeds anonymous T-side options and checks small artificial exact cell completions with no source-dependent program, text, image or values.
