# C145-L | Can the printed discrepancies share a scale? Do both extra marks survive?

**Yes under a particular rounding convention, not under a single ordinary rounding rule.** The eleven intervening lengths in [Stolfi, #801, 24 August](https://www.voynich.ninja/thread-4746-post-90141.html) include examples rounded in different directions. The display is not simply the result of multiplying the printed Han counts by five. This follow-up concerns numerical consistency, not a proposed translation.

For each row let h be its nominal Han gap count, e the letter count and p the printed signed discrepancy. The implied predicted length is e−p. The following intervals require one common rate r with 5 < r < 6. The final columns give the number of rows matching three fixed rates, including the boundary value 5 for comparison.

| How the prediction is rounded | Common rates | 5 | 371/72 | 361/72 |
|---|---|---:|---:|---:|
| Always floor | none | 4 | 7 | 4 |
| Always ceiling | none | 4 | 3 | 7 |
| Always nearest with halves up | none | 4 | 4 | 4 |
| Truncate **the signed error** e−rh toward zero | (5, 61/12] | 4 | 6 | 11 |
| Allow either floor or ceiling on each row | (5, 36/7) | 4 | 10 | 11 |

For positive p, truncation means e−p−1 < rh ≤ e−p. For negative p the inequality becomes e−p ≤ rh < e−p+1; p=0 allows the open unit interval on either side. All comparisons were exact, including open endpoints. There is no unique scale. The later ratio 361/72 is an arithmetic test value; it is **not** evidence that the author used a later version to create the earlier table.

The accompanying example mixes 63 and 62 for the same length, and the prose list following a count of eight contains seven spellings. Removing one item from the eight table entries reproduces that list in just one way. We do not correct the source or infer why.

## Extra constraints

The earlier table contains two further marks besides the eight examined in [C144](../c144-connect/). We held that earlier minimum-edit connection fixed and searched for **unchanged** copies of the two extras inside their corresponding gaps of the [September display](https://voynich.ninja/thread-4746-page-84.html). Each has one possible position, and they can be used jointly without overlap. The joint constrained edit distance remains **21**, the unrestricted minimum. This demonstrates that both tables retain a common structure under the registered alignment. It does not solve the meaning of a mark or show that the examples are independent.

## Replay

Two implementations replayed C143 and C144 before evaluating this test and agreed on all summary bytes. Protocol 695e4a83a631cc124fc13453d1dbb6f3fe25b9ed6aa9f2eac02c5987c8591e75; independent comparison 55100f38d18ea5ee4d81cc1be3c5d92087da6b70e2fd437879695c572e6d7918.

From this folder using Node 20+ with the pinned C143 and C144 siblings:

    node ratio.cjs --toys
    node ratio.cjs --aggregates
    node ratio.cjs AUGUST.txt SEPTEMBER.txt

Use the permitted extracts described in [C143](../c143-tables/). Include the list from the August post in a line prefixed with L71: in the first file, starting before the phrase introducing the list and ending after the sentence. No downloads or data writes. Real source checks ran in V8; synthetic and aggregate routines were checked in Node with in-memory pinned siblings, not as a completed disk replay.

The first expected line commits the earlier three input/result records. The second stores the five interval results (reduced lower numerator, denominator, endpoint-included bit; then the upper triple, or an empty interval), a list audit [stated count, list count, valid single omissions, absolute errors ≥5, initial error −7 indicator, two largest magnitudes with repeats], and extra-mark diagnostics [admissible placements, minimum, ties, preserving 21] for first/second/joint. The CLI does not reconstruct the prose example's 63 versus 62 observation, which was inspected directly. No original text, individual data or correspondence table is included.
