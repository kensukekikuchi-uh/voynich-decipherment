# C1039–C1044: even a complete coarse category answer does not resolve the old indexed alignment

Use the fixed anonymous factorial-exchange records in `experiments/c950-fixed-partition-assignment-radius/{README.md,expected.jsonl}`, with SHA-256 `d67c42edd28027fcdd11d89e001e0ac147942aaade0e3f78ba77f25850c83a51` and `4167eef5b2ee0ad4259905798962bdba59699428070cda8e180e526660f8263e` respectively. C950–C956 bounds the ambiguity of individual, separately archived witness partitions under C111. Here suppose an oracle supplies a **correct category tag for every matched interval**, not the exact reference index. Does a perfect coarse answer identify the indexed assignment in one such orbit? No for the coarse tag alphabets tested below.

There are 330 intervals and 359 reference indexes in each fixed witness partition. Let n be its matched intervals (329 in V/IT and 330 in the others). Each known exchange group permits all permutations of its fixed reference indexes, independently of the other disjoint groups. The archived orbit has at least 2^k assignments for that witness. No group membership or actual tags are inferred. The two constructions use different witness partitions and are not pooled.

## C1039–C1040: position-specific tags matter, but do not establish an index

Assume each reference index has one preassigned tag from q possible tags. The **global** tag histogram is identical across the whole orbit, since each member uses the same reference indexes. A complete, correctly registered **per-interval** tag profile can reduce the orbit. Conditional on that profile being compatible with the orbit, it leaves exactly the product of class-size factorials over all tags within each exchange group. Indeed all same-tag reference indexes can still be permuted freely among intervals that require that tag. The group has the same multiplicities whichever compatible tag profile is observed, so all its attainable profiles have equal fiber sizes. The same holds for their product. A profile incompatible with the orbit can reject that orbit, but cannot identify an index assignment inside it.

For example, a five-index group with two of one tag and three of another supports ten distinct positional tag profiles, each leaving 12 index assignments. Every profile also has the same total count for each tag, because the reference indexes used in the orbit are fixed. Concatenating the groups’ position-specific tag vectors is injective into all length-n vectors with those tag totals. Among q tags, that number is at most the balanced multinomial n! divided by the product of factorials of the q bin sizes as equal as possible: if class sizes differ by at least two, moving one item from the larger to the smaller lowers their factorial product. Call the resulting upper bound B(n,q). Thus each compatible profile leaves at least the ceiling of 2^k / B(n,q) assignments. This is a residual ambiguity within a fixed orbit, not a probability of a text or estimated frequency of semantic classes.

## C1041: exact index questions still required

With the profile, a class block of size b in one exchange group needs b−1 exact index answers to fix its last member by injectivity. If two items in a block remain unknown, swapping them remains compatible. Thus the minimum number h of exact row-specific index answers is the sum, over groups, of group size minus the number of distinct tags in that group. Even adaptive questions of this single-index form cannot do better. It does not constrain compound questions. In particular h is at least the sum of max(0,g−q) over group sizes g.

For a fixed n and a proposed upper budget h, the largest possible product of group factorials **allowing at most h excess above q** is
`m! × (q!)^floor((n−m)/q) × ((n−m) mod q)!`,
where m = min(n,q+h). To prove it, allow singleton dummy groups for unexchanged matched rows. If two groups exceed q, move all above-q mass from the smaller to the larger; the donor retains q positions. This conserves excess and raises the factorial product, because a move from size b to size a≥b multiplies it by (a+1)/b. Fill the rest as groups of size q and at most one smaller group by the same rule. The bound is nondecreasing as more budget is allowed: a remaining row can be moved into the largest group until it holds all n. The bound is attained by this anonymous group partition; to minimize answer count for those groups use q distinct tags wherever possible (or one for each item in a smaller group). This proves a sharp inference from n and the threshold 2^k alone, not that any particular archive realizes the bound. The replay also verifies the envelope on all small integer partitions up to 16 rows.

## C1042–C1043: worked lower bounds, for each witness separately

Each table cell is a lower bound on exact indexed answers **after already receiving the complete correct category profile**. Pairs are main witness / independently constructed witness, not repeated measurements on the same partition.

| Branch and edition | 2 tags | 3 tags | 4 tags | 5 tags |
| --- | ---: | ---: | ---: | ---: |
| V / ZL | 130 / 78 | 117 / 60 | 105 / 42 | 95 / 24 |
| V / IT | 126 / 75 | 113 / 57 | 102 / 39 | 91 / 20 |
| V / RF | 134 / 76 | 122 / 58 | 111 / 40 | 100 / 20 |
| U / ZL | 150 / 83 | 139 / 66 | 130 / 50 | 120 / 33 |
| U / IT | 136 / 77 | 124 / 58 | 113 / 41 | 103 / 22 |
| U / RF | 137 / 76 | 125 / 58 | 114 / 40 | 104 / 20 |

With a full binary profile, even the smallest independent bound is **at least 75 additional exact answers** and independently **at least 2^176 remaining index assignments** (the latter from the equal-fiber counting bound). A lower bound from h exact answers alone is 2^h, since b!≥2^(b−1) for each nonempty class block. The replay takes the larger of these two count bounds. Five categories still leave at least 20 exact answers under these same hypotheses. A unique assignment from complete tags alone requires enough possible tags to distinguish every item in the largest group, and actual tags that do so. The old lower bounds require at least six distinct tags in every separate independent witness considered here, and seven in one. Several flags can be treated as one joint tag; count only joint tag combinations that can actually occur.

## C1044: what would make it an empirical test

The tags and independent position-to-answer crosswalk must be frozen before comparing predictions. A truly observed empty answer may be a tag; unobserved cannot. Global totals alone do not test any position within this model. No independently grounded profile, tag assignments, exact target indexes or physical crosswalk is supplied by these old aggregate records. A semantic score would additionally have to measure meaning, not just index compatibility. This audit neither identifies the correct partition nor rejects all methods with richer evidence.

`node replay.cjs | diff - expected.jsonl`

The source-free replay uses pinned aggregate n and k, idealized category constraints, and artificial small integer partitions. It reads no original words, source replay, reference terms, images or index list.
