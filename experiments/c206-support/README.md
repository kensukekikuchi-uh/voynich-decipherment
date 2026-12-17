# C206-P | How much must the edition change?

A three-total match is not enough. Among **359 different source items**, keep the totals of 398 occurrences of 主 and 338 occurrences of 主治. Those numbers do not specify how many items contain them. With the additional fact that 358 items contain 主, however, the V rule below is inconsistent with all three tested streams, even if the number of segments is **not** fixed at 330.

This is a post hoc necessary condition for a restricted model, not a test against a recovered author file. It does not identify the language of the manuscript or the historical breaks.

## A count immune to additional cuts

Use the 23 faces and first-reading P0 input in [C100](../c100-cohort/), the 276 starts shared by ZL and IT in [C115](../c115-editorial/), and the marker rules of [C205](../c205-marker-floor/). Keep all shared starts and do not cross face boundaries. Preserve order within each face. RF is a projection in the ZL paragraph address order, not native RF order. Split anywhere else, including inside lines. No cap on lengths. Each segment consumes a distinct source index in any order; not every index must be used. An item containing 主治 needs just one literal marker in its assigned segment. V allows any of three spellings, daiin, dair and laiin; U also accepts a segment with an unknown. No other demands are made.

Start with G, an upper bound on the number of credited segments after merging from 283 paragraphs to 276 shared starts. In the ZL and IT self-tagged streams, counts of occurrences of each spelling are the same before and after concatenating the same rows in face order. Every old occurrence survives, including overlaps. There are therefore no new ones at the seven internal merges. For RF, instead allow up to seven extra credited segments. In U grant one further credit for every unknown, even when it cannot help.

For n segments (276 to 359), at most G + (n − 276) can be credited. This is because a cut can increase the number of segments with a marker by at most one. So at least max(0, 276 − G) segments must lack a marker **for any n**. They require that many distinct items without 主治. Discarding, adding back or reordering whole unused items cannot change the inequality for this fixed 359-item pool.

## What follows from the source totals

Let A and B be the counts of items with at least one 主 or 主治 respectively. There are only 398 − 338 = 60 unpaired occurrences of 主. Every item in A but not B needs a different one. Hence B ≥ A − 60, also B ≥ 1. This bound is sharp on counts alone: place one 主 in each of A − 1 entries, all remaining 主 in a final entry, and allocate the 338 pairs to the last entry first, then singletons. It says nothing about whether a text with those counts was ever written.

|Stream|Rule|G|Minimum unmarked segments|Maximum B|Maximum A|Shortfall at B=319|Minimum shortfall if A=358|
|---|---|---:|---:|---:|---:|---:|---:|
|ZL|V|200|76|283|343|36|15|
|IT|V|196|80|279|339|40|19|
|RF projected|V|208|68|291|351|28|7|
|ZL|U|279|0|359|359|0|0|
|IT|U|208|68|291|351|28|7|
|RF projected|U|225|51|308|359|11|0|

These maxima are ceilings from this test alone. A zero shortfall is not a matching solution. A shortfall counts individual marker obligations that would have to be waived. Missing material between two whole discarded items does not waive any observed obligation. A missing interval inside one assigned segment may warrant one waiver; two clipped segments may need two. Do not convert these counts into physical losses without a model. Removing another internal start could relax the bound by one in the self-tagged cases and **two** in RF if a crossing literal appears.

The W1 comparator (first block with heading, Chinese Wikisource revision 2490492) has A=358 and B=319 in [C101](../c101-markers/). It is not established to be the exact file used for the published totals. To see why the totals alone do not suffice, take 169 items with two pairs, 60 others with one unpaired 主, and 130 with neither. Same totals, B=169, not excluded by the unmarked-segment test. This is an arithmetic construction, not a proposed edition.

## Preserving more of the comparator

Fix the histogram of 主 counts and the total 主治 count in each volume, **not** the 主治 histogram. Within volume, an item with z broad occurrences can receive 0 to min(z, cap) pairs. Sorting these capacities from largest to smallest and filling to target attains minimum pair support: no shorter prefix can hold enough pairs. A separate dynamic program minimizes occupied items over all integer allocations. Both give minimum support 92, 96 and 110 (298 combined). Further imposing a cap of five pairs per item, a comparator statistic, not an author claim, gives 94, 96 and 110 (300). The latter requires waiving at least 17, 21 and 9 obligations in V and 0, 9 and 0 in U. No claim that the allocation realizes an editorially plausible reconstruction.

## Offline verification

Keep adjacent C100, C101 and C115 directories, then with modern Node:

    node check.cjs --toys
    node check.cjs --full

Both code paths were tested in V8 with in-memory files; a separate implementation reproduced all output bytes. The toy checks cover 21,290 allocations, 6,654 target/cap checks, 294 aggregate cases (124 equality checks in a safe small range), and 59,395 constructive checks. No manuscript or edition text is acquired by this script.

The one JSON line contains totals [N, Z, T, A, B, Z−T, minimum B given A], three volume rows [N, Z, T, A, B, minimum B uncapped, minimum B cap 5], then the six rows [stream, mode, G, minimum unmarked, maximum B, maximum A, minimum waivers at actual B, at the global support floor, at summed volume floors uncapped and capped]. Z and T count occurrences; A and B count items.
