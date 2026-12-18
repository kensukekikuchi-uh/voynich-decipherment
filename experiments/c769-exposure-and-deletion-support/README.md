# C769–C775: two anonymous exposure and deletion bounds

Two separate derived results from the frozen archives. The first combines the two held L items' anonymous local and paired shapes and their previous out-of-inventory counts. The second considers fixed same-number H/V P body targets and a narrowly specified deletion rule for the four single-word L entries. No actual character, original word, location or true meaning is recovered.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c764-phrase-components-and-map-factors/expected.jsonl ../c385-lexicon-size-and-extension/expected.jsonl ../c750-l-label-shapes-and-overlap/expected.jsonl ../c757-small-common-label-permutations/expected.jsonl | diff - expected.jsonl
```

## C769–C771: how much of the two extra items can be new?

Condition on the phrase-shape and pairing constraints in C764–C768 and the C387 report of four occurrences outside the original eleven-symbol training inventory, with at least one such occurrence in each held phrase. Here "already exposed" means present in those four training labels, not independently assigned a value. The higher and lower mapping-count phrases are identified by their two archive result rows, not the order of the original entries.

Across the five permitted within-phrase count profiles, form all anonymous partial matchings between symbol types on the two sides. A shared symbol has a joint count vector across the two phrases; these hypothetical identifications assign neither literal names nor meaning. Mark a subset of those profiles as outside the training inventory, requiring exactly four marked occurrences in total and at least one in each phrase, with at most eleven remaining distinct symbols. This gives 116 cross-phrase count tables and 840 anonymous ways to mark novelty.

| Distinct symbols outside training | Distinct across both held phrases | Distinct also in training | New symbols shared by both phrases |
| --- | ---: | ---: | ---: |
| 1 | 7–12 | 6–11 | 1 |
| 2 | 7–13 | 5–11 | 0–2 |
| 3 | 8–14 | 5–11 | 0–1 |
| 4 | 9–14 | 5–10 | 0 |

The minimum count present in training is five. In the one-new-symbol case it necessarily appears in both phrases, with occurrence division (1,3) or (2,2) in their higher- and lower-map-count order. Different range endpoints need not occur together. The results are anonymous bounds and do not say which symbols are beyond training, how many are in the observed P inventory, or whether even a single component has an independently correct reading. The archive still has no successfully verified extension of the learned literal bag hypotheses to these items.

## C772–C775: one global deletion type is a testable special case

In the frozen C343 comparison, none of the four single-word labels matches an eligible target body word exactly. A model that only deletes a single chosen glyph type from every label, leaves the order of the other characters unchanged, and never changes the body targets therefore must choose a glyph present in **every** label it claims to explain. Otherwise it leaves a previous nonmatch unchanged. For the three later five-distinct-character labels B, the glyph must belong to their three-way intersection. For all four labels it must also belong to the first label A.

The 1,110 ordered anonymous profile tables from C755 have such a common glyph in 576 cases for the three B labels and 276 cases for all four. At most two glyphs per table can qualify. This presence on both sides is only a necessary condition for a one-type deletion to find a match. Covering all four **by occurrences** always takes at most two deletion types in those tables, but says nothing about a resulting spelling match. The full range includes cases that cannot even start with one type because there is no common symbol. In the branch where A and the B union share only one symbol, A's shared symbol occurs in two B labels, not three, so it cannot be a common filler for all four.

Each affected B label would then become a four-character word. The first label would have length four if a singly occurring glyph were deleted or length three if its doubled glyph were deleted. These are determinate shapes for a future narrow test, not matched body words. The operation here deletes every occurrence of one normalized symbol in the label, not punctuation padding already removed by normalization, not a single isolated edit, and not simultaneous deletion in the target body. No shortened candidate search was performed.
