# C1265–C1271: bounds for literal-target masking under a frozen ending-relaxed search

Use C247–C248's static `experiments/c247-known-herb-names` README and expected (SHA-256 `dd8f09cf309dcd25625d2da73e5d98e769059a5dd44613587c8a7e6e402f5f68` and `cd8f206a248fcc96d7e6c7c9019834bd12966cc605feda1fdacbe521eb234c60`), C600's static `experiments/c598-order-recovery-is-not-unique/README.md` (SHA-256 `11a6a2caa9dd238c9342c8c31f08248cb7d63b82a5a6b04904dd02c89edc67ac`), and the C1258–C1264 method `experiments/c1258-prioritized-exact-relaxed-retrieval/README.md` (SHA-256 `a180ddbe94852fe3bf9c932b7c8e33eea6f7ab64f4d1708b1d2dd3bc1d2ea08a`). The known Latin edition has 77 indexed title/body queries. E is exact normalized lookup; S also accepts the fixed ending-relaxed matches and contains E's candidates. No original edition, names, source-dependent replay or new masked historic score is used.

## C1265–C1266: fix masks and distinguish candidate inclusion from a correct single answer

For each query, mask all exact occurrences of the query as a whole token in all 77 candidate bodies without joining across words or changing the fixed S predicate. Candidate sets under S can only shrink. In the masked index there is no E candidate, so an exact-first rule reduces to masked S singleton scoring; this is a descriptive fact of the design, not a result about performance.

If E was empty at all chapter indices before masking, then no token is removed anywhere for this query. S's entire candidate set is unchanged. This holds on 32 queries. It retains exactly the 15 correct S singletons already known in that stratum (nine odd, six even). Among the larger 34-query set with E absent in the true body, that true body is unchanged even if a wrong chapter is masked. Hence all 24 old S true-candidate gains in this stratum retain their true candidate. Among the other 43 queries, a true S candidate may or may not survive removal of the literal name. The count of retained true-candidate inclusions overall lies between 24 and the old S total of 67. Selections of an actual correct unique chapter and candidate inclusions are different quantities.

## C1267–C1268: a fixed group of five cannot retain their former exact-first success

In five archived queries E gave only the true chapter but S also added at least one wrong candidate. No wrong chapter had a literal occurrence of this query for any of these five, because E was uniquely true. The wrong candidates for these cases therefore had non-exact S support and all survive global literal masking. None of the five can become a correct S singleton under the masked test. If the correct chapter loses all support, a false candidate could become the sole survivor; otherwise it remains ambiguous. An artificial example has `abcdef` as query, present verbatim in the true chapter only and as `abcdxy` in a different chapter. The first is an exact hit and the competitor a relaxed-only hit; masking the exact token makes the latter a wrong singleton.

The remaining 42 of the 47 originally correct exact-first cases were already true S singletons. Removing tokens cannot make any of them wrongly name a different chapter, because no wrong chapter was a candidate to begin with. Thus among the original 47, at least 15 and at most 42 still return a correct singleton, and at most five can become wrong. The other formerly correct responses may abstain. If retaining the correct chapter anywhere among multiple candidates is enough, the bound for the same original 47 is 15–47 rather than 15–42. These are bounds, not measurements of the masked outcomes.

## C1269–C1270: bound correct returned chapters over all 77 queries

The E-empty stratum contributes its known 15 correct masked singletons; among the 43 E-own-exact queries at most 38 can yield a correct masked singleton, because the five persistent competitors are not removable by this mask. Among the two E-other-only queries, the correct masked response could occur only where S already included the true chapter, at most two cases. Therefore the anonymous aggregate bound is 15–55 correct singletons overall. This is a safe bound, not a claim that either endpoint is realizable in the actual edition. The uniqueness and correct-candidate bounds should be used separately.

By parity, the no-hit stratum contributes nine odd and six even correct masked singletons. Persistent competitors force at least two odd and three even former E-only positives not to be correct singletons under the mask. Since both E-other-only cases are odd, the corresponding safe overall upper bounds are 31 odd and 24 even. No published margin says how often a correct chapter's support is a non-exact token after masking.

## C1271: false alternatives that cannot be removed by this particular mask

Every query–chapter pair in S but not E is necessarily supported by a non-exact token in that body. Thus it survives literal-only masking. The S minus E difference contains 32 wrong-index pairs (50 minus 18), split 15 odd and 17 even. At least 15 separate queries still have a wrong candidate, because S originally had 28 wrong-capable queries and E only 13. These statements concern retained alternative pairs or queries, not the number of wrong singleton answers. Conversely, among the 25 S queries with both true and wrong candidates, nine newly gained their true candidate without an own exact occurrence, so they cannot become wrong-only under this mask. Together with the three original S wrong-only rows, at most 19 might become or remain wrong-only, which also bounds wrong singleton outputs from above.

## Limits

This exact-token masking is a known-answer calibration with the correct candidate body still indexed. It differs from the C1211 re-indexed exclusive-trigram rule: re-indexing that rule may create new *exclusive* candidate support from unchanged trigrams, whereas the fixed S predicate cannot create a new candidate by removing tokens. Historical masked outcomes, an unindexed true chapter, outside-edition transfer and the manuscript remain untested.

`node replay.cjs | diff - expected.jsonl`
