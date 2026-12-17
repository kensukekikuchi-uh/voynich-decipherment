# C225-J | A per-sign test of a two-part index

**There must be a pair of identical full labels in every one of the ten signs. At most four distinct spellings can be shared by different signs.** In fact the model makes a much stronger prediction about repetition within each sign. These are falsifiable consequences of a provisional set of assumptions, not measured properties of the labels.

## Assumptions and result

Use family C of [C222](../c222-separation/), the **conditional** profiles from a single-addition reading of the corrected label totals. This assumes 299 whole labels, each counted once even when comprising several words, with 238 singleton spellings and 25 repeated types. It also assumes a ten-sign by thirty-position separable index with at most one vacancy per sign. Arbitrary extra labels can appear outside the grid to bring the total back to 299. This is one hypothesis about the labels, not the conclusion of any source cited in the earlier tests.

C222 found ten distinct row codes and 26 distinct column codes in every feasible case. We now recover the only possible **multiplicities** of those 26 position codes, not the codes or the positions themselves: **23 singletons, two pairs and one triple**. Consequently:

* Without a gap a sign has two pairs and a triple in its 30 occupied slots. Removing a singleton leaves the same pattern. Removing a member of a pair leaves a pair and a triple. Removing a member of the triple leaves three pairs.
* Thus among the occupied slots every sign has at least **two** different repeated types and at least **three occurrences beyond the first**. Four or five signs must have lost a member of the triple. These are before adding extras. Additional observations can never undo an already present same-sign match.
* Among the occupied slots there are no cross-sign equalities at all. Even putting every additional observation in whichever sign most increases sharing, **at most 3 types with 9 vacancies, or 4 with 10**, can appear in multiple signs. At least **21 of the 25** repeated types stay within a single sign each. This tightens the earlier coarse lower bound of 18. A label which appears twice on different drawings of the same sign does not count as spanning signs.

## All admissible summaries

The profile column shows f2, f3, f4, f5, counts of label types occurring that many times in the final 299. A vacancy vector (z1,z2,z3) counts removals from the three classes of positions before deletion. d counts distinct **physical** positions among the gaps. Of the v−1 additions, h repeat a spelling remaining in the grid; g counts the grid spellings that thereby increase in frequency. w counts types represented only in the additions and at least twice. All integers in the indicated ranges occur.

|v|Profile|Vacancy vector|d|h|g|w|Largest spanning count|
|---:|---|---|---|---:|---:|---:|---:|
|9|19,3,1,2|0,5,4|2–7|5|3|0|3|
|10|19,3,1,2|0,5,5|2–7|6|3|0|3|
|10|19,3,1,2|0,5,5|2–7|6|4|0|4|
|10|19,3,1,2|0,6,4|2–7|5|3|1|4|
|10|19,3,1,2|0,6,4|2–7|6|4|0|4|
|10|19,3,1,2|1,5,4|3–8|5|3|0|3|
|10|20,1,2,2|0,5,5|2–7|6|4|0|4|

## Proof and replay

Frequencies in one full sign are the multiplicities of the 26 column codes partitioning 30 positions. Since 30−26=4, no multiplicity can exceed five. Removing one slot from each of v distinct rows reduces its spelling frequency from k to k−1 within each affected row. The 10 row codes are all distinct. Thus the count P_k of remaining grid types of size k is 10*p_k−z_k+z_(k+1). For each k contributing z_k>0 vacancies, between 1 and min(z_k,k*p_k) physical positions can be chosen: use every required one at least once and then reuse a chosen column in other rows. Combine disjoint k groups independently.

Allocate all remaining grid types in descending order of multiplicity i to distinct observed types of multiplicity j≥i. Keep all possible counts allocated among bins, decrementing capacities; this exhausts arbitrary renaming. A positive j−i contributes j−i to h and one to g. A leftover observed type of size at least two contributes one to w. Distinct types of either kind, but no others, can span signs. To realize the upper bound simultaneously, assign at least one increment of each affected grid type to a different sign and use two signs on every repeated outsider-only type. This is possible because external tokens are unbounded per sign; no assignment need respect a common sign total. Keeping each spelling to a single sign is possible as well.

The enumeration has 42 distinct summaries, not 42 arrangements. Projecting out the new coordinates gives exactly C222's 25 tuples. All 42 summaries and all 18 fields agreed byte for byte with a separate implementation. The main toy suite directly checks 743 choices of physical vacancies and column codes and 51,784 completed cases including assignments of the additions to rows, across eleven small shapes with code counts.

With the sibling C222 aggregate present, use Node.js 18+ offline:

```sh
sha256sum -c SHA256SUMS
node check.cjs --toys
node check.cjs --full
```

Both modes were checked in V8 with in-memory inputs. The single JSON line contains integer-lexicographic rows [v,f2,f3,f4,f5,p2,p3,p4,p5,z1,z2,z3,z4,z5,d,h,g,w]; pk counts position codes of multiplicity k in a complete row. Insufficient data on sign membership or a source that compares only parts of labels does not establish a pass or a failure. No sign assignments from the manuscript, individual strings, illustrations or transcriptions were used.

## C226-A and C227-Z: a test still to run

[Zandbergen's frequency discussion](https://www.voynich.nu/extra/labels.html) pools the ten surviving signs for the 299-label comparison. The overall number of singletons and the largest frequency do not identify which signs the repetitions fall in. Nor does [the comparison in section 17](https://project-zero1.com/voynich/en.html) of labels with words of running text measure the division of repeated labels by sign; see [C202](../c202-labels/). The restricted search did not yield a verified between-sign tally for this unit of analysis.

A separate, limited check of [a public discussion](https://voynich.ninja/thread-4829.html) did not recover a usable aggregate from the permitted narrative prose. Two readers separately received page results, but neither could verify an appropriate aggregate after filtering out examples, tables and individual labels. That does not prove a tally is absent. Neither a count by ring alone nor a count by page would suffice to merge all label groups into the same ten signs. **No agreement or contradiction with observed within-sign counts has been established.**
