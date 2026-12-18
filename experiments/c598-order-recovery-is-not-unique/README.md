# C598–C600: high location recovery need not identify the entire order

Use only the audited C248 aggregate from one fixed Latin Macer edition. The 77 true indices come from the digital chapter-title/body associations, not a reconstructed physical folio sequence. The exact-word rule E is nested in ending-relaxed S: every E hit remains an S candidate. For this exercise an “other” chapter is a different index, even if it legitimately mentions the same plant. The code reads only previous aggregate and method bytes and does not execute the predecessor or read the text.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c247-known-herb-names/expected.jsonl ../c247-known-herb-names/replay.cjs | diff - expected.jsonl
```

## C598: the identity scores higher than every fully wrong assignment, but is not unique

Score an assignment of the 77 query indices to the 77 chapter indices by how many land on an accepted candidate for that query. With a fixed-point-free assignment, the maximum score is at most the number of queries that have any candidate at a wrong index: 13 for E and 28 for S. The known indexed order scores 43 and 67, respectively. Any assignment tying or exceeding it must fix at least 30 of the 32 E own-only queries and 39 of the 42 S own-only queries: all the other possible gains together fit within the wrong-capable query budgets. Those are necessary conditions, not demonstrated sharp lower bounds.

However, there are guaranteed alternative assignments with exactly the same overall score. Under E consider only the 34 queries without a known-index hit. Only two of their rows have any wrong-index hit, both in the odd-query group. Of eight wrong-index hits in that group, at least five are already consumed by rows that also have a correct-index hit. So the 34-query subset can contain at most three off-diagonal hits. Its 33 cyclic rotations move all 34 indices, and each relevant off-diagonal hit can occupy only one rotation. At least 30 of those rotations therefore tie the original score exactly, holding the other indices fixed.

Under S all seven queries with no hits can be rotated without changing the total. In addition the odd-query subset has two wrong-only rows and at most 13 wrong hits on those rows (23 minus at least ten hits consumed by the rows that also have their indexed chapter). There are 14 possible edges from those two rows to the seven completely unscored chapters. One such edge must therefore not be a hit. Start with that edge and visit all seven unscored rows once before returning to the wrong-only row. At least the 6! possible completions of that eight-position cycle preserve the original score and move eight positions. The counts do not identify the relevant indices or imply that exactly eight is the limit.

## C599: a fully wrong assignment need not have zero hits

For either rule, there are more off-diagonal accepted pairs than distinct queries with any off-diagonal pair. Therefore one such query has at least two distinct wrong targets, and a different such query has at least one. Assign the first query to a target different from the second's target. Those two off-diagonal pairs can be completed to a full fixed-point-free assignment: after removing the two assigned rows and columns, a remaining row forbids at most its own column, and any two remaining rows together can use all remaining columns. Thus the best fully wrong assignment has at least two hits, although the actual maximum is unknown and remains bounded above as in C598. This is a synthetic index assignment constrained by observed anonymous margins, not a proposed alternative historical order.

## C600: nested search rules hide opposing moves behind the net total

The row states are (own only, own and other, other only, no results). With nested candidates a result can gain the own or the other category but cannot drop one. E to S margins are (32,11,2,32) to (42,25,3,7), and the archived transition totals give 24 newly included own targets and five losses of prior own-only uniqueness. Let k count E other-only rows that gain the own chapter. The data allow k=0, 1, or 2. The 32 former no-result rows then split as (15, 9−k, 1+k, 7). The increase from two other-only queries to three is only a net: there can be 1–3 newly other-only queries and 0–2 former other-only queries now also finding their own chapter.

The independent aggregate verification checked these possibilities in the separate odd and even query subsets. Both former other-only rows are in the odd subset; its no-result transitions are (9, 3−k, k, 3), while the even subset's are (6, 6, 1, 4). All three configurations can match the published wrong-pair counts before and after relaxation by assigning distinct wrong chapter indices within a row and retaining the original ones. These are sharp anonymous margins under inclusion, not reconstructed actual search outputs or evidence that the method transfers to the manuscript.
