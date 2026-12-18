# C744–C749: local shapes, global order, and vocabulary multiplicity

Audit the frozen C385–C390 aggregates and method, without executing it or reopening manuscript or Latin source data. The four source slots are the historical f75r short entries used by that archive. The target is one comparison Latin dictionary built from body words. No target entry, letter value, meaning, or manuscript reading has been verified.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c385-lexicon-size-and-extension/expected.jsonl ../c385-lexicon-size-and-extension/replay.cjs | diff - expected.jsonl
```

## C744: repeated local shapes are identifiable from search bookkeeping

The old per-slot dictionary filters use the exact multisets of within-word letter multiplicities. Two slots with the same such shape therefore have the same candidate list, while slots with different shapes have disjoint lists. At prefix 152 the four list sizes are 8, 19, 19, 19 in that order, since the first slot visits eight candidates. The traversal counts visits after skipping reuse of a literal type and before checking the common-map prefix constraint. The prefix has 16 kept pairs and 7 kept triples. In entering slot 3, it visits 288 instead of 16 times 19, exactly one skip per kept pair. The first slot's size-eight list is disjoint, so only the second-slot candidate can explain the skip; slots 2 and 3 have the same shape. Entering slot 4 incurs 14 skips relative to 7 times 19, exactly two per kept triple. Slots 2, 3 and 4 therefore share one shape distinct from slot 1. The archive's 304, 608 and 1,216 counts support the same inference. This yields an anonymous pattern A, B, B, B without recovering any character counts themselves.

## C745–C747: a whole-tuple symmetry is different from equal local shapes

At the 152-type prefix there is exactly one complete compatible ordered tuple of four distinct literal types. Consider any permutation of the four source slots that preserves the entire multiset of ordered character count vectors. Its permutation of the unique target ordered tuple would preserve compatibility; since the four literal types are distinct, a nonidentity permutation would give another exact tuple in the same dictionary. This contradicts the certified exhaustive count of one. Thus the source profile has no nonidentity slot permutation preserving it. Equal full bags in two source slots would allow at least the swap of those slots without changing any profile, so the four source bags are distinct. The same holds for the four target bags in each exact fit, by the injection.

The four slots consequently have 24 distinct global profile orders but only four distinct local shape orders: one per possible placement of the A slot. In the earlier positional test A came first or last, giving 22 or 10 local opportunities, respectively. For each placement all six permutations of the other three slots have the same local opportunity set, not just the same count. Except for the one actually evaluated in each, their global matches are unscored, and the intermediate placements of A are unscored even locally. A fixed target position tuple can satisfy at most one of the distinct global orders exactly. This is a way to reuse a local screening pass without reusing its global outcome. No new positional search was run.

The unrestricted vocabulary fit, by contrast, cannot prefer a source slot order: any reordering of the source induces the same reordering of its compatible ordered lists, a bijection on the old dictionary choices. The four recorded short entries are not a verified ordered sentence. The toy path and star examples show why the joint profile may or may not have a symmetry despite the same local repetition patterns.

## C748: reorder and spelling ambiguity are separate

If the same unordered set of four target bags had two compatible assignments to the fixed source slots, their difference would induce a nonidentity slot permutation preserving the source profile. Thus the archive's 3,705 compatible ordered bag lists are also 3,705 different unordered sets of full bags. The 4,121 compatible literal type lists similarly represent 4,121 distinct unordered sets of types. This does not say each bag has a unique spelling. The 416 excess type lists imply at most 416 of the bag sets can support more than one literal spelling list and at least 3,289 have only one. Even if a true target bag set and its assignment were independently known, the archive still gives 12 character keys for that assignment. None has been independently confirmed.

## C749: a fixed hypothetical draw of words is not a reading test

For calibration only, randomly reorder uniformly the **same** enumerated vocabulary of 1,216 types and take its first m types. Each of the 4,121 compatible type sets appears in that prefix with probability C(m,4)/C(1216,4); summing gives the expected number of compatible sets without assuming the sets are independent. The approximate expectations at m=76, 152, 304 and 608 are 0.0583, 0.9717, 15.86 and 256.29. The counts for the old fixed hash order were 0, 1, 19 and 387. The comparison does not model the actual fixed hash ordering as a random trial, supply a significance test, or make the selected Latin dictionary an independent answer set.
