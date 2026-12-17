# C185-A | How many lines and signs would have to be unpaired on f49v?

**With one unused line and one unused sign, both descriptions of the numeral positions fit a five-count with two resets in exactly ten ways.** A continuous count is also possible, but requires at least three unused lines and three unused signs. These are model requirements, not observations of missing material.

## Why allow gaps?

[C181](../c181-counter/README.md) used two alternative starting points under a forced one-to-one correspondence. Here we impose both descriptions literally but let the two columns have different registration. Zandbergen describes numbers 1–5 beside [text lines 2–6](https://www.voynich.nu/q07/index.html) and beside the [first five isolated signs](https://www.voynich.nu/writing.html). These are references by one author to two kinds of position, not independent observations. We force sign j to pair with line j+1 for j=1 through 5. Of 26 lines and 26 signs, the others may be unpaired. All pairs must preserve order strictly. Line 1 is necessarily unpaired. The number k left out is equal on both sides.

A [published interpretation](https://www.cascade.training/pages/corpus-review/voynich.html) supplied the conditional starts 2, 10 and 17, previously recorded in C181. Treat these as **sign** indices. This does not confirm the patterns or attribute a five-count to that source. For each chosen offset r within 0 to 4 we require all three signs (2+r, 10+r, 17+r) to have partners, and those three lines to have equal values. No other cross-sign equalities or inequalities are imposed. Model the **text lines** as a cyclic count from 1 to 5, including unpaired lines. The first line starts at 5 so that the second is 1. A break after any line from 1 to 25 restarts the next line at 1, even if that leaves the phase unchanged. Lines 2 through 6 must still have values 1 through 5. The model does not infer any written sign values outside these constraints.

## Results

| Number of breaks | Minimum k per side | Number of solutions at this minimum, offsets 0,2,3,4 | Possible lines before breaks at that minimum |
|---:|---:|---:|:---|
| 0 | 3 | 50 | No break |
| 1 | 2 | 10 | 9 or 10 |
| 2 | 1 | 10 | (8,15), (9,15), (9,16) |

The table also holds with all five offsets. Requiring only r=0 gives the same minima but 2,025, 225 and 32 solutions, respectively. At k=1 and two breaks, the four-offset model permits an unmatched sign at 7–9 for (8,15), 15–16 for (9,15), and 22–26 for (9,16). The **middle pair**, absent from the forced-pairing version of this test, is a consequence of changing the alignment assumption. With a single skipped sign, earlier signs map one line ahead and later signs map straight across.

## Checks

Each solution is a pair of a break set and a partial correspondence. We do not order omitted lines relative to omitted signs. Before adding any equality constraints the number of correspondences at k is choose(21,k) × choose(20,k−1). The counts of break sets compatible with the five numbers are 1, 21 and 210. For each set and each allowed common value at the one offset not already fixed by the numbers, count sign prefixes by last occupied line and number of omissions. Skipping an optional sign preserves the line; pairing adds all counts from smaller line indices. All counted integers are within the safe range. A separate direct check tries every possible single omitted sign. Small examples were also checked by enumerating partial correspondences. Two independent implementations agreed on both records including all nine rows and the digests over all cut-specific counts.

No probabilities are assigned to these combinatorial counts. No new image or transcription observations were made. Real paragraph boundaries, precise registration, dating and the interpretation of the visible numbers remain unverified.

## Offline replay

Run here with Node.js; no network or writes:

    node offset.cjs --toys
    node offset.cjs --full

The first record of expected.jsonl contains the 21 unconstrained correspondence counts, the three cut-set counts and three SHA-256 digests of [cuts, line values] lists. The second contains rows [mask, number of cuts, minimum k, SHA-256 of [cuts, counts by k] rows, total counts by k, number of positive cut sets by k, cut sets attaining the minimum, [cuts, possible unmatched signs] for k=1]. Masks are sums of 2^r. Counts start at k=1; cuts sort numerically then lexicographically. Each digest covers a compact JSON array followed by LF.
