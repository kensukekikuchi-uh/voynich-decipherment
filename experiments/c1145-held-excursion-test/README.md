# C1145–C1150: test a proposed interior transition rather than just its endpoints

This is a prospective protocol, not a source observation. Some competing interpretations of an ordered passage may predict the same first and last state and disagree about what happens in between. To test one, fix the discrete order, the independently justified interpretation of each response cell, and the physically or semantically comparable registrations before opening held answers. A verified (0) means the observed baseline state, a verified (1) a different state, and an unknown means unscored, not baseline. Require both endpoint states to be known baseline. No independent registered state sequence has been established for the manuscript.

## C1145–C1146: how many contiguous excursions could the observed flags contain?

An excursion is a maximal nonempty run of 1 in the interior ordered grid. For each pair of consecutive known flags a,b with m unknown slots between them, the minimum number of new runs is 1 if a=0 and b=1, and zero otherwise. The maximum is floor((m+1+b−a)/2): there are m+1 transitions, their parity is fixed by the two endpoints, and an alternating fill attains the largest compatible count. Summing the minima and maxima over these anchor gaps gives the exact global endpoints. Every intervening integer is attainable because the unknown bits form a connected cube and changing a single interior bit changes run count by at most one. For example, a registered nonbaseline/baseline/nonbaseline sequence already excludes a one-excursion model, whereas the two baseline endpoints alone usually do not.

## C1147: what if an interior flag was incorrectly assessed?

The minimum number of observed flags that would have to be wrong to make the true trajectory static is just the observed number w1 of 1 flags. For exactly one nonempty excursion, take a contiguous nonempty interior interval in which to put 1 while keeping the rest 0. Compared with the static disagreement cost w1, an observed 1 in the interval repairs one disagreement, an observed 0 adds one, and unscored flags contribute zero. Thus the minimum disagreement count for the one-run model is w1 minus the largest interval gain with weights +1,−1,0. This is a separate fault budget, not an attribution of actual errors to any witness. If there are no interior positions then a nonempty run is infeasible.

## C1148–C1149: a precise sampling budget if an excursion must last at least L slots

For prospective testing on N registered interior positions, compare a static trajectory to one changed contiguous interval of length at least L, where 1≤L≤N. Suppose at most b arbitrary erroneous values at unknown sampled positions and at most e known erasures among the selected positions are allowed under each interpretation. Their candidate predictions remain distinguishable for every run placement precisely when each length-L window contains at least r=2b+e+1 selected positions. Those are positions where the two models differ. If too few were selected in some length-L window, erase up to e differences and split the rest between errors under the two explanations; one observation could then fit both. If r>L, even examining every position cannot give this worst-case guarantee.

For r≤L, write N=qL+R. The exact minimum number of selected positions is
`q*r + max(0,R+r−L)`.
The q disjoint full windows each require r. The final length-L window overlaps the last full window in only L−R positions, so any remaining quota must come from the tail. Selecting the last r residues in each length-L period attains both bounds, including in the truncated last period. This counts positions, not statistically independent reports. If a single provenance failure would corrupt several at once, the declared fault unit must change.

## C1150: how to use the check without importing the answer

Register comparison scope, possible states, observation order and error unit independently of the proposed reading. For a particular claimed interior trajectory, a certified contrary flag can reject the exact claim. For an existential excursion, missing flags are not evidence against it; use the explicitly stated possible counts or fault bounds. Evidence off the declared grid and copies with shared lineage are different questions. No such independently registered manuscript sequence, source text, transition semantics or reading was obtained. This is a synthetic design validation only.

`node replay.cjs | diff - expected.jsonl`

The replay exhausts small binary and partial abstract trajectories and small sampling masks. It contains no historical words, witness outputs or images.
