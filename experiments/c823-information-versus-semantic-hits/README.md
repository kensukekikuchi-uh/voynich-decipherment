# C823–C828: structural scores, correct hits and false candidates

C823–C825 calibrate what information and margins can say when a meaning reference is or is not present. No published mutual-information value is imported. C826–C828 use a separate known-Latin edition with a planted boundary shift and known indexed true location, already audited in C339/C340. This distinguishes retrieval metrics using actual old control counts. None of these measures a manuscript reading.

## C823: equal information and equal cue marginals can give different best exact-hit rates

Let the external answer Y be binary with P(Y=1)=1/4. Construct two artificial cues. In arm A, the cue splits the population in half, with positive posterior probabilities 0 and 1/2. This is informative, but the most probable class remains negative or tied; the population Bayes accuracy stays 0.75. In arm B, independently reveal the correct Y with probability t, and otherwise show an erasure. Take t=(h(1/4)-0.5)/h(1/4), where h is binary entropy in bits. The conditional entropy is then 0.5 bits in both arms, giving I(X;Y)=0.311278124459 bits. The marginal truth prior is identical. With the revealed cue the population Bayes accuracy is 0.75+t/4, about 0.845922136649.

Even the cue marginals can be matched. Make the observed cue a pair (U,V), where its first coordinate has the fair two-way marginal of arm A and its second coordinate has the reveal/erasure marginal of arm B. In A, use U to define the posterior and make V independent noise; in B, use V and make U independent noise. Under both models the joint marginal of the cue pair is the same product; the corresponding conditional distributions of Y and Bayes accuracies may differ. The replay constructs that common cue marginal explicitly.

At ideal log loss, where the forecast uses the true conditional probabilities, both arms improve by the same mutual information in bits. Thresholded exact accuracy is a different question. A manuscript structure score or character-to-character dependence is not itself mutual information with a semantic answer.

## C824: exact Bayes-gain bounds at a known binary prevalence

Assume the true joint distribution of cue and binary answer is the object under study. This does not assume that the cue and truth are statistically independent: “external truth” means it is determined without relying on the proposal being scored. Let p be the smaller prior class probability, 0<=p<=1/2, and let H=h(p)-I(X;Y). If Q is the posterior probability of the minority class and E is the population Bayes error, E is the expectation of min(Q,1-Q). The binary entropy chord inequality h(q)>=2 min(q,1-q) gives 2E<=H. Concavity gives H<=h(E). Also E<=p because the cue can be ignored. Thus the sharp interval for the gain over the prior-majority rule is:

```
max(0, p - H/2) <= population Bayes accuracy gain <= p - inverse_binary_entropy(H)
```

The inverse is the branch with output in [0,1/2]. If the cue alphabet is unrestricted these endpoints are attainable. For the lower endpoint when H>=2p, mix the constant posterior p with the two-point posterior on 0 and 1/2 of mean p. For H<=2p, put mass H on posterior 1/2, mass p-H/2 on 1, and the remainder on 0. For the upper endpoint, put mass on e and 1-e, where e is the inverse entropy of H, and choose weights with mean p (a constant posterior handles e=1/2). Mixtures of endpoint constructions with a visible, independent choice of construction allow all intermediate gains at the same p and H. The result is for the population optimum, not for an estimated classifier, a fixed binary cue alphabet, or a finite manuscript sample. In particular zero gain is possible even with positive information up to h(p)-2p.

For p=1/4 and H=0.5, the sharp range is 0 to about 0.139972135562 in accuracy, so the two C823 constructions need not exhaust the range. No semantic p, conditional entropy, or information on the true manuscript has been established here.

## C825: coverage counts and hypothetical truth margins still need the joint match

The prior C498–C500 gate had nine jointly eligible positions including the proposal, and three passed a fixed written-unit-coverage test. This is not a semantic label. Under a purely illustrative assumption of exactly **one** semantically positive position among those nine, a classifier taking the three coverage passes as its positives would have five correct binary decisions if it missed that position, or seven if it included it. An always-negative rule would have eight correct binary decisions under that assumption while identifying none of the true positives. This is an example about simple accuracy only, not a claim that all-negative is preferable under a criterion that values a recovered positive answer.

In general with N positions, u predicted positives, v true positives and a joint positive count j, correct decisions are N-u-v+2j. The two positive margins alone do not determine j. The actual positive count and independent same-position truth in this scope are not known; we are not estimating real semantic accuracy from the three structural passes. A genuine test requires at least one independently adjudicated same-position answer with a scoring rule fixed before predictions. One such result could make one prediction testable; it would not establish the entire manuscript.

## C826: at known true positions, all-pair accuracy can reward a weaker recovery rule

The old fixed two-word shifted-query cohort has 77 queries, each against 13,824 candidate location IDs with exactly one known gold location, a total of 1,064,448 query-location pairs. A true positive means that specific gold location; the correct chapter at another position is not enough. Each method selects a set of possible locations. A pair-level binary classifier calls entries in the set positive and all others negative.

| Method applied to the same 77 shifted queries | Gold included | Gold is the only candidate | Wrong candidate pairs | Binary accuracy on all query-location pairs |
|---|---:|---:|---:|---:|
| Return no candidates | 0 | 0 | 0 | 99.992766% |
| N: no repair | 0 | 0 | 850 | 99.912913% |
| S: allow one neighboring character move | 77 | 6 | 3,835 | 99.639719% |
| M: allow one corresponding merge | 77 | 1 | 15,286 | 98.563951% |

The binary score ranks an empty answer and the baseline N above S and M even though neither recovers any gold locations. The search rules allow undoing or bypassing the planted shift, so gold set inclusion by S and M is guaranteed by construction; unique identification is not. The denominator of 77 answers and that of more than one million possible pairs cannot be substituted for one another. The gold location here is independently fixed by the planted-control setup, not a truth label for the manuscript or a demonstration of general Latin reading.

## C827: bounds on guessing from those sets, not a measured guessing rate

Hypothetically choose a query uniformly, then one returned location uniformly, treating no candidates as failure. For every query where the gold is present and there are w wrong locations the hit probability is 1/(1+w). The bounds below use the archived counts, without reconstructing the actual per-query sets.

Using only the number of ambiguous queries, the summed wrong locations and the common cap of 13,823 wrong candidates per query, the smallest possible rate is achieved by balancing wrong counts as evenly as possible over ambiguous queries. The largest is achieved by making them as uneven as possible, respecting the cap and a minimum of one wrong location in each ambiguous query. This follows from the decreasing convex function 1/(1+w). The location-only count relaxation gives S 9.47%–53.25% and M 1.79%–49.35%.

The available wrong-chapter margins tighten the relaxed upper endpoints. In both S and M, the unique-true chapter count equals the unique-true location count. A unique-true location implies a unique-true chapter; so every location-ambiguous query in these aggregates also has an incorrect candidate chapter. The wrong chapter count in such a query is between one and min(w,76), because the true chapter is already known to be included and there are only 76 other chapters.

Write m for the number of ambiguous queries, F for the total wrong locations and C for the total wrong-chapter incidences. For the k queries with largest wrong-location counts, their wrong-location sum is at most min(k times the candidate cap, F minus max(m-k, C-76k)). The complement needs at least one wrong location per ambiguous query and enough wrong locations to represent whatever wrong chapters the first k cannot hold. The synthetic maximum is attained by concentrating the minimum C capped counts into as few queries as possible among the m, then concentrating the excess location counts into the already saturated queries. In these two cohorts this construction attains those upper partial sums at every k. The balanced lower endpoint already has enough capacity for the chapter margin. Therefore, in the **relaxation using these location and chapter margins only**, the ranges are S 9.468291%–36.369975%, M 1.787005%–15.253074%; N is zero. These are sharp over the anonymous degree constraints used here, not recovered averages, a claim that the extremizing matrices occur in the Latin edition, or a joint comparison of the actual S and M sets.

## C828: the actual comparison is nested and more false candidates can only hurt this chooser

For each fixed shifted query the old implementation includes the unmodified signature in S, so it contains the N candidate set. If S succeeds after moving one letter between adjacent query words, merging those two corresponding bags on both sides preserves the same injective word-bag match, since the move leaves their combined bag unchanged. M includes that merge branch as well as the unmodified signature. Thus per query the position sets obey N subset S subset M. There is no inference from simply having more aggregate candidates.

For S to M on two words, all 77 golds were already included, M added 11,451 wrong query-location pairs, and five previously unique true answers became ambiguous. On three words the corresponding counts are 0 new golds, 132 added wrong pairs, and 32 transitions from unique to ambiguous. If the artificial uniform chooser of C827 were used on the paired queries, every such transition drops its hit chance from 1 to at most 1/2, and the other queries' hit chances cannot rise. Its mean hit rate therefore falls by at least 5/154 (about 3.25 percentage points) or 32/154 (about 20.78 points) respectively. This is a guaranteed deterioration for that selection rule, not a claim as to how much actual researchers would improve by ranking candidate positions. No query identities or exact realized uniform hit rates are disclosed.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c498-star-witness-dependence/expected.jsonl ../c339-known-text-boundary-calibration/expected.jsonl ../c339-known-text-boundary-calibration/replay.cjs | diff - expected.jsonl
```

The replay pins the three earlier files. C339's method is used as static evidence and is not re-executed on the Latin text. The wrapper constructs the artificial cues, performs 40,401 endpoint grid checks (40,201 distinct parameter pairs), and verifies the anonymous arithmetic on the known-control output. Verification used in-memory file, hash and standard-output adapters. No original Latin or manuscript text, semantic truth labels, or empirical cue-to-meaning probabilities are obtained. Independently verified manuscript readings: zero.
