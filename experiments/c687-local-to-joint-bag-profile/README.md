# C687–C692: how many fixed words can witness a failure of joint bag compatibility?

This generalizes the two-position letter-count signature in C682–C686. Suppose there are k registered word slots, with the proposed source and target positions fixed in advance. Only the order of letters **inside** each word is free. The exact counts of every character in the k words define its k-coordinate profile. A shared injective character mapping between the active source and target symbols exists precisely when their multisets of full profiles match. Nothing in this note supplies the target counts for the manuscript.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c682-paired-label-invariants/expected.jsonl ../c682-paired-label-invariants/replay.cjs | diff - expected.jsonl
```

## C687: a sharp bound for local agreement hiding global conflict

Let f be the difference of two profile-multiplicity tables. Suppose all its projections onto r coordinates vanish, meaning the multisets agree on **every** subset of r word slots. If f is nonzero, its positive part and its negative part each have at least 2ʳ distinct profile points in their support. For integer multiplicities, each part therefore has volume at least 2ʳ.

The proof is by induction. At r=0 the total mass is zero and a nonzero difference needs both a positive and a negative point. At r≥1, total mass is still zero, so at least two support points differ in some coordinate j. At least two different slices obtained by fixing that coordinate are nonzero. In any such slice each (r−1)-coordinate marginal vanishes: it is part of the original r-coordinate marginal that includes coordinate j. By induction each nonzero slice has at least 2ʳ⁻¹ positive and 2ʳ⁻¹ negative profile points. The two slice supports are disjoint, proving the claim. The support-size bound works with real signed weights too; the volume bound stated above uses integer counts.

## C688: all small tests can pass without a common map

Take the even- and odd-parity binary profiles in r+1 coordinates, replace each bit by 1 or 3 to keep all characters present in every word, and append identical constant slots of count two if desired. Each set has 2ʳ profiles. Every r-slot projection has the same multiset because there is always a remaining parity coordinate to vary. The full multisets are disjoint. For r≥1 this construction also gives the same total word length in every slot. The replay checks this at several sizes and verifies the smallest pairwise example in an exhaustive three-coordinate binary toy population. The bound is therefore sharp in this character-profile model, not just an asymptotic warning. Even all those local matches can be unique and still not select a common map.

## C689–C690: a small alphabet makes an incompatible proposal locally falsifiable

When each side has at most m active symbols, pad each profile multiset to size m using all-zero profiles; they represent unused symbols. For a subset of words a nonzero-only profile match can be padded back to size m on both sides, so the zero multiplicities agree too. If m < 2ʳ, a nonzero global difference would require more than m profiles in a positive part, a contradiction. Thus every r-word subset having exact count-bag compatibility implies full compatibility. Equivalently, an incompatible proposed list has a witness involving at most r registered word slots. If the scope is shorter than r, check the full scope.

For m=11, **all four-word subsets** suffice, provided the same proposed words, boundaries, normalization and mapping hypothesis are fixed. Checking all triples is not enough in general: the replay shows a parity counterexample with eight profiles, plus three identical profiles added to each side to make eleven. Choosing a handful of favorable tests is not the same as checking every subset. A narrower support-count bound can also apply when one padded side has fewer than 2ʳ distinct full profile values, even if its total multiplicity is higher.

## C691: intended use and exclusions

When a fixed proposed plaintext and its exact per-word counts are independently specified, the result bounds the size of a set of words needed to certify **incompatibility** for a small active alphabet. It does not make positive partial tests semantic evidence, tell which words to choose, or remove the need for fixed word correspondences. In a real analysis with all counts available, comparing full profile signatures directly can be cheaper than checking every subset. Choosing a different target position for each tested subset, allowing boundary movements, using a many-to-one map, or interpreting rounded/colliding features as exact counts is outside the result. No independent count bags, plaintext proposal verified here, manuscript symbols or actual source data are supplied.

## C692: why “all of the subsets” matters

For any specified missed r-slot subset, the same kind of parity construction can use r variable coordinates **exactly on that subset**, keeping every other slot constant. Then the two sides differ on that designated projection. Every other r-slot subset misses one of those variable coordinates, so its projection agrees. For the eleven-symbol four-slot question, use eight parity profiles per side and add three identical positive profiles to each. The replay checks each of the 35 possible designated omissions among seven word slots. Thus a fixed plan that skips one of the required subsets can accept a false joint fit in an abstract case satisfying the alphabet cap. This is not a lower bound against algorithms that inspect full profiles or choose later queries using other available information.
