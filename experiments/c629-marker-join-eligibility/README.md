# C629–C632: treating an interruption as a word cut versus treating it as a join

This is a follow-up on the archive of C368–C370 only. Its source was the legacy annotation in held historical f75r records. Here we reopen neither that file nor a figure. Numbered positions and file fragments are edited objects, not independently measured physical coordinates. No original words, candidate records or locations are emitted.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c368-figure-marker-continuity/expected.jsonl ../c368-figure-marker-continuity/replay.cjs | diff - expected.jsonl
```

## C629: ending a file fragment at the marker would lose recorded letters

The frozen census counts 30 numbered positions with the observed figure marker. Seventeen have further letter-bearing text in the **same file fragment** and 13 have none in that numbered record; none has later visible text only in the next owned fragment. The within-fragment status has sixteen four-witness positions and one three-witness position. Both H and V contribute 17 within-fragment tags, one per distinct position, so they both cover the same set of 17. A parser that always stops the recorded fragment at such a tag would discard a visible suffix at 17 numbered positions. This is an effect on given records, not evidence for how the scribe laid out or divided a physical line.

## C630: same admitted position is not necessarily the same two spellings

A two-token window fitting the old gate must use the two clean tokens immediately across the tag and have ordinary dots at the exterior. Since each relevant numbered H or V record here has one tag, there is at most one such two-word opportunity per internal tag. The old counts H=17 and V=16 therefore establish 16 corresponding numbered positions where both versions offer a comparable window; one is H-only eligible. They do not show that the two windows at every shared position have the same normalized spellings or why one was ineligible.

The earlier joint filter finds at least one matching ordered tuple at the same number with the required length vector; this guarantees at least one same-number joined spelling, not universal agreement. The prior window counters count occurrences and, separately, tuples deduplicated **within each numbered position**. Neither the 17 nor the 16 is a known count of globally distinct normalized strings.

## C631: the old length-matched negative survives flattening that restricted comparison

The prior L query arm contains only complete two-token entries in these data. At the old length-matched opportunities, the ordered two length values are identical on either side of the comparison. If concatenating the two words on each side gave an identical string, splitting it at the common first-word length would reproduce an identical two-token answer. The old exact hits are zero, so none of those H=3, V=3, or joint=1 query-window comparisons can be repaired merely by disregarding that cut.

Any new flattened match of the same two-word query would have to come from an old pair with **different first-/second-word lengths but the same total length**. Whether those additional pairs actually match was not scored; the old negative does not extend to them.

## C632: a different comparison with one-word targets remains unscored

Treating the annotation as a gap within one lexical word instead would concatenate the two clean flanks while keeping their exterior dots, normalization and physical file fragment unchanged. Within the frozen old admissible flanks there would still be 17/16 candidate **occurrences**, not necessarily 17/16 distinct candidate spellings. Comparing these to admitted single-word L entries would be a genuinely different query model. The old outcome for two-token labels supplies no negative score for this one-word comparison, and no such match, true label or physical boundary is confirmed here.
