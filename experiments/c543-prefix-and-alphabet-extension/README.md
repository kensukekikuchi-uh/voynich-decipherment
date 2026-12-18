# C543–C546: a unique candidate word list is not a unique substitution

These are calculations on earlier fixed archive results, not a new word match. The comparison uses one selected Latin reference and historical f75r records, not registered words that share known meanings. The two methods refer to the same public f75r source and use the same numbered H/V complete matching single-L-entry rule and internal padding normalization. One pins canonical P/L records; the other pins normalized whole-file lines. The combined conclusions are conditional on the same frozen four training entries and active symbols. We did not open source bytes to establish raw-byte identity from different kinds of pins. Earlier method bytes are hashed, not executed.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c385-lexicon-size-and-extension/expected.jsonl ../c385-lexicon-size-and-extension/replay.cjs ../c409-conditional-coverage/expected.jsonl ../c409-conditional-coverage/replay.cjs | diff - expected.jsonl
```

## Stopping at the first match creates unique-looking support (C543)

The original vocabulary test uses a single fixed hash order of normalized body types from the known Latin edition and exhaustive nested prefixes. Its first 76 types contain no compatible ordered four-distinct-type list; its first 152 contain exactly one. Every fit remains a fit as vocabulary types are added under that rule. Consequently the first width yielding a fit lies between 77 and 152, and the fit is necessarily unique at that stopping width. This does not recover the width or the words. The hash order is fixed; choosing the width by looking for the first match is not independent confirmation of the match.

## The key still has a within-list ambiguity (C544)

Under arbitrary character order within each word, each source symbol has one count signature over the four fixed slots. Symbols within a signature class are exchangeable. The earlier aggregate reports eight nonzero signature classes, 12 active maps per compatible bag tuple, and an 11-symbol active source alphabet in the matched four entries. The signature sizes must therefore be three and two, plus six singletons: distributing three extra symbols beyond eight singletons gives products of factorials 24, 12 or 8, and only the middle case survives. Given a correctly known target bag tuple, the six singleton signatures would have fixed values; the three- and two-element groups could still be permuted. All twelve maps have the same image set of 11 target letters: the letters actually present in the exact fitted bag tuple. This is structural ambiguity, not evidence that any particular bag tuple is right.

## New symbols can extend—but need not disambiguate—the old matches (C545)

The separate fixed agreed P positions contain five observed symbols beyond the 11 active source symbols. Keep the common injection assumption and allow every extension to those five without imposing any additional language, phrase, position or order constraints. If the allowed target alphabet has L letters, a fixed active map has (L−11)(L−12)…(L−15) extensions. Two explicit target choices are listed below: the abstract 26-letter alphabet and a nominal normalized 24-letter alphabet excluding the symbols collapsed by the earlier Latin normalization. This does not say how many different letters actually occur in the Latin reference.

| Allowed target alphabet | All 12 active maps extended, no new values known | Four inactive values known | All five inactive values known |
| --- | ---: | ---: | ---: |
| 26 abstract letters | 4,324,320 | 132 | 12 |
| 24 nominal normalized letters | 1,853,280 | 108 | 12 |

The last two columns assume the independently supplied values are within the chosen alphabet, pairwise distinct, and outside the fixed active image. Otherwise that whole tuple has zero compatible extensions. These are counts under an unconstrained extension, not the previously rejected contiguous phrase extensions.

## What one-value answers can and cannot fix (C546)

The new values may prune some bag tuples when their active image already contains an independently fixed inactive value. Within each bag tuple all twelve maps use the same active image, so all survive or all are rejected by separate inactive-value answers. If one already had an independently confirmed bag tuple and could ask only for individual symbol values, the two ambiguous active classes would take three additional chosen answers: two of the three-element block and one of the two-element block. The last value in each class would follow by exclusion. All five inactive values would also have to be fixed individually under the unconstrained alphabets in the table, because neither complementary alphabet is exhausted after fixing four of them. The conditional complexity is then eight correctly answered value inquiries, not a lower bound for an arbitrary complete word answer, and not eight found answers. There is still no confirmed target tuple or deciphered value.
