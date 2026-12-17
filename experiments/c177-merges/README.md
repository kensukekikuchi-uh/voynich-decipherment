# C177-A/B | Why merging signs can make two adjacent groups look aligned

**At the printed group boundary every successful comparison either removes the repeated units or depends on an unresolved terminal character.** None checks a required equality between two separately specified positions. This is a property of the printed examples and our explicit model, not of all possible readings.

## Inputs

Use the two source equality patterns a and b and the six-slot plus five-slot comparison R from [C176](../c176-mixed/). The alternative J comes from the first two groups printed in [Koen Gheuens, 28 August 2023, Conclusion](https://herculeaf.wordpress.com/2023/08/28/f116v-most-likely-readings-based-on-glyph-shapes/). The author describes the reading as tentative and emphasizes glyph shape. Two examiners independently obtained lengths 6 and 5 and the same equality pattern: [0,1,2,3,4,5] then [0,6,7,4,5]. We test these **as a candidate alternative for the Latin-script groups only**. This is not a second reading of the two manuscript-script groups. No new image observations. As in C176, R and the source patterns were supplied for mathematical verification, not independently re-edited.

## A result that does not need the enumeration

The two source groups have disjoint alphabets. Even joining adjacent symbols into units of arbitrary length cannot create a shared unit between the groups if units are identified by their exact strings. Under an aligned boundary, every repeated source unit therefore requires matches *within* one target group. Any nonempty fixed output requires at least one pair of equal letters there.

* In J, each target group has all distinct letters. Therefore no successful partition retains a repeated unit. Conversely, once all units are different, any pair of target strings of the specified lengths works: there are enough letters to give every unit at least one.
* In R, within each target group, the only possible equalities involve the unresolved terminal slot. A repeated output of length two or more would require two disjoint equalities, which a single terminal slot cannot supply. Even a one-letter repeat cannot compare two specified positions successfully.

This applies to an aligned boundary only. It does not require a greedy algorithm. Nor does it rule out grouping that identifies *different* symbol strings as a single underlying unit.

## Exact finite sensitivity analysis

Choose an arbitrary subset of the observed within-group adjacent source pairs as a common dictionary. Read left to right, consuming two symbols whenever the next pair is listed and one otherwise. Pairs never cross the boundary. A dictionary entry can be masked by an earlier match. Count distinct **partitions**, not dictionary votes. For a, 128 dictionaries yield 40 partitions; for b, 64 yield 24. Now apply C176's nonempty, variable-width, fixed-string test, without requiring different units to have different outputs. W preserves the group boundary. L consumes the same eleven slots, allowing the boundary to move or split a unit's output. Both orders of the two right groups are tested, each group internally unchanged.

| Source, right | W: successful partitions, either order separately | W: retaining a repeat | W: checking two specified slots | L: checking two specified slots, orders 6+5 / 5+6 |
|---|---:|---:|---:|---:|
| a, R | 30 / 40 | 6 | 0 | 8 / 6 |
| b, R | 6 / 24 | 0 | 0 | 2 / 0 |
| a, J | 24 / 40 | 0 | 0 | 0 / 0 |
| b, J | 6 / 24 | 0 | 0 | 0 / 0 |

The R successes with a specified-slot check in L correspond respectively to 25, 60, 5 and 0 combinations of partition and output widths. On a successful alignment, one such check does not force all the other checks to involve specified slots. Neither the partitions nor the widths carry probabilities. In particular, a high acceptance fraction can mean that the test has stopped constraining spelling. A translation would need independent semantic evidence.

## Replay

Node 22+, here, offline, no writes:

    node merges.cjs --toys
    node merges.cjs --full

The main code generates splits, checking that all visited decisions are consistent with one dictionary. Unvisited decisions are free, and their multiplicities must add up to the full dictionary count. Enumerating every dictionary on small examples confirms the partition sets. Further tests compare 792 cases against direct target compositions. Two implementations agree on the inputs and all 80 rows.

The two-line JSON record (compact ASCII with LF) contains: (1) hashes of both source patterns taken together and of the R and J overlap matrices, then for a and b the pair inventory size, dictionary count, partition count, counts by merges and hash of the ordered partitions; (2) rows keyed by source, right, order, mode, total merges (all dimensions zero-based in the orders above). Each row then gives partition count; partitions with legal widths, with a match, with a match retaining a repeat, with a match requiring at least one equality not touching a wildcard; the same four counts over partition–width combinations; and maximum required slot pairs among matches (null for no matches). No raw marginal text or proposed key is included.
