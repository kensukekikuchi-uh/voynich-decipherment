# C712–C716: what anonymous masks cannot say about noise and independence

Two separate audits. C712–C714 construct opposite artificial error responses with the same older exact-count masks. C715–C716 test older herbal reference reuse counts while leaving the actual reference faces unnamed. Neither audit scores an original word, a physical interpretation, or independently known meaning.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c402-anchor-identifiability/expected.jsonl ../c405-cross-panel-conditional-anchors/expected.jsonl ../c575-folio-erasure/expected.jsonl ../c524-short-label-control-reuse/expected.jsonl | diff - expected.jsonl
```

## C712: keep the archived anonymous masks, not their unknown characters

Fix the same hypothetical four exact anchor bags with one two-member and one three-member unresolved class and six singleton classes. Construct one anonymous allocation consistent with C402, C405, and C575. The original pool of 20 extra types has one A-only type, eight types separating two of the three B pairs, and eleven empty masks. The other two pools have three and five types, sharing one type between the two folios; the third f68 panel has no added eligible type. Over the 27 different types there are two A-only types, thirteen separating two B pairs, one separating all three B pairs, and eleven empty masks. The four nonzero pair support counts, and the numbers of minimal selections in the old analysis, are unchanged.

In both artificial constructions, keep the same anonymous type identifiers and which pair each type separates. A distinct fixed tag on five singleton symbols identifies each type; the sixth singleton pads the letter count to twelve. The same shared type has the same tag whenever used. Both constructions therefore preserve the anonymous source/role shapes and type identities and can have identical word lengths. They do not use or presume the actual manuscript word lengths or reproduce actual spellings. The replay constructs four common synthetic anchors to enforce these class sizes on the same eleven letters.

## C713: all twelve keys can survive a single unknown letter change per bag

For a type isolating the A pair or isolating one B member, use a unit count on the differentiating member and zero on the others in that class. Any one of its original candidate bags is within one substitution of all others. For the B type that separates all pairs, use counts 0, 1, 2: the received counts 1, 1, 1 are within one substitution of every permutation. Each extra type can have its own permissible received bag. In the resulting artificial record every one of the twelve candidate keys remains compatible, even after receiving all 27 word bags. This is one substitution allowed independently per received word, not one error shared across the entire record.

## C714: the same masks and lengths can instead retain exact discrimination

Multiply the variable class counts by three and adjust singleton padding to keep each of the synthetic words at length twelve. Distinct predicted bags under any two keys are now separated by at least three substitutions whenever the exact predictions differ. Their one-substitution radius sets do not meet at those positions. Thus this artificial case keeps the same distinguishing power as its exact masks: two extra types and two possible minimum selections; five types and 52 minimum sets if one is erased at a known position. These opposite constructions show that adding even the same exact lengths to these masks need not settle robustness. The actual extra-word lengths and count gaps were not recovered. This construction does not infer a real error rate or measurement noise source.

## C715: can the old herbal controls furnish three pairwise disjoint lists?

Reuse the exact five archived reference-length windows, their counts, and the 120 available-face cap, edition by edition. Exclude the earlier target faces as in C524. A face enters every comparison whose word-count band includes it and whose recorded Currier group agrees. Over five comparisons, test all choices of three, without presuming a particular hidden Currier assignment. To check a disjoint choice, exclude every admissible reference-length/Currier pattern that would enter two or three of the chosen comparisons. Compute the minimum distinct faces for the five published reference counts by integer flow on the ordered length intervals. The solver also reproduces the old minima and admissible grouping counts before adding the disjoint constraint.

In ZL and RF, the three smallest comparisons already use 128 references, above 120. They cannot be pairwise disjoint. Across any choice of three full reference lists, at least eight distinct faces are shared by two or more of those lists in each of ZL and RF. For each trio let the sum of its reference counts be S. Its excess uses over distinct faces are at least S minus 120; a reused face contributes at most one excess use if all three length windows have empty common intersection, at most two otherwise. Applying that bound to all trios and constructing a matching anonymous length allocation gives a sharp minimum of eight shared faces and eight excess uses in those editions.

For IT, only comparisons 3, 4 and 5 can be disjoint; they can be fitted in 115 distinct faces in the anonymous model. The other named trios have more than 120 uses. Exactly three unlabeled Currier partitions fit that disjoint arrangement within the cap. All findings concern possible allocations to fixed bands, not actual sampled face identities.

## C716: the apparently independent IT trio imposes duplication elsewhere

If IT comparisons 3, 4 and 5 are disjoint, comparisons 1 and 2 must be in the same Currier group. If they were in separate groups, they would already use 118 distinct faces, leaving at most two outside their union. Every one of the remaining three comparisons uses more than two, so its group would have to be one of those two groups. At least two of the three would then share a group. Their disjoint lists use at least 65 faces together, more than that group's 59 plus the two unspent faces.

Comparisons 1 and 2 have the same exact length band, so with a common group their 59 reference faces are identical. A disjoint IT trio has 115 distinct faces, and hence at least 54 of that identical 59-face list must recur in the trio. An anonymous assignment shows the 54 bound is attainable. Reference separation within one trio thus would not make it an independent comparison against either of the other two. None of these constraints establishes actual overlap, physical source independence, a correct plant identification or any reading.
