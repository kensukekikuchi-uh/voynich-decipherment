# C1251–C1257: in one known Latin edition, exclusive trigrams alone give fewer correct answers than exact matching

Compare existing C247–C248 aggregate and static definitions from `experiments/c247-known-herb-names`: README SHAs `dd8f09cf309dcd25625d2da73e5d98e769059a5dd44613587c8a7e6e402f5f68`, expected `cd8f206a248fcc96d7e6c7c9019834bd12966cc605feda1fdacbe521eb234c60`, replay text `6595554322dbbf889b51267d868a10cdeea521c1f33daef61aab64f01a1f77f2`; C383 from `experiments/c379-short-entry-letter-coverage`: expected `ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab`, replay text `959c84a6bc8177554d5c52dbc5260165c3a168c59aa5580cae205f7fbac916ab`; and C1194–C1198 expected `7b086fa3e065278773d2d55c2b6daef70b5bff17e61de8ef45cc4af33c4e0544`. Both old codes pin the same Latin JSON byte length and SHA, the same 77 indexed chapter entries in the same order, the same name normalization and first-body-token omission. They remove the same explicit footer and normalize letter runs the same way. The exact-search and trigram lookup therefore share their query labels and indexed reference bodies. These are not disjoint or independently sampled editions; the candidate index includes every true chapter body. No old source was reloaded or executed.

## C1251–C1252: what exact matches imply for exclusive triplets

Let E be an exact normalized whole-heading-token lookup over all candidate chapters. E counts 32 queries with just the indexed true chapter, 11 with both the true chapter and some wrong index, two with only wrong-index candidates, and 32 with none. Define E's selective classifier to answer only when exactly one chapter is a candidate.

Let T be the unmasked C1198 rule: whenever a query triplet occurs in exactly one chapter, consider that chapter ID, and answer only if at least one such ID exists and all such IDs agree. An E hit necessarily includes all the query triplets in that chapter. Thus two or more E hits at different indices exclude every exclusive triplet and force T to abstain. If E has a single candidate, T cannot return another chapter: it can either return that same candidate or abstain. This is a set inclusion result, not a statement that an independently observed trigram signal is reliable elsewhere.

## C1253: reconcile the already known 10 correct selections

Among 43 queries with a true exact occurrence, T is already known from the C383 margins to return the right chapter on 10 and abstain on 33. All 10 are necessarily among E's 32 uniquely correct cases, since T abstains on the 11 with at least one extra exact candidate. Therefore T also abstains on exactly 22 of the 32 that E identifies uniquely and correctly. These are implications of the fixed archived margins, not a row-level match of real labels.

## C1254: bound potential gains where exact lookup fails

Among the 34 queries without their own exact-token match, only 12 have even one query triplet absent from the union of *all other* chapters. That is necessary for T to return the true chapter: it still needs one such triplet to occur in the true body. Furthermore, an exact match in a wrong chapter makes every triplet available in that other pool; neither of the two wrong-only E queries can be a new true response. So all possible additional correct T results are among the 32 E-empty queries and number at most twelve. The C383 summaries do not establish how many of the twelve are observed in their true chapter or yield an accepted T answer. Possible total correct T responses are bounded between ten and 22, below the 32 already known correct E unique responses in this edition. This compares the number of correct answers under two different abstention rules, not their precision, transfer or the validity of a manuscript reading. The endpoints of these bounds are not asserted as realizable in the original corpus.

## C1255–C1256: wrong exact hits and where to look for a fallback

Both wrong-only E rows are in the odd-query slice. Among its eight wrong-index E hits, five or more belong to the five queries that have their own chapter and at least one wrong candidate. Thus the two wrong-only queries share at most three wrong hits and each has at least one. One or both is a singleton, so E's selective rule has one or two wrong responses in this fixed indexed benchmark. T necessarily abstains for a query with two exact hits at different wrong indices; if a query instead has one wrong exact hit, T can either abstain or return that wrong index, not rescue the question. Here “wrong” means a different digital index, not that the other body cannot discuss the same plant.

A fixed fallback design could keep E's singleton decisions and test T **only** on E-empty queries: it keeps the 32 correct singleton decisions, cannot correct the inherited one or two wrong E singleton outcomes, and can potentially add at most twelve true responses on the other queries, still unscored. New wrong responses on those previously empty queries are also possible and unscored. An E ambiguity with two or more candidates cannot be broken by T. This is a narrower and better grounded check than treating any T match as extra evidence for an exact candidate.

## C1257: scope

The source is a known Latin edition with its true indexed chapter bodies available to the retrieval rules. Nothing here is a held-out original chapter body, a post-mask score, an independently observed class label, or an estimate on the manuscript. The historical fallback, actual order and real new responses remain unobserved.

`node replay.cjs | diff - expected.jsonl`
