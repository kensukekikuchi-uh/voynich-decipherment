# C579–C584: separate editorial comparisons from independent adjudication

This uses only the audited C554–C560 aggregate for the two usable editions. The fixed joined spelling, denoted **a**, was counted in admitted pure-token runs outside f116v. An interval can be written as one token or as two joined adjacent tokens. The original spellings and addresses are not included or read. The script reads only a digest-pinned output and method from the earlier experiment, and does not execute the earlier program. The second, separate scope below uses only two older star-label aggregates.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c554-fixed-string-resegmentation/expected.jsonl ../c554-fixed-string-resegmentation/replay.cjs ../c287-seven-star-label/expected.jsonl ../c287-seven-star-label/replay.cjs ../c295-disagreement-opportunities/expected.jsonl ../c295-disagreement-opportunities/replay.cjs | diff - expected.jsonl
```

## C579: sharp bounds from the marginals, conditional on the number aligned

For the flags (any internal editorial boundary, recorded previous accepted token is **b**), ZL counts (0,0):3, (1,0):0, (1,1):1; RF counts 1, 1, 2 respectively. An absent recorded predecessor flag does not mean a verified alternative previous word. These are interval counts, not independently identified or disjoint physical positions.

Suppose, for sensitivity, that an independent procedure could link **k** of the four candidate intervals on each side one-to-one at the same locations. Exact links and k are unknown. Enumerate all partial bijections consistent with just the anonymous table, not with actual geography:

| Hypothetically linked intervals k | Different boundary-state flags | Different predecessor flags | Both flags differ on that same pair |
| --- | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 |
| 1 | 0–1 | 0–1 | 0–1 |
| 2 | 0–2 | 0–2 | 0–2 |
| 3 | 1–3 | 0–3 | 0–3 |
| 4 | 2–4 | 1–3 | 1–3 |

These ranges are separately sharp in this relaxed matching problem, not confidence intervals. Boundary agreement can occur at most twice (one whole/whole and one split/split), so at least three links are needed before any disagreement is forced by the marginals. The replay also distinguishes sums with the same margins but different joint mismatch counts. None is an actual source link.

## C580: a full alignment would imply something stronger than the two marginal ranges

If all four intervals linked, the only triples (different boundary flag, different predecessor flag, both) would be (2,1,1), (2,3,2), and (4,3,3). In particular, three boundary-status differences cannot occur in a full pairing. This is a statement about the two original editors' binary categories, not the exact internal glyph offsets, whether the editors saw the same marks, or which interpretation is correct. A change in the recorded previous accepted token can itself be caused by tokenization of preceding material.

## C581: a separate, unscored physical comparison

Aligning the same paper location across two editions is not the same as comparing two distinct physical occurrences. To distinguish a strictly predeclared local claim that an editorial cut contrast follows a physical gap contrast from the claim that it does not, the scoring unit would be a pair of distinct photographic occurrences of the same joined spelling, matched at the same internal character offset, with an editorial cut in one and not the other. A separately fixed rule for the immediately adjacent readable context and registration must be applied in both. The cutoff, pairing rules and offset procedure should be fixed without manuscript gap labels, and the adjudicator must not see the editorial labels or proposed reading.

For the ordered editorial states 0 then 1, a fixed physical-gap rule yields 0/0, 0/1, 1/0, 1/1, or an unavailable judgment. The narrowly stated physical-contrast prediction is 0/1; 0/0 or 1/1 supports no physical contrast at that offset, 1/0 contradicts the predicted orientation, and an unavailable judgment is not a counterexample. A broad claim that permits arbitrary physical gaps, even if all cuts are editorial, is not identified by this contrast. A verified gap would not itself determine a lexical boundary.

The minimum aggregate would cross-tabulate those physical outcomes for pre-registered eligible editorial 0/1 pairs, together with excluded duplicates, rejected registration and unreadable or uncertain cases. Independent methods for defining two distinct physical occurrences and the same internal offset are required. Requiring different physical sides can reduce repeated-source dependence but is a design restriction, not logically needed to distinguish two known positions. The old reverse hits only identify three edited one-cut intervals across two editions; the common offset, independent physical adjudication and deduplicated position pair are not known. There is **no scorable contrast verified in the archive**, not a confirmed absence of eligible pairs.

## C582–C584: independent adjudication for relative, not absolute, star-label accuracy

A separate scope comprises the same ten recorded individual-star positions in historical f68r3 X, excluding the group and curve. C287 and C296 used the same canonical historical digest and whole-label admission rule. The three historical records H, U, V have 9, 6, and 7 admitted calls out of ten, with no R record. C296 provides seven positions with a recorded pair or triple and 19 unordered pair comparisons. For one pair versus three pairs per position, the only split is six triple positions and one double. All six U calls must be in the triples, so the double is H/V. Two additional positions have only H and one has no admitted call.

Of the 19 pairs, nine disagree in letters and none disagrees solely in dot separators. Among the six triples a position can give zero disagreements (all agree), two (exactly two agree), or three (all different). The one H/V-only position adds zero or one. The counts allow four profiles for (all different, exactly two agree, all agree, double position disagrees): (0,4,2,1), (1,3,2,0), (2,1,3,1), or (3,0,3,0). Thus there are three or four recorded distinct-string disagreement positions within the identical six-position denominator, although their identities are not in these aggregates.

For a future three-record ranking on those six common positions, only the three or four disagreement positions need independent adjudication. On each agreement position every witness either scores or fails together, so its truth does not affect relative ranks, including ties. Conversely, in the worst case, assume the independent adjudicator can decide exact normalized truth, including a **definite** value that matches none of the proposed strings. If every checked disagreement position has that outcome, at the last unchecked disagreement site a correct candidate string could break the current tie or a different true value could preserve it. Skipping agreement positions does not determine absolute accuracy: all six positions can matter to the absolute numerator. An unreadable label is not a definite nonmatch and cannot be counted as one. A historical record is not an independent truth adjudicator for another, and no ground truth was obtained in this comparison.
