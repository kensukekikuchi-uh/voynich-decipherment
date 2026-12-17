# C157-D | Can two links match under the very same cuts?

**The main comparison still misses its 5% criterion.** On the two selected public examples, the real character assignment ranks 3,594th out of 40,320 (8.91%, including ties). The assignment maximizing this score recovers only **3 of 8** actual links. A stricter secondary comparison ranks higher, but one of eight omissions loses that advantage; the tied best assignments preserve just 2–3 links.

This continues [C151-P](../c151-marginals/) using J. Stolfi's public examples [834](https://voynich.ninja/thread-4746-page-84.html) and [1033](https://voynich.ninja/thread-4746-page-104.html), not the manuscript originals or a held-out test. Reuse the pinned 15 gaps, the unique minimum-error choice in the first item, five selected marker positions in the second and the eight non-marker characters occurring once per item. The other 87 non-marker occurrences impose no spelling equality. Different characters may share a spelling. All nonempty cuts of each gap using widths 1 through 12 count equally.

## Interpretation

For an assignment and a joint cut, let Z count matching links of at least t letters. C151 measured the mean of Z. Here the score is the mean of Z(Z−1)/2, the number of unordered **pairs of matches**. A cut with three matches contributes three pairs, not one. This score also bounds the share of cuts with two or more matches from above. It is neither a historical probability nor a semantic score.

|t|Real assignment|Mean over assignments|Tie-inclusive rank / 40,320|Pairs possible separately / 28|Removals passing / 8|
|---|---:|---:|---:|---:|---:|
|1, main|0.0001543952|0.0001185148|3,594|27|2|
|3, secondary|0.0000009725|0.0000004153|498|15|7|

For either threshold, require positive mass and no more than 5% of assignments at least as high. The strong criterion additionally requires this after ignoring each link and its correct partner in turn, retaining the original cut measure on all gaps. Across the eight omissions the ranks among 5,040 range from 30 to 1,501 and from 22 to 342 respectively (upper limit 252). The three-letter result is a follow-up to a previously seen sensitivity and does not replace the main result. Many distinct link pairs can be made individually compatible under different cuts, which says little about a single assignment.

## Exact counting

For positions i<j and distinct targets k,l count joint cuts where both links i→k and j→l match. There are 1,568 ordered tests. A position's occurrence weight counts legal prefix and suffix compositions. Two slots in the same gap require one joint computation: count legal cuts of the prefix, the intervening region and the suffix, reversing lookup order when needed. Distinct gaps factor. Combine the sides by exact spelling pairs and multiply by all uninvolved gap counts once. Every entry is bounded by both single-link counts. For each assignment sum its 28 entries. The total across assignments equals 6! times the sum of all entries; for each omission the corresponding multiplier is 5!.

Two implementations reproduced the C151 width-12 record before computing the new score. Input commitments, both full table digests, ranks and removal summaries agreed. Tests compare 147 small configurations, 4,540 full cuts, including reversed and dependent cases, plus a uniform tie control.

## Replay

From this directory with [the preceding code and ledger](../c151-marginals/), modern Node.js, no network or writes:

```
sha256sum -c SHA256SUMS
node joint.cjs --toys
node joint.cjs --aggregates
node joint.cjs /path/to/authorized-post-834-display.txt /path/to/authorized-post-1033-display.txt
```

The last command needs the user's own authorized displays, with the presentation constraints of C151. Source calculations used in-memory displays. The Node export's toy and aggregate functions were checked; separate display files were not written to rerun the command.

`expected.jsonl`: first line commits to C151's input and first width row. Second line lists [t, total cuts, D digest, nonzero terms, nonzero real-assignment terms, full summary, eight-summary digest, passes after omission, minimum rank after omission, maximum rank after omission]. A summary is [real score numerator, sum, minimum, maximum, higher, equal, lower, number of maximizing assignments, least and most real links among maxima, score-list digest, pass]. Numerators and the number of cuts use decimal strings. SHA-256 uses compact ASCII JSON plus LF, D in ascending i,j,k,l order skipping invalid indices, permutations in lexicographic order, omissions in first-item order. No individual links, spellings, or outcomes are provided.
