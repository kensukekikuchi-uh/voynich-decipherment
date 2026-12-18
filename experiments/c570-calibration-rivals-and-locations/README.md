# C570–C574: a repair can recover the true location without removing false candidates

This audit reuses only C338–C340's counts from one known Latin edition with deliberately planted boundary errors. Every true answer in that experiment was a fixed chapter start after the already registered body-first-token exclusion. These calculations do not transplant the Latin method or its accuracy to the Voynich manuscript. The predecessor method code is verified by hash, not executed, and no body text or candidate location is opened.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c339-known-text-boundary-calibration/expected.jsonl ../c339-known-text-boundary-calibration/replay.cjs | diff - expected.jsonl
```

## Correct chapter without correct location (C570)

On the strict lookup of a shifted two-word query (N), no tested query returns its true starting position. Nevertheless nine queries return at least one wrong position in the true chapter as well as candidates in other chapters. Across all queries there are 850 wrong position candidates, and the 695 distinct wrong chapter candidates summed per query each need at least one wrong location. Thus between nine and 155 wrong-position candidates are in their query's true chapter. This is an outer count bound, not a recovered layout or number of globally distinct chapters.

For three-word N queries, no candidate is even in the true chapter. The four candidate positions all lie in wrong chapters. There are three nonempty queries and three wrong-chapter incidences, so one query has two candidate positions in its one candidate chapter, and each other nonempty query has one. The different queries need not involve different chapters.

## Projecting to chapter did not make more positive controls unique (C571)

For two- and three-word clean (E) and repaired (S or M) control queries, the true position is always present. If a query returns only that position, projection to chapters must return only the true chapter. The aggregate counts of queries returning only the true position and only the true chapter are identical within every one of these methods: 10/6/1 for two words, 72/66/34 for three words. Therefore the corresponding unique-success sets are identical. Projecting can reduce the number of distractors, especially at two words, but no further query becomes unique merely by collapsing positions to chapters in this sample.

## Repaired precision is constrained by retained wrong candidates (C572–C573)

The one-shift repair S includes the unchanged noisy query, so any strict noisy candidate from N is still accepted by S. The matched one-boundary merge M includes the same unchanged noisy query. It also covers every S candidate: if a proposed shift is accepted, merge that same boundary on both sides; the merged groups have the same character incidence whether the query letter first moved or not. The clean query E is reachable because the actual planted character transfer can be reversed. Thus the sets obey N⊆S⊆M and E⊆S for this artificial design. S and M contain all 77 true positions by construction.

All 62 previously wrong-only two-word queries and all three previously wrong-only three-word queries remain ambiguous after either repair: the true location is added, but at least one previous wrong candidate remains. Among the 15 previously empty two-word queries, S makes six unique and nine ambiguous, while M makes one unique and fourteen ambiguous. Among the 74 previously empty three-word queries, S makes 66 unique and eight ambiguous, while M makes 34 unique and 40 ambiguous. Relative to S, M adds 11,451 wrong position candidates in the two-word queries and 132 in the three-word queries without adding a true position. These are counts summed over queries, not a count of different physical sites or observed natural boundary mistakes.

## Longer conditions reuse the same chapter starts (C574)

The four-word and ten-word conditions both use the first candidate from all 77 chapters after their body-first-token exclusion. Before shifting their boundaries, the four-word passage is a prefix of the ten-word passage at each gold start. Their artificial central shift acts at different internal boundaries (after word two in a four-word query and after word five in a ten-word query), so the 154 length-specific trials are not the same perturbation; but they refer to the same 77 gold start locations, not 154 independent gold sites. Exact success after the designed repair is a calibration of that error mechanism, not proof that real manuscript disagreements take that form.
