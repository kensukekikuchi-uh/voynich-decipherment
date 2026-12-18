# C709–C711: missing short sequences constrain fixed-length repair

Use only the frozen C379–C383 summaries for the four single-word L slots and the four component word slots of the multiword L entries, and the two candidate joint length profiles in C486. The same historical label and reference definitions stay in place. The comparison concerns a hypothetical fixed-length replacement with a contiguous spelling wholly inside one eligible reference word or visible run, as appropriate to the given pool. It does not connect across marks, barriers, comments or fragments, move letters, or assert that the writing should have a match in the body.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c379-short-entry-letter-coverage/expected.jsonl ../c483-lexical-coverage-and-nesting/expected.jsonl | diff - expected.jsonl
```

## C709: minimum positions that any successful substitution-only repair must touch

For each absent adjacent pair or triplet in the recorded L word, any same-length string occurring contiguously in that pool must change at least one character position in that interval. Otherwise the original missing sequence would occur in the pool. The intervals within one word can be hit with a minimum number of edited positions by processing them in order of their right endpoints, choosing that endpoint whenever a still-unhit interval appears. This is the standard exact greedy rule for hitting intervals. One way to see optimality is to keep the intervals that force a new choice: they are disjoint. This minimum is only a lower bound on whole-word substitution distance. It does not assign a new character, locate a word, or guarantee any eligible same-length substring exists.

## C710: the archived counts permit different answers about one letter per word

Enumerate compatible anonymous missing interval masks, using C486's two joint length profiles. Within a word a missing bigram forces each trigram containing it to be missing. Preserve the archive's exact totals for positions and affected word slots separately for each reference. The sum of the within-word hitting minima can lie in the following ranges:

| Reference | Four one-word labels | Four multiword component slots |
| --- | ---: | ---: |
| Shared strict body words | 4–8 | 3 |
| Either edition's strict body words | 4–7 | 2 |
| Either edition's visible runs | 3–5 | 0 |

These are ranges of the lower-bound statistic in anonymous interval models, not upper bounds on the number of actual substitutions needed. For the visible-run reference, zero through two of the single-word labels can have a hitting minimum of at least two. The archive does not force any one label to exceed one edit, but it also does not establish that one edit is enough. With three affected words and only five missing triplet positions, at least one of those three words has just one missing triplet. Its missing bigram must belong to that triplet, so one position suffices to touch all its known-to-be-missing windows.

## C711: preserving all nested reference constraints at once

The three reference pools above are nested. Requiring newly available subsequences to remove missing windows at the same abstract positions still permits the minima in all three columns together: (4,4,3) for the single words and (3,2,0) for the multiword components. Thus an anonymous placement with at most one necessary edit position per word works simultaneously as a lower-bound construction in both length profiles. Other placements preserve a two-position requirement for at least one affected single-word slot in the visible-run pool. Broadening the shared strict pool all the way to the visible-run union lowers the single-word group hitting minimum by at least one and at most four; it lowers the multiword group minimum by exactly three. The hitting minimum can fall because just one formerly missing sequence is now available, without any full-word hit.

The replay checks the interval minimum by exhaustive character position subsets, then combines alternative length and interval masks without assigning any actual historical spelling or physical position. It does not enforce additional sharing of a repeated literal substring between different words or replay any candidate string. The old observed word- or tuple-level matching checks are not replaced by this necessary condition. No actual repair or independent manuscript reading was verified.
