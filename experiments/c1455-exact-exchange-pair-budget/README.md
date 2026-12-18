# C1455–C1457: the exact smallest exchange-pair count compatible with an archived orbit size

This tightens the necessary concavity envelope of C1448–1450 (manifest ba08b4c650d1b69f17d0e9153ca33045fd3ff7c7093a6f1040f0b6e6b9a2eaeb). Source scope is the same frozen C950–956 anonymous values (README d67c42edd28027fcdd11d89e001e0ac147942aaade0e3f78ba77f25850c83a51, expected 4167eef5b2ee0ad4259905798962bdba59699428070cda8e180e526660f8263e). For a fixed assignment witness, require the product of the disjoint exchange group factorials to be at least 2^k, and sum of group sizes including matched rows outside the exchange groups counted as singletons to be exactly the old number M of matched intervals. We do not require any particular group shapes or addresses within the original case. No original material, named pairs, precise historical groups or source-dependent old solver are inspected.

C1455. The abstract minimum number of extra possible ordered interval–reference pairs is the minimum of B=sum g*(g−1) subject to those size constraints. Use exact budget units c=B/2. A dynamic program over the number of matched rows n and exact budget c tries the last group size g and uses the previous state with n−g rows and c−g*(g−1)/2. To avoid unsafe floating comparisons with the product target, take S=4096 and compute lower and upper integer bounds for S*log2(g!) from the exact bit length of (g!)^S and an exact power-of-two test. Sum those bounds over group choices, maximizing lower and upper separately in the recurrence. If the upper maximum is below S*k at a budget, no profile reaches the target. If the lower maximum is at least S*k, a profile reaching the target exists. The first possible and first certified budgets coincide for all twelve old inputs within the explored exact-budget range. A stored group multiplicity from the lower program is directly multiplied with exact BigInts and checked to have correct row count and factorial product. No actual old glyph or assignment edge appears in this calculation.

C1456. The exact abstract minima for main / independent partition separately are:

| Arm and edition | Extra ordered interval–reference pairs needed |
| --- | ---: |
| V / ZL | 4102 / 1620 |
| V / IT | 3878 / 1550 |
| V / RF | 4444 / 1568 |
| U / ZL | 5838 / 1806 |
| U / IT | 4574 / 1590 |
| U / RF | 4620 / 1568 |

M remains 329 for V / IT and 330 otherwise. A state's constructive example is only one anonymous group-size profile attaining these bounds; the replay does not identify the original profile or force the original eligibility graph to achieve this exact minimum. Different partitions are not pooled, compared by address, or treated as independent manuscript observations. The actual archive might support more possible pairs. The total possible pairs from an orbit is at least the table's lower bound plus M, not the number of pairs simultaneously assigned.

C1457. Abstract sharpness means no stronger lower bound can be obtained from the matching row count and factorial product lower bound alone, under this disjoint-exchange model. In a constructed graph each group could be fully connected to its own subset of indices, but the manuscript eligibility graph was not constructed from such partitions here. The result separates many possible pairings from a unique target and does not count possible meanings, verify any pair, or decipher language.

Run node replay.cjs and compare stdout to expected.jsonl. The new replay uses pure source-free integer arithmetic.
