# C198-I | Can *one* column fit both counts?

**Yes, if a number can have more than one sign.** Even if both readings leave the **same** sign (number 7 in reading order) unassigned, there are 11 equality patterns on all 26 positions with the minimum 11 sign classes. All 11 have a higher match rate at lag 7 than at lag 8. This holds with either mask below. It is a statement about possible columns, not an identification of the actual signs on f49v.

[C196](../c196-lags/) found overlapping lag statistics; different columns could have supplied the two sets of statistics. Here the locations with the same sign must be identical throughout both readings. Each reading assigns its own number to a given sign. We use only model F: different numbers cannot use the same sign in one reading. A unique sign per number is *not* required.

## Conditions retained

* 26 text lines, with line 1 unpaired; 26 sign positions, including an unpaired sign t. Sign j before t matches line j+1; after t it matches line j. The first five signs differ. At offsets 0,2,3,4 from positions 2,10,17 the corresponding trios must agree (mask 29). Mask 31 adds offset 1. No other equalities are required.
* Count from 1 at line 2. In the uninterrupted seven-count, t=7,8,9. The five-count restarts at 1 after lines 8 and 15 with t=7,8,9; 9 and 15 with t=15,16; or 9 and 16 with t=22 through 26. Pair the three placements of one model with the ten of the other. The t values need not agree. The same-t observation above is a subset of the resulting grid, not a separate preregistered test.
* Yh counts equal pairs h positions apart on the original column without wrapping; Δ=18 Y7−19 Y8. Thus positive Δ means Y7/19 > Y8/18.

## What sign inventory would rule out joint fit?

Fewer than 10 classes preclude a joint fit. The minimum per placement pair is 10,11,12 or 13 classes for respectively 7,15,7 or 1 of the 30 pairs under each mask. At the minimum, 19/30 pairs allow positive Δ. At **some** class count, all 30 do. These are existence results: each placement pair may use a different column.

|Distinct classes|Placement pairs admitting a common pattern|Of these, positive Δ (mask 29)|Of these, positive Δ (mask 31)|
|---:|---:|---:|---:|
|10|7|7|7|
|11|22|16|16|
|12|29|25|25|
|13|30|29|29|
|14–15, each|30|30|30|
|16|30|30|0|
|17|30 (mask 29 only)|30|not possible|
|18|30 (mask 29 only)|0|not possible|

At the upper endpoint the only equalities are the required trios. They contribute the same number of matches at lag 7 and lag 8, so Δ is negative. We do not know the number of classes in the actual 26 positions, or that these placements exhaust historically plausible alignments.

## Derivation and checks

Contract each required trio. The resulting 18 or 16 sites are the maximum possible class count. Give each site two tags, one for each model. An unpaired position has a missing tag. A class may contain only sites whose specified tags agree in both coordinates. The first five positions already carry distinct numbers. Distinct complete tag pairs require different classes; in these 60 cases each incomplete pair can join an existing compatible class, so this bound is attained.

Assign each site either to one compatible existing class or to a new class, in order of first appearance. This counts each partition once per pair of placements, not once per naming. Retain multiplicities and self-edges in the three lag graphs. A second count uses Stirling numbers within each complete tag pair, followed by all joins and new classes for the one or two incomplete sites. A pattern can occur for multiple placements. Do not add counts across placements as if they were distinct columns or convert fractions of these counts to probabilities.

From this directory, offline with modern Node and the adjacent pinned C196 aggregate:

    node check.cjs --toys
    node check.cjs --full

Both paths checked in V8 with in-memory file inputs. The small-instance reference generates all partitions before contracting the sites (100 tests, 426 valid partitions). A separate implementation matched the full 26-placement input and 416 result rows byte for byte. The first line of expected.jsonl has [mask, period, t, cuts]. The second has [mask, t7, cuts5, t5, class count, partitions, Δ-positive, Δ-tied, range Y7, range Y8, range Y15, range Δ]; each range is [minimum, maximum]. No transcription, individual assignments, proposed key or external input is needed apart from the recorded C196 aggregate.
