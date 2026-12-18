# C866–C869: small independent checks and the amount of new glyph evidence actually exposed

C866–C868 are artificial query-design calculations within an already **correctly and independently identified** target-letter bag. They neither nominate a target bag nor give evidence for a real correspondence. C869 separately bounds an anonymous glyph inventory from the existing f75r label aggregates. None of these checks reads a glyph address, an original word, an image or a known semantic answer.

## C866: adaptive and pre-fixed yes/no questions differ

Suppose an exchangeable class has k source symbols and k predetermined candidate values and exactly one unknown bijection. An atomic answer says whether a single specified source maps to a single specified target. Questions are restricted to these cells. It is not permissible to ask one bit about a subset of arbitrary keys.

With truthful answers, an adaptive strategy uses at most k(k−1)/2 questions by resolving one source at a time, asking at most all but one of the remaining targets. This is optimal in the worst case: an adversary answers no whenever a perfect matching survives deletion of the cell; a forced yes adds no information. At termination, contract each edge of the sole surviving matching. The remaining off-matching directed edges must form a DAG, since a directed cycle would yield another matching. A DAG on k vertices has at most k(k−1)/2 arcs, so at least that many original cell edges had to be deleted.

For a predetermined set of distinct question cells, any two different permutations disagree on a union of alternating cycles. Conversely, any single bipartite cycle can be completed into two different full permutations by choosing the same edges outside the cycle. Thus the unqueried graph must be a forest. A spanning tree with 2k−1 unqueried edges attains the minimum of (k−1)² questions. For separate classes, the lower bounds add; assignments may differ in any one class. The 3+2 split of C858 therefore takes 4 adaptive or 5 predetermined truthful atomic questions; the 4+3 split of C862 takes 9 or 13. A positive full-character answer is a different kind of observation and has a different count.

## C867: predetermined distinct cells with one missing or one erroneous answer

For a known missing answer, the minimum projected Hamming distance between exact answer vectors must be at least two. In the cycle proof this means every cycle contains at least two queried edges. The unqueried graph must be a forest, and each component must contain every cross-part edge on its vertices (otherwise adding one queried edge to the component's path gives a forbidden cycle). Such components are stars or isolates. For k≥2 the maximum number of unqueried edges is 2k−2, attained with two disjoint opposite-side stars. Thus the minimum number of predetermined distinct questions is k²−2k+2.

For one erroneous answer at a position not identified to the scorer, the minimum distance must be at least three. Any two unqueried cells lie together on some four-cycle, whether incident or disjoint. Consequently at most one cell can be unqueried; leaving one out suffices, since alternating cycles have length at least four. The minimum is k²−1. These distinct-cell minima are 7 and 11 for the two respective fault models with the 3+2 split, and 15 and 23 for the 4+3 split. The predecessor's erasure of one **character value** is not the erasure of one **binary response** here.

## C868: what an adaptive algorithm could do with one wrong response

This separate artificial check permits repeated atomic questions; at most one response in the entire transcript is wrong. Track zero-error and one-error candidate sets. A proposed reply keeps in the zero-error set only old zero-error candidates agreeing with the reply. Its one-error set is the union of old one-error candidates agreeing and old zero-error candidates disagreeing. A branch with at most one candidate can stop. For remaining depth d, the condition (d+1) times the zero-error count plus the one-error count ≤ 2^d is necessary: for any fixed candidate all possible choices of whether and when to use a remaining error give distinct transcripts. Search all admissible cell decisions at each state to show attainability and impossibility below the minimum.

The exact artificial worst cases are 3, 6, and 10 questions for single classes of size 2, 3, and 4, and 8 questions for the combined 3+2 state, using one global error budget. We do not give an exact adaptive faulty count for 4+3. Repeating a question to one observer in practice can repeat a systematic mistake; no such behavior is modeled or validated here.

## C869: four unseen occurrences do not identify four unseen types

Reconstruct only the permitted anonymous multiplicity templates of C863. For each of the two pair-length modes enumerate which local symbol **types** could account for the known four inactive occurrences from C386, at least one occurrence in each phrase. An occurrence can belong to a repeated type. Match types only within previously exposed or within unseen status across the two phrases, permitting any partial one-to-one matching compatible with each local profile. The previously exposed union cannot exceed the established eleven-symbol training inventory. This code does not assume that any incompatible or unidentified candidate is a plaintext.

Earlier C769–C771 already report the unseen-type and total marginals. The additional projection here is the intersection of previously exposed types: it is sharply 0–5 when considering the length mode on its own, or the unseen-type count on its own. These are separate marginal projections. Jointly, the length-nine high-map phrase with exactly one unseen type forces at least one shared exposed type: its seven exposed types and the other phrase's five must fit within the eleven pre-exposed types. This case sharply allows 1–5 exposed shared types and a total union of 8–12. The proof of the upper bound has two cases. If the lower-map phrase has six types it includes at least one unseen type. If it has seven, the other phrase has seven distinct once-occurring types, and sharing six exposed types leaves only one unseen type in each phrase. Their multiplicities could total at most 1+2=3, short of the recorded four. Attainability is checked in the replay.

The ranges cannot be combined freely: a total union of fourteen requires no shared types of either status and at least three unseen types; a union of seven requires four or five shared previously exposed types. With two distinct unseen types, if neither is shared then the union is at least eight, and if both are shared it is at most twelve. These are bounds on anonymous completions of the specified margins, not a claim to know actual cross-phrase type assignments or meanings.

## Static replay

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c858-ordered-anchor-cost/expected.jsonl ../c862-withheld-phrase-profile/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The required inputs contain only prior anonymous counts and structural templates, not manuscript readings. No prior executable is run and no external answer or source material is obtained.
