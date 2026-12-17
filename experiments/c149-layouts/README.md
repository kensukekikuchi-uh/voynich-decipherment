# C149-C | Is choosing eight markers out of fifteen enough to make the rooster fit easy?

**Not in a uniform interval-placement comparison.** Between 0.0110% and 0.0312% of the model layouts have at least one choice as good as the published example's best eight on squared gap error. This comparison changes the positions and width order of the candidate marks. It is not an estimate of the chance that the reading is false or true. The actual marks come from a manuscript with nonuniform spelling, word positions, line starts and a history of searches.

## What stays fixed

Use only [C126-A/B](../c126-selection/) aggregate lines from [Stolfi's September example](https://voynich.ninja/thread-4746-page-84.html). In a line of 361 letter slots place four width-4 and eleven width-5 marks. They may touch but not overlap. Marks of equal width are indistinguishable. There are 290 remaining single slots. Every layout is counted once: Ω = C(305,15) C(15,4). Choose eight marks in order in 6,435 possible ways. Everything between the selected marks, including unselected marks, counts at full length. Compare all nine resulting gaps with five times the original nine Han counts. We use the observed minima as inclusive thresholds and redo selection in each layout. No words or raw positions are needed.

|Cost|Threshold|Lower per billion|Upper per billion|
|---|---:|---:|---:|
|Sum of squares (primary)|106|110,053|311,332|
|Sum of absolute errors|20|9,813|76,388|
|Maximum absolute error|7|848,115|2,111,111|

Bounds include ties and round outwards. They are separate, not a joint event. All upper bounds are below 1% for one layout. No denominator of manuscript trials or effective multiplicity is established: the comparison does not condition on searching for the example itself. The two numerical multipliers below do not assert that many independent trials occurred.

## Why the bounds hold

Let Z be the number of successful selections for one layout. Count all successful (layout, selection) pairs A. Counting each successful layout once instead can only decrease A. For a lower bound, certify an eligible selection if no earlier unselected mark in each pre-selection gap starts at or beyond t−r from that gap's left edge. Here t is the target gap, r the largest one-gap absolute error allowed by the cost already spent, with integer square root for the primary. Any lexicographically earlier successful selection must first differ by choosing exactly such an earlier mark. Hence certified selections do not double-count layouts. The final gap is scored but needs no certificate. B and C count certified layouts reading from the left and from the right. Take the larger, not the sum: max(B,C)/Ω ≤ fraction ≤ A/Ω.

Within a gap the ways to place j unselected marks equal the number of width orders times a stars-and-bars count on the unused slots. For certification condition on the final mark width: all slack before its start must obey both the fit and the start bound. The primary implementation packs polynomial coefficients for total and short mark counts into wide integers with disjoint digit fields, masking after products. It tracks accumulated length error and budget. The final coefficient for each mixture is multiplied by the number of width orders of selected marks. The reverse audit gives exactly the same A. A second implementation used independent integer state counts.

## Checks

Run `python -I -B layouts.py --toys`, `--aggregates` or `--exact`. The first two lines of expected.jsonl are the two pre-existing C126 records. The third is [Ω, choices, three rows as above]; each row is [threshold,A,B,C,flags]. In each row flags concatenate [100 k max(B,C)>Ω, 100 k A≤Ω, k A≤Ω] for k = 1,243,330. No downloads or writes. The primary tested 240 small cases (6,509 layouts) against direct enumeration. This caught a slack-count error before the real run, corrected without changing the certificate rule. Both full-size computations produced identical integer records. Original papers, languages, other scales, marker order, corpus-wide frequencies and intended segmentation are not inferred.
