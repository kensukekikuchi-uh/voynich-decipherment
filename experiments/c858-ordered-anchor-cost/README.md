# C858–C861: how much independent ordered evidence could break the old four-label key symmetry?

This is an anonymous aggregate check of the existing four f75r single-word L entries. Those entries are shared through the **same** H/V numbered P/L canonical projection, with matching digest `371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d`. C379's earlier cohort audit also established equality of the full admitted L-number-and-spelling sets with or without removal of internal synchronization padding; both methods use the four single-word entries inside that set. Neither current check runs either predecessor nor reads source data. This comparison does not include the different P inventory or whole-file pin from C415.

C379/C380 give 20 letter positions and 420 distinct within-word permutations summed across the four words. None has length one: subtracting two per word gives 20−8=12, exactly the sum of the within-word trigram positions, whereas a one-letter word would contribute one more to that sum under truncation at zero. C385/C386 give eight nonzero cross-slot multiplicity signatures and twelve exchangeable maps within each exact target-bag tuple. Under this injection model, each class of size j contributes j! permutations. Twelve requires one three-element class, one two-element class and six singletons; a class larger than three is too large, a factor of three requires a three-element class, and the remaining factor of two comes from exactly one pair. Thus the 11 active letters can be derived entirely in this L cohort, without joining another archive's P inventory.

## C858: at most one word may carry both exchangeable classes

In a slot any member of a class has the same multiplicity as every other member of its class. A slot that carries both needs three repeated **counts** from one class and two from the other (these are counts of distinct symbols, not repetitions of one symbol). Enumerate all unordered four-tuples of integer partitions with per-word lengths at least two, total length 20, and sum of multinomial within-word orders 420. There are eight anonymous templates under these margins, before the cross-slot checks. A slot can carry both classes only in the template having four words of length five, with three all-distinct words and one with one symbol repeated. In that case any joint slot is one of the all-distinct words, containing the five class members once each.

Two joint slots cannot coexist. They would fill ten positions entirely with the two classes. The six singleton signatures would then use only the other two slots. The six distinct nonzero vectors on two slots require at least 11 occurrences: the least possible total degrees are 1, 1, 2, 2, 2 and 3. Only ten positions would remain. The anonymous replay finds compatible assignments with zero and with one joint slot. So if genuinely aligned ordered answers were available for selected complete slots, one could break the within-bag class ambiguity with either one or two slots, depending on their joint support. Actual joint support, positions, and alignments are not known from the aggregate.

## C859: two selected slots need not cover both classes

For each of the eight templates choose the positive multiplicities of the size-three and size-two signatures, subtract their copies, and try to allocate the remaining counts to six distinct nonzero singleton signatures different from both marked signatures. Prefix-canonicalization only removes exchanges of singleton columns whose prefixes are still identical. Each result counts a feasible **marked signature choice in a template**, not a physical sample or a count of original words. Five templates survive, with 11 possible triples (number of slots supporting the triple, number supporting the pair, number supporting both). From the six unordered pairs of slots, the number jointly covering the two classes can be 1, 2, 3 or 4. This follows from inclusion-exclusion on pairs missing one or both classes. The actual coverage is not identified, and no randomized sampling of physical slots took place.

## C860: how much of a joint slot would be needed, if there is one?

Given the correct bag and an independently fixed source-to-target alignment, two different members of the three-element class and one member of the two-element class are sufficient; bijectivity then supplies the rest in those classes. A known word without its aligned positions is not enough under the original arbitrary within-word ordering rule. The hypothetical evidence here adds *aligned positions*.

If the verifier knows which three source positions are in the first class and which two are in the second before the target is opened, some contiguous three-position window always contains two from the first class and one from the second. Indeed the count of the second class changes by at most one across adjacent windows. It cannot be zero in all three windows, and the two different second-class positions cannot each belong to all three windows, whose intersection is a single position. A preselected three-position window covers the required class counts in only six of the ten artificial class arrangements; either fixed four-position window covers all ten. This is a design count, not a probability for the real page.

For a full five-position aligned answer, one known erased position leaves all twelve candidate map patterns distinct. In contrast the minimum distance between maps is two, attained by swapping two symbols inside a class. One erroneous answer at an unknown position can be detected but generally cannot be corrected: a sequence midway between two such maps is consistent with one substitution to reach either map. A valid ordered answer has not been obtained.

## C861: within-bag elimination does not identify the correct bag

The fixed original candidate pool has 3,705 ordered four-slot letter-bag tuples, each giving twelve distinct active maps, or 44,460 in all. Within each bag, genuinely independent aligned positions sufficient to resolve the permutations of both exchangeable classes leave at most one active map, and may exclude the entire bag. If independent answers only fix the size-three group, at most two remain per bag; if they fix just the size-two group, at most six remain. Thus the corresponding upper counts across this already frozen universe are 3,705, 7,410 and 22,230, respectively. For a separately supported candidate this would make a small independent position-to-position answer useful. It cannot rescue the same old C388 frozen contiguous comparison: adding aligned-answer conditions only removes maps from the already scored universe, and the old joint extension count there is zero. No target bag, actual surviving map count, or manuscript character value or meaning has been confirmed.

## Static replay

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c379-short-entry-letter-coverage/expected.jsonl ../c379-short-entry-letter-coverage/replay.cjs ../c385-lexicon-size-and-extension/expected.jsonl ../c385-lexicon-size-and-extension/replay.cjs > observed.jsonl
cmp observed.jsonl expected.jsonl
```

The older files are read only to check their hashes, compare the canonical pin, and extract anonymous aggregates. The fixture uses no original query letters, actual slot IDs, original images, candidate translation or plaintext.
