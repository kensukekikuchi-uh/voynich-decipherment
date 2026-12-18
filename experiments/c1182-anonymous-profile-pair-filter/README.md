# C1182–C1187: some anonymous label profiles cannot fit the archived pair tests

This is a source-free continuation of the short-label control, not a new retrieval or reading. Static pins: `experiments/c750-l-label-shapes-and-overlap/README.md` SHA-256 `45f9871a9202ca014119a8d092dfc3ae6801a56a8cabcf3dc31b7ffbf365cda9`, its `expected.jsonl` SHA-256 `6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4`, and `experiments/c1169-shared-phrase-control-denominator/README.md` / `expected.jsonl` SHA-256 `cfb8171d0c482c763733cc3aac1dfbc0b38eb1da4e4d20596141aa4e043970a7` / `b0b8920b80977af93d377c23e2215685544f6f5eef169386cb5aca1f95d4afb8`. No unreviewed inputs or old replay execution.

## C1182–C1183: combine two archived constraints on the same four slots

From C751 and C755, model the first slot A as containing four distinct abstract symbol classes, one used twice; the other three slots B1, B2, B3 each contain five distinct classes. There are eleven active classes in total. A joint count profile records the A multiplicity and the three B presence bits. Its profile class sizes, the numbers of abstract letters sharing each common profile, are 3, 2 and six 1s. This evidence also excludes every nontrivial permutation of B slots fixing the table (C745/C755). That yields 1,110 anonymous tables before forgetting the B order, or 185 after.

C1172 gives a constraint not used by that enumeration. The B pair intersection sizes in the retained editorial labels must have exactly two equal and the remaining one different: the three observed ordered-fit counts 4, 4 and 6 partition the same reference pool of four all-distinct words into six unordered pairs. The two count-four pairs must refer to the same reference class of two pairs, since distinct classes of size 2, 2 and 3 would exceed six. The six unordered reference pairs therefore have overlap-size class counts 2, 3 and 1. Two source comparisons test the size-2 class; the other tests the size-3 class. The source comparisons are not independent data. The actual values and the order of the equal pair sizes are unknown.

Apply this constraint by enumerating joint profiles rather than choosing real spellings. Of 1,110 oriented anonymous tables, 624 survive, or 104 after quotienting by the six permutations of the B slots; the action remains free by the symmetry gate. These are feasible tables under only these archived aggregate constraints, not 104 possible meanings, not a probability, and not evidence that each table fits all other archived searches.

## C1184–C1186: two falsifiable conditional distinctions

The surviving counts by the number of A's distinct classes shared with the union of B, from one through four, are 6, 12, 246 and 360 before forgetting B order. This remains compatible with all four possible shared counts; the older single-shared-letter implication of C756 is unchanged.

If a pair among the B slots has no shared symbol class, their sorted intersection sizes must now be (0, 2, 2); every one of A's four classes must occur in the B union, and the B triple intersection is empty. This uses the new exactly-two-equal constraint: the old broad enumeration admitted disjoint pairs in other patterns.

A shares exactly two distinct classes with the B union if and only if the three B pair intersections, in sorted order, have sizes (2, 2, 4) in the filtered tables. In that case exactly two classes are in all B slots and the class doubled in A is not in any B slot. In the other direction, knowing the number of A classes that occur in B is not the same measurement as observing the intersection of any particular pair of B slots.

## C1187: target of any independent check

Neither branch is observed. If accurate independent classifications of symbol equality at these same four labels become available within scope, they can test the count and intersection claims separately; knowing only which symbols appear frequently would not suffice. The current archive supplies structural constraints on an editorial cohort, not independent physical labels or meanings.

`node replay.cjs | diff - expected.jsonl`

The replay constructs only abstract masks and counts, does not recover a spelling, and consumes no source file.
