# C1316–C1323: dropping an editorial witness changes the denominator

Use only C1308–C1315 `experiments/c1308-joint-star-consensus-and-drop/README.md` and expected (SHA-256 `b94a7ced46a7484e6220f081ad0680e67e6459d8d580dbb006538c319678e455` and `23c97637303b524384b0ffbba893f7eaf61a4f4eda885614c4e5c8e76961c0f9`) and their frozen C501–C506 r3 scope. There are six H/U/V three-version positions and one H/V-only position. This is a sensitivity analysis of **strict literal majority**, not a recommendation to discard evidence or a test of true handwriting. The three accounts concern one folio and are not independent historical readings.

## C1316–C1317: compare counts on their right denominators

With archived pair disagreement vector (HU, HV, UV), after dropping U, H or V the counts retaining a strict majority are respectively (7−HV, 6−UV, 6−HU). They are not rates until divided by the remaining comparable positions (7, 6, 6). Dropping U preserves all comparable positions because the H/V-only position is already missing U. Dropping H or V makes that pair-only position incomparable and does not improve any previously nonmajority retained site.

Each fixed choice can yield from two to six strict-majority positions. The worst fixed-choice count is two regardless of which version is dropped. The worst rate is 2/7 if dropping U, versus 2/6 if dropping H or V. A rate comparison alone therefore favors a smaller eligible denominator in the worst case; a comparability requirement distinguishes the choices in the opposite direction. No fixed choice dominates all anonymous vectors, and each of the three can be uniquely best by count on a compatible vector.

## C1318–C1319: stronger robust game checks are not observed performance

If the anonymous vector were known before choosing a deletion, the largest resulting count ranges from four to six; the largest resulting rate ranges from 4/7 to one. Those are retrospective optima on the synthetic feasible set, not how deletions were chosen in the historical record.

The three counts sum to ten on every vector. In a game allowing randomization over the three fixed deletions before seeing the vector, a uniform mix has constant expected count 10/3. It is maximin for that objective because all three placements of count six against two and two are possible, so the worst of those three rows cannot exceed 2 plus four times the least assigned probability. For the different objective of expected **rate on each realized deletion** (not a ratio of expected counts), weighting the deletions by the remaining denominators (7,6,6)/19 has constant expected rate 10/19. No mix exceeds this worst-case bound: if U-drop is chosen with probability p, the extreme with the six-count in that column gives 1/3+11p/21, and the lesser of the other two extreme expectations is at most 2/3−8p/21. Equalizing these upper envelopes gives p=7/19; H and V then each have weight 6/19. This is a finite game on compatible count vectors, not a model for which historical reading or missing version is likely.

## C1320–C1321: when a displayed rate improves without any new agreement

Let J be the old number of strict-majority positions in the seven-position cohort, d2 flag disagreement at the H/V-only site, and L the number of old strict majorities lost among retained positions after removing H or V. The change in displayed rate is [J−7(1−d2+L)]/42. Here J is four or six. Thus the displayed rate increases if and only if the one dropped position was already disputed and no retained position loses majority. It cannot tie in this particular count model. Nothing actually gained a strict majority; the improvement is a denominator effect. The possible positive increments are 2/21 or 1/7. Dropping U preserves the denominator and cannot improve the rate.

## C1322–C1323: limits

These are properties of C501–C506's anonymous feasible profiles. The actual pair vector, status of the H/V-only location and whether any particular drop raises the rate are not known. A proposed evaluation should first fix comparability, distinguish excluded from disputed positions, and show both counts and denominators. Accuracy, handwriting, labels on the paper and manuscript semantics are not inferred.

`node replay.cjs | diff - expected.jsonl`
