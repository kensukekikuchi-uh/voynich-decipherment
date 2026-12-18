# C870–C874: choose hypothetical ordered anchor slots under the older exact label-shape constraints

C870–C873 tighten the deliberately broader C858 aggregate-only check by restoring the separately proved C744–C756 facts about the same four single-word f75r L records. Their local count patterns in recorded order are A, B, B, B: A has one doubled type and three single occurrences; B types are each all distinct and have length five. They have eight cross-slot multiplicity classes (one class of three symbols, one of two, six singletons) and no nonidentity whole-profile slot permutation. C745 derives that last fact from an exhaustive unique ordered four-distinct-type fit at the fixed smaller prefix, not from physical reading order. C755 enumerated 1,200 anonymous candidate tables before the symmetry filter and 1,110 after; we independently reproduce that denominator, then examine where the two exchangeable symbol classes can be identified with independent **ordered** evidence.

A word is said to cover a class when its count profile includes that class: every member appears if one does. An aligned known answer would fix all values appearing in that word, **conditional** on correct target bag and correspondence. Knowing a bag but not its aligned positions does not break the old exchangeability. Counts here are abstract profile tables and have no empirical probability interpretation.

## C870: dependable choices differ if the class support is known

In 54 of the 1,110 admissible tables a single word covers both classes; in each such table it is exactly one B. The other 1,056 tables would require at least two chosen slots. Asking all three specified B slots would cover both classes in 1,080 tables. Preselecting A and any specified pair of B slots covers both in 640 tables; for every table at least one of the three A-plus-two-B choices works, but only 78 tables admit all three choices. This is a distinction between choosing after independent source-support classification and committing to a fixed subset before it. We do not know which table, support, or actual slot would apply.

## C871: losing one known whole-word answer is a different problem

Before collecting answers, fix a subset of words. It tolerates the known absence of any one complete aligned answer exactly when both classes are represented at least twice in that subset. Only 54 of the 1,110 tables allow this with all four words. Of those, 18 already allow it with the three B words; 36 need all four for this **fixed-subset** guarantee; in 1,056 no fixed subset guarantees recovery for every possible choice of one missing word. Some individual loss patterns may still preserve coverage. No two-word fixed subset can be robust because at most one word carries both classes. Exactly 18 tables are both one-word-resolvable and robust using sufficient words; the equal totals of 54 do not identify the same group of tables. A later adaptive choice after a known missing response is a different design, and no answer is obtained here.

## C872 and C873: one independently observed source overlap could change the plan

Among the tables with neither exchangeable class in A (894), evaluating all B labels always covers both. With the pair but not triple in A (210), all Bs still cover both in 186. In the six tables with the triple in A, the triple occurs **only** in A and the pair occurs in exactly two B slots: no collection of B answers can replace A for the triple. None of the tables places both exchangeable classes in A.

Restoring C756's independent calculation of possible source overlap does not disclose which overlap is real. Within these tables, A shares exactly one type with the B union if and only if its three-letter class is present only in A. One direction follows directly from the previously proved fact that the shared type is A's doubled type: the other three have the same A-only signature. For the converse, if A's three-letter class is A-only it accounts for all three single-occurrence types in A. The already proved nonempty A-to-B overlap then has to be the one doubled type. The remaining conditional counts are from the enumeration. An independently recorded overlap of one would therefore make A indispensable for this narrow test, but the actual overlap, labels, bag and corresponding target values all remain unknown. This is not a claim of an observed same-plant name, a language choice, or a reading.

## C874: if the overlap count is independently known, commit to a smaller set before seeing answers

Suppose the only additional source observation is the number of **distinct** types shared by A and the union of the B words. For each count, minimize the fixed set of complete ordered word answers needed to cover both exchangeable classes in every admissible table with that count.

| Independently observed count | Smallest fixed sufficient set |
| --- | --- |
| 1 | A and any two of the B words (three words) |
| 2 | All four words |
| 3 or 4 | The three B words |

When the count is one, the triple must be read in A and the pair appears in exactly two B slots, with the missing B allowed to be any of the three. At count three or four neither class can be exclusive to A: an exclusive pair alone would force at least two distinct A types to be absent from the B union, and an exclusive triple would force at least three absent. The counterexamples against fewer fixed slots follow from the enumerated profiles grouped by the observed count. These are no-loss guarantees for hypothetical correctly aligned answers, not estimates that the answers are available. The actual overlap count has not been measured.

## Offline check

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c744-shape-order-and-fit-symmetry/expected.jsonl ../c750-l-label-shapes-and-overlap/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

Replay reads only fixed historical audit aggregates and enumerates anonymous profiles. It does not execute earlier code, infer actual word order, acquire text or images, or reproduce any source character.
