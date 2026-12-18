# C734–C735: the smallest follow-up for an eleven-word literal match

Use only the old C723 parsed-window aggregate logic. The two historical f75r editions each have two eligible ten-word windows on one shared numbered row. Each edition's first ten-word window is somewhere in the other edition's two. It is not known whether their first windows agree, whether there is one eleven-word run or two ten-word runs on each side, or whether the same ink positions are represented. No source token, photograph, physical window or meaning was observed in this follow-up.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c723-parsed-run-opportunities/expected.jsonl | diff - expected.jsonl
```

## C734: a conditional one-bit extension test

First independently establish that both editions' eligible pair of ten-word windows really come from one eligible eleven-word run per edition, on the previously admitted editorial number using the same rules. Under that premise each side has a prefix window and a suffix window.

If the prefixes are equal, the two eleven-word strings are identical exactly when their last words are equal. If the prefixes are unequal, the two successful reciprocal lookups force the prefixes to match the other's suffix instead. By their shared offsets, the word pair at successive positions is then swapped. Thus each run alternates between two distinct words in opposite phases, and the words differ between editions at every equal ordinal, including the last. It follows that checking only whether the two last words are equal is necessary and sufficient for an eleven-word literal match, once both run structures are established. Symmetrically, checking whether the two first words are equal decides whether their first ten-word windows agree. These are literal comparisons in the old parser; they are not independent gold transcriptions or readings of the ink.

The replay uses an exhaustive artificial two-token alphabet to check the conditional rule on both alternating and same-prefix cases. Its case counts are not probabilities or samples of this manuscript. The interchange argument applies over any token alphabet.

## C735: separate ineligibility from a negative observation

If either side is verified to have two separate ten-word runs instead, no eligible eleven-word comparison exists in the frozen scope. This is different from comparing two eligible eleven-word runs and obtaining a mismatching terminal word. Unknown run structure or unjudgeable terminal equality leaves the proposed eleven-word comparison unobserved. A check would not require disclosing the strings to score this specific yes/no question, but the present archive provides neither the needed run-type states nor the terminal equality. No extra input was requested or retrieved.
