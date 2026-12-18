# C535–C538: local letter coverage is not a literal name detector

Use only the existing C383 aggregate from one known Latin edition, with the earlier exact method source as metadata. The target predicate is whether a title occurs as a complete normalized word in its own chapter body after dropping the first body token, as defined in C383. Forty-three titles meet this exact predicate and 34 do not. This is an established control label, not a plant identification or a fact about the Voynich manuscript.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c379-short-entry-letter-coverage/expected.jsonl ../c379-short-entry-letter-coverage/replay.cjs | diff - expected.jsonl
```

No old program is run. No original Latin text, actual title forms or manuscript source are opened.

## Use complete trigram coverage as a hypothetical detector (C535)

Predict literal presence if there is no missing within-title trigram under the named reference. “No missing” includes a title with no such positions under the registered scoring procedure. Complete occurrences necessarily supply all their own triplets in the own-body reference, making its 43/43 sensitivity structural, not a learned generalization.

| Rule | True positives | False positives | False negatives | True negatives | Correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Own chapter corpus only | 43 | 12 | 0 | 22 | 65/77 |
| All other chapter corpora only | 33 | 22 | 10 | 12 | 45/77 |
| Always predict present | 43 | 34 | 0 | 0 | 43/77 |

The replay also gives unigram and bigram versions of the same test; these are descriptive comparisons on a selected control, not prospective accuracy.

## AND and OR are not the same as merging the two inventories (C536)

Among the 34 absent titles, 12 pass the own test and 22 the other test. The unknown overlap of those two positive sets is between zero and 12. On the present titles every own test passes, and 33 other tests pass. Predicting present only if both tests pass would yield 55–67 correct out of 77; the exact number is not in the aggregate. It improves on own alone only if at most one absent title passes both, ties it if two do, and worsens it if three or more do. Predicting present if either individual test passes gives 43–55 correct. These are overlap bounds, not recovered cases or proof that the endpoints are feasible given the unobserved length and lexical constraints.

## Count missing positions separately from titles with a gap (C537)

In the other-chapters pools, both true strata have exactly 17 missed within-title trigram positions. The position rates 17/207 (literal present in own) and 17/204 (literal absent in own) differ by 0.121 percentage points. Yet the fraction of titles with at least one gap is 10/43 versus 12/34, a difference of 12.038 percentage points. In the titles with gaps, the position misses are spread at 17/10 versus 17/12 per affected title, and the two strata have different average normalized lengths (293/43 versus 272/34). These are different descriptive denominators, not repeated independent trials, a length-adjusted estimate, or a causal explanation.

## A broader inventory cannot rescue specificity in this test (C538)

If the own and other trigram inventories are merged first, a title may get some triplets from one reference and the rest from the other, even if it failed both of the complete-coverage tests individually. This rule is not the OR of those two decisions. Nevertheless every individually complete other-body title also passes the merged inventory, as does every literally present own-body title. Therefore at least 22 of the 34 absent titles are false positives under the merged inventory, giving at most 55 correct out of 77, at least ten fewer than own-only. The actual merged prediction vector and true false-positive count are not recovered. This is a literal-corpus comparison on one known control, not a transfer claim about illustration labels, written order or the manuscript's language.
