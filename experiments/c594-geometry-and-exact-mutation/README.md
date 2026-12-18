# C594–C597: what known-position and order controls actually test

This is a secondary analysis of the archived Macer Latin-position experiment C396–C397 (the same pinned edition and exact normalized held positions). It does not use the earlier separate, mostly ineligible f75r H/V comparison as known ground truth. An additional chapter-index comparison comes from C247–C248, and a separate source-credit check from C320. No Latin text, manuscript string, image, or raw input is read, and no previous program is executed.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c395-positional-identifiability/expected.jsonl ../c395-positional-identifiability/replay.cjs ../c247-known-herb-names/expected.jsonl ../c247-known-herb-names/README.md ../c319-one-slot-and-provenance/README.md | diff - expected.jsonl
```

## C594: new local versus cross-chapter alternatives

All 13,670 known query intervals are unchanged between the two searches. Allowing successive token distances of 1 through 3 expands the candidate universe from 13,670 paths to 362,853, includes all previously contiguous candidates, and never crosses a chapter inside any candidate. The reference true position remains available. The location classes record whether there are any **alternative** positions in the same or in a different chapter, not whether a span inherits an independently recognized meaning.

Each query can only gain categories of alternative: from none to same chapter only, other chapter only, or both; or from one chapter category to both. Existing alternatives cannot disappear. The old and new four-category margins determine exactly three ways to allocate the 150 newly ambiguous queries under full letter-incidence matching. Their respective triples of numbers newly ambiguous in same chapter only, other chapters only, or both are (77,72,1), (77,73,0), or (78,72,0). In every case just over half of these 150 gain only same-chapter competitors. Under length-only matching, 2,233 become newly ambiguous and 2,178 to 2,194 of these gain at least one other-chapter competitor. The two conditional denominators are different and no per-query cross table is available.

The incidence filter can only remove length competitors and still admits the true position in this exact control. Of the 2,233 query positions whose unique **length** match is lost on widening the universe, at least 2,083 and up to all 2,233 remain unique in the widened **incidence** search, based on the nested uniqueness sets alone. At least 6,771 queries that already had other-chapter alternatives only also gain a same-chapter competitor in the length-only search. This explains what kind of selection pressure a broad universe introduces here; it reports neither independent repetitions nor cross-manuscript success.

## C595: an exact match under a single altered letter can be trivial

Represent each letter by its four per-word occurrence counts. Only nonzero vectors enter the anonymous multiset. For a mutation in word slot j changing a source letter with vector u to a different letter with vector v, the only changes are u→u−e_j and v→v+e_j, where e_j has a one only at that slot. Cancel all unaffected vectors, including their multiplicities.

If the replacement letter was unused in the four words (v=0), equality of the old and new nonzero collections requires u=e_j. The modified character is the only occurrence and is simply renamed to a previously unused letter. Otherwise the two retained vectors must swap, because leaving the source in the same role cannot undo subtraction of e_j. This is possible exactly when u=v+e_j. The two cases exhaust exact preservation and are disjoint. The requisite slot-j occurrence multiplicity matters: two indistinguishable source characters within a word are still two tested mutation events by position. Synthetic fixtures verify the criterion against direct multiset comparison for 50,625 nonempty-column binary matrices and four deliberately nonbinary examples; the synthetic fractions are not natural error rates.

The prior 1,170,992 exact retentions among 7,979,150 Latin substitutions at known positions pool both mechanisms. Their breakdown cannot be recovered from that aggregate. Exact retention means the local invariant cannot distinguish the perturbed token array from the unperturbed one. It does not certify the original spelling, the unchanged globally fitted key, a writing language, or any reading of the Voynich manuscript.

## C596: independent reordering test remains unavailable

A narrow distinction is whether a binary mark travels with an independently identified content unit or is fixed to independently registered sequence slots. To test with a symmetric paired exchange, record two different units of known identity in two comparable occupied slots before and after an independently confirmed swap. The identities and changes in order must not be inferred from that mark or the hypothesized coding. If exactly one of the two initial units is marked, the two narrow hypotheses make opposite predictions at an arrival slot. If both initial marks are the same, that swap supplies no contrast; if the locations or the mark cannot be confirmed, there is no scored verdict.

C247 provides 77 indexed chapters with 76 normalized titles, hence 75 chapters with a unique title in that edition. Those titles can identify units of that fixed control, not their order in a second historic witness. C320's attribution to a scan, film, list, or revisions after other editions is origin metadata, not evidence of the same independently identified unit changing slots. No qualifying historic exchange is verified in these archived scopes. The synthetic example is only the discriminating design.

## C597: zero hits on a neighboring chapter is not a stringent control by itself

In the C248 trimmed search all off-diagonal query–chapter hits must lie on one of 76 wrong cyclic offsets, according to chapter indices. This counts one accepted chapter per query, not word occurrences. The fact that two indexed chapters share one normalized title does not change which indexed chapter is the known target. An off-diagonal hit is a wrong **location** relative to that target, not necessarily an incorrectly named plant or absence of the plant elsewhere.

Of the wrong offsets, at least 58 have no exact hits, because there are only 18 off-diagonal exact hits in total. At least 26 have no hits even under the ending-relaxed rule, because there are only 50 incorrect pairs. At most 74 are empty in each rule: an offset supplies at most one wrong hit per query, and only 13 exact-rule queries or 28 relaxed-rule queries have any wrong hits, so at least two offsets must be nonempty. These are marginal bounds, not the actual offset histogram. The relaxed rule includes exact hits, so at least 26 have no hits by either method. The earlier exact zero on the neighboring chapter persists after the first token of every chapter is dropped, but a zero on that one offset is far from exceptional in the known edition.

Separately, uniform sampling among all indexed-chapter derangements (permutations with no fixed index) sends a given index to each other index with probability 1/76 by relabeling symmetry. Thus the mean hit counts are 18/76 and 50/76 for exact and relaxed ending rules, respectively. Those are not probabilities of a hit; they only bound from above the probability of at least one. This artificial indexing control does not provide a second historical order or any manuscript interpretation.
