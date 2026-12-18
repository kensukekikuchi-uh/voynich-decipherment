# C494–C497: is the fixed second cue glyph useful on held editorial boundaries?

This audit uses previously verified C433–C435 aggregate counts and the exact archived method source. B is the same fixed two-letter cue selected in the r2 S group. Panels r1 and r2 are on the same physical folio; r2 S supplied the cue, and results there are descriptive, not independent held transfer. P and S denote historical transcription record roles, not independently established meanings. No cue spelling or source data is read or emitted.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c433-matched-editorial-roles/expected.jsonl ../c433-matched-editorial-roles/replay.cjs | diff - expected.jsonl
```

The earlier replay bytes are checked but not executed.

## Remove reuse of the same type inside matched comparisons (C494)

C435 compares all P and S types at the same length after dropping known training types, shared types and types without a linear occurrence of B. It records whether B is initial in each role. Each observed two-by-two table at a length is the outer product of the counts classified as initial/noninitial in P and S. Bounds from the same earlier C434 length aggregates determine the factors uniquely in the scored lengths. This yields only anonymous counts, not specific words.

Give any one eligible type at most one partner at its length. For H, the largest pair set has four pairs; there are 24 distinct matchings of anonymous type slots. Six have two P-only positives and eighteen have three; none has an S-only positive. In the narrower cross-editor agreement samples, the largest set has three pairs. In all four possible matchings there are two P-only positives and no S-only positive. These are the same in both normalization arms. The finite directional contrast survives removal of reuse across pairs **in these selected same-length comparisons**. The 24 and four matchings are not observations, draws or proof of independent evidence.

## Compare the entire cue only within types beginning with its first symbol (C495)

From C434, consider the types whose first character is B's leading symbol. Subtract any types shared by P and S, as in C435. The agreement P and S samples are subsets of the same-mode H samples. Strict is also a subset of padding removal: already valid words, their alignments and the fixed exclusion vocabulary do not change. All four relevant intersections contain exactly one type, so they contain the same shared type. In strict agreement P no type has the leading symbol both initially and internally (4 + 1 − 5 = 0); in strict agreement S, its only type starting with that leading symbol also has it internally (1 + 10 − 10 = 1). The same normalized type cannot have opposite internal presence. Thus the shared type does not begin with B's leading symbol and removing it leaves the conditional denominators unchanged.

Within the initial-leading-symbol subsets, the entire B cue starts 7/8 P types versus 1/2 S types in strict H; 8/9 versus 1/2 with padding removal. Agreement yields 3/4 versus 0/1 in both arms. This is a small, descriptive, not length-adjusted comparison, with at most two S types in a denominator. It neither establishes an effect of the second letter in general nor makes a boundary rule.

## Score the incremental letter on the same aligned boundary opportunities (C496)

In the C433 historically aligned H/F P chunks, B2 predicts a cut if the fixed full two-character cue is immediately to its right; B1 uses just its leading character. B2's predicted cuts are a subset of B1's. On r1, B2 preserves the same one false positive but drops one of three true positives, so precision falls from 3/4 to 2/3 in both normalization arms. The dropped true positive was before a complete eligible word of at least four characters, so it had two-character lookahead. The retained false positive is also callable at two characters. Thus the difference is not explained by an end-of-chunk gap failing the lookahead test. On r2, true and false counts are the same (1,7), so the set of predicted gaps is unchanged. A frequency pattern inside accepted written forms and improved prediction of actual shared editorial dots are different outcomes. C433's dots do not independently certify original word boundaries or plaintext.

## Remove one accepted type and then rematch (C497)

Treat the eligible type inventory as fixed except for losing one type completely from one role. Remove each possible anonymous type at a previously matched length, then re-optimize the number of pairs and score **all** maximum matchings. Removing a type at an unmatched length leaves the result unchanged. In H all resulting maximum sets contain three to four pairs, and P-only minus S-only positives stays between one and three. In the agreement comparison there are two to three pairs, and the directional count stays between one and two. Both normalization arms have the same count ranges. This is robustness to one whole-type omission in this finite diagnostic, not robustness to recoding characters, adding new evidence, extending across physical folios, or reselecting B.
