# C182-H | Can additional text rescue a failed flank match?

**At most four of the 16,093 K=16 starts could ever stay within two total errors on both flanks of length at least 64.** These four are unclassified, not passes. All four are ZL. No IT or RF start can do so. This is an arithmetic consequence of C27-H, not an additional comparison with the manuscript. K is the in-window recurrence cutoff, not the flank length.

The question deliberately drops the original minimum number of correct matches. It even lets each start choose its own two lengths and every permissible unknown width after seeing the reference. Keeping the original fixed dictionary, endpoints, source unit and manuscript block is essential. Existing known mismatches cannot be skipped or offset with new correct matches.

| K | Transcription | W starts | No legal 64 + 64 | Missing an initial correct on one or both sides | Otherwise fewer than 6 correct | At least 6 but over 2 errors | Old passes | Possible low-error count, allowing a stop at 64 |
|---:|:---|---:|---:|---:|---:|---:|---:|:---|
|16|ZL|4,821|3,221|2|2|1,596|0|0–4|
|16|IT|5,605|4,686|0|0|919|0|0|
|16|RF|5,667|5,011|0|0|656|0|0|
|11|all|284,948|193,776|321|1,388|89,087|376|376–2,085|

The four intermediate failure categories and old passes partition the starts within a row; the last column does not. Correct matches in the table are under minimum error on each side over the entire 64-slot flank. “Initial” means at this checkpoint, not necessarily at the first slot. Starts are counted by branch, not as independent passages.

## Argument

Let W be one fixed strict-bound representative core dictionary with fixed consumption endpoints. Let h be the shorter window per side. For any legal longer pair there is a prefix consisting of its first h slots on each side, in outward order; that prefix is legal with no greater total error. Thus every impossible prefix forbids continuation, and every prefix with minimum summed error at least 3 forbids continuation with at most 2. Of B feasible starts, C−P fail precisely the error test after their two independent minima have passed the other gates. Intersecting or filtering these known counts is unnecessary: all of those C−P are blockers, giving at most B−C+P. Every P uses an attainable minimum on each independent side, giving at least P only because stopping at h is allowed. The other B−C may have either status. In particular no sharpness claim for every branch. Requiring success at three shorter probes forces membership in all three individually attainable sets, bounding the count by the minimum of their counts within each branch; this is NOT a construction of simultaneous witnesses.

In particular, a continuation **preserving the successful width path** of any of the 55 K=16 passes at 32 cannot pass at 64 or beyond. Its earlier correct matches would persist. Each flank has a fixed number of trained slots, so minimizing its errors at 64 cannot reduce its correct count. The 64-slot prefix would then have passed all the old gates. The four unclassified starts are from the whole pool; we do not say they are among the 55. This does not apply to replacing the dictionary or accepting more errors.

The synthetic tests compare minimum error at 5,120 prefix positions with literal enumeration, then check 303,496 pairs of extensions of blocked prefixes (including infeasible prefixes). They also include six small constructions padded to 65 slots. The same recorded gate failures before the error test can mask both recoverable and permanently blocked cases. These examples are not estimates of the actual four statuses.

## Reproduction

Use Node.js offline from this directory. No downloads or writes.

    node extension.cjs --toys
    node extension.cjs --full

The full command checks the sibling `../c27h-both-flanks/expected.json` at its pinned SHA, not a re-reading of individual rows. Its 72 favorable cumulative vectors and three totals are checked against the first record here. Branch start counts, which that file does not give individually, are transcribed in record one from the separately checked C27-H aggregate (24-row source SHA-256 `a3d6220314d5f96a1142b72b9917f233e168896240c613676a878fec7839a5b2`), totaling 301,041. Two independent calculations gave byte-identical records from these aggregates; they do not constitute new independent source observations.

`expected.jsonl` contains compact JSON with LF:
1. [branch rows, totals by radius]. A branch row is [transcription,K,corpus,direction,starts,[[B,E,C,P] for h=16,32,64]], with B = both sides feasible; E = also at least one correct on each; C = also at least six correct in total; P = also no more than two errors. All four are cumulative.
2. Rows [K,transcription or *,starts,[[h,starts−B,B−E,E−C,C−P,P,B−C+P] for h=16,32,64],sum of branch-wise minima of P over the three radii]. This last upper bound is 0 for K=16 and 376 for K=11 across all branches. We did not identify the same starts across checkpoints.

No new key, source text, detailed alignment or claim of a linguistic decipherment follows.
