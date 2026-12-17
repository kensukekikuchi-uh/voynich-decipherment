# C222-D | Can the hypothetical outsiders have a vocabulary of their own?

**With the strictest pair of frequency profiles, no. At least five of the extra tokens must repeat spellings on occupied grid slots.** This is a prediction from an assumed layout and a provisional reconstruction of the list totals, not an observed set of exceptions.

## C221-Z: A source-scope check

A scope check, not another observation of labels. Two readings of the prose in the [Quire 10 catalogue](https://www.voynich.nu/q10/index.html) agree. The Pisces entry f70v2 describes 29 figures with one star each plus two stars by the fish. Of 30 zodiac labels, 29 are by the figures and one by one of those two central stars. The page has 33 text loci in the catalogue; that is not the label count. A relationship to 30 degrees is the cataloguer's interpretation, not a verified reading. The f70v1 entry describes part of Aries: 15 figures with stars and 15 nearby labels; two circular lines bring the catalogue total to 17 loci. Neither strict individual pairing nor the absence of any other star needs to be assumed. The central month texts, attributed to another hand, are not included as additional zodiac labels.

Each row in scope.json refers to a catalogue item, not a personal identification from a photograph. Fields are [folio, figures, stars associated with figures, other stars expressly counted, labels near figures, labels near other stars expressly counted, total zodiac labels, total text loci]. Null means no additional count used, not a demonstrated zero. This refines [C210](../c210-hands/); the catalogue entries are not new independent observations.


The grouping for [the published 299-entry list](https://www.voynich.nu/extra/labels.html) is not identified by these two entries. In particular one cannot conclude that every sign has 30 figures with one label per figure or that a more central label is an exception of any kind.

## The conditional calculation

Use S-U from [C220](../c220-vacancies/). Ten signs of thirty nominal positions form a hypothetical grid; two complete spellings are the same exactly when both the sign code and position code coincide. Either axis can reuse codes. Remove v positions in v different physical rows and add v−1 labels, unconstrained in spelling. The profile targets A, B, C are defined there. C is the most restrictive reading of the rounded summaries and correction in [C212](../c212-ranks/), not a verified correction. We now allow the extra labels to repeat among themselves, asking whether they can be entirely disjoint from what remains of the grid.

* A (counts only): the first fit with a separate vocabulary is at five vacancies. One of the 37 profiles feasible at that budget allows it. At ten vacancies 48 of 272 feasible profiles allow it.
* B (rank and weighted-count conditions): it first becomes possible at ten vacancies and only for one of the 48 feasible profiles at that budget. Under every fit in B, all ten row codes are different. Column codes number 25, 26 or 27.
* C (the additional correction hypothesis): no fit with a separate vocabulary. All feasible cases have exactly ten distinct row codes and 26 distinct column codes. The possibilities below are **joint**: d counts distinct physical columns with at least one vacancy; h counts tokens among the additions whose spelling occurs on at least one occupied grid slot.

|Target counts for frequencies 2,3,4,5|Vacancies|Added tokens|d|h|
|---|---:|---:|---:|---:|
|19,3,1,2|9|8|2–7|5|
|19,3,1,2|10|9|2–8|5|
|19,3,1,2|10|9|2–7|6|
|20,1,2,2|10|9|2–7|6|

Each displayed integer in each range is feasible. No actual order was assumed. A match to another added token alone is not included in h.

## What to check on an inventory by sign

In B, every row must have at least 29 occupied slots and at most 27 distinct grid spellings. So each contains at least two occurrences after the first of a spelling. In C the lower bound rises to **three in every sign**. A split drawing is not necessarily a whole sign. Among occupied slots, different signs share no spelling, because they have distinct row codes.

If even the additions are assigned to signs, at most h distinct spellings could link signs through an addition matching the occupied grid. At most floor((v−1−h)/2) more could do so through the additions alone. Thus in C, at most seven of the 25 repeated types can occur in multiple signs. **At least 18 must be confined to a single sign each.** These are necessary but not necessarily sharp conditions; the bound ignores how the remaining types were filled. We have not assigned additions, matched physical names or checked how many such repetitions exist in the manuscript.

## Why the enumeration is exhaustive

Whole-label frequencies in the full grid are all pairwise products of parts in two integer partitions. A deletion reduces the number of tokens in repeated types by at most two; additions never reduce that number. This yields the safe filter 61+2×10=81 on the full grid. For each retained partition pair, assign explicit vacancies or none to each row whose code repeats. For the other rows the choice matters to frequency layers only through the multiplicity of the column code: if that is k, layer k loses one count. Group columns by this k. If a group has t columns already chosen among w available columns and receives b vacancies from the remaining rows, the attainable numbers of distinct columns used there are precisely the integer interval [max(t,1{b>0}),min(w,t+b)]. Introduce any desired number of unused columns and reuse one as needed. The groups are independent; summing their ranges leaves no holes within this fixed case.

For a residual grid profile with P_j types having count at least j and target T_j, one needs P_j≤T_j at every layer. Let g_j count the target types of that size or larger used solely by added tokens. There must be g_1=T_1−P_1; for j=1..5 require 0≤g_j≤T_j−P_j and 0≤g_j−g_{j+1}≤f_j with g_6=0. These conditions suffice: choose the indicated unused types, sort remaining capacities and grid types in descending order and match by rank. The layer bounds guarantee that every matched target can hold its grid type. Each remaining capacity in a matched type contributes one shared added token; the total number of such tokens h is v−1 minus the sum of g_j. This distinguishes repeated spellings among additions from those shared with the occupied grid. The special X rule needs exactly v−1 new singleton types and no other additional occurrences.

## Reproduction

From this folder, with the sibling C212 and C220 files present, use Node.js 18+ offline:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

Tests include 13 small shapes, 61 target/shape instances, 15,869 physical deletion cases across those targets and 593,120 full assignments of observed type names. The full run checks all twelve earlier profile masks for S-U, S-X, R-U and D-U. V8 tests used in-memory inputs. A separate implementation produced the same compact output.

The first field in the single JSON line is an array of rows [family,v,number feasible,number allowing h=0,possible row code counts,possible column code counts,possible d,possible h,possible (d,h),digest]. The SHA-256 digest is over compact JSON with LF, sorted lexicographically by integers, of all rows [f1,f2,f3,f4,f5,tuples] including impossible targets with empty lists, where fk counts types appearing k times. Tuples are distinct integer-lexicographic [row codes,column codes,d,h]. The second field gives nonempty C rows in full, prefixed with v. No individual label or location data are included.
