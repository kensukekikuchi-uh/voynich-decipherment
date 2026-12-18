# C520–C523: distinguish an identifiable comparison from an available validation

These are calculations on existing archived evidence for two different comparisons: an illustration-class design and potential herbal opening names. They are not new predictions, don't use the original figure or source text, and do not identify a word. Earlier method bytes are hashed but not executed.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c257-illustration-support/expected.jsonl ../c257-illustration-support/replay.cjs ../c268-outside-examples/expected.jsonl ../c268-outside-examples/replay.cjs ../c272-explicit-herb-labels/expected.jsonl ../c272-explicit-herb-labels/replay.cjs | diff - expected.jsonl
```

## Minimum source coverage for the additive class design (C520)

C258's graph represents a scalar feature with an expected class effect and a cell effect. A cell is fixed by quire, hand and Currier. The old aggregate gives direct comparisons B/T in M, C/T in N, H/P in O, and H/T in A and H. S remains disconnected, and the other five classes form a tree after parallel quire supports are combined. To keep all five connected requires collecting M, N and O and at least one of A and H. Therefore this observed design has exactly two minimal support sets, each using four quires. This is structural availability; it says nothing about feature accuracy, subject matter, or what happens when class and cell interact.

## A known lost quire and an unknown bad quire are different (C521)

Keep the additive-no-interaction model and suppose exact feature means would be recorded for the design cells. For a target class contrast, the minimum number of quire blocks on which two fitting model parameter sets can disagree while changing that contrast is the minimum number whose omission disconnects the classes. If the retained graph connects the classes, equal expected values on it fix the difference. If it disconnects them, shift all class effects in one component and offset that constant in its surviving cell effects. The surviving means are unaffected.

For H/T the distance is two; for the other nine contrasts within the five connected classes it is one, and the five contrasts involving S have distance zero. Thus only H/T is structurally recoverable after any one **known** quire erasure. None is uniformly correctable if one **unknown** quire's entire feature block may be wrong under either candidate explanation: two model means that differ in two blocks can be mixed, keeping one block from each. This is a statement about exact fitted expectations under a narrow model, not a claim that feature observations, quires or manuscripts are independent or that any contrast has been measured.

## How many genuinely different held pairs are already available? (C522)

The stricter C257 comparison in ZL admits three H/P pairs on four distinct held faces in one quire. The unordered face-pair graph is simple and bipartite: every edge crosses from H to P. A graph with these counts and no isolated face must be a four-vertex tree, either a path or a star. Its maximum number of pairs without a reused face can therefore be one or two—not three. In the worst case, removing a single held face leaves zero pairs for a star or one pair for a path. The published aggregates do not distinguish these shapes. Independently, the qualifying P-class training faces for that held comparison are recorded in a single other quire. Under the same training requirements, omitting that quire removes support for all three held pairs. No classifier was fitted; IT and RF have no eligible strict pairs, not negative predictions.

## A promising looking opening is not a cross-check (C523)

C268 identifies four outside-example herbal openings with complete three-edition coverage, a common spelling and a single written-unit division. C272 uses the same pinned editions and outside-example face exclusions, plus removal of one specified two-face folio. The opening definitions are closely related, but the two parsers do not capture line ends in exactly the same way, and we have not rechecked the recorded words. Thus at most two of the four openings are excluded and two to four remain, but none can be checked by the C272 exact opening/separate large-plant label test: **there are no admitted same-face opening/label pairs in the entire remaining outside-example universe in any edition**. In C272 itself, the one outside-example face in each edition with a large-plant label has at least one pure label token but no pure opening token under C272's registered rule. This does not imply that any particular C268 candidate lacks an Lp label. The corresponding face need not be the same across editions. An opening later in the body would be a new choice, not a replacement for absent validation here.

C268's separate folio-number diagnostic, after removing the opposite face of an illustrated example, retains two distinct folio numbers. Removing the extra single folio can leave one or two of them, but adds no eligible C272 comparison. This is a bound, not a restored folio identity or evidence that a page's name is absent. Editorial label classification, visual resemblance, lexical segmentation and independently known named referents are different measurements.
