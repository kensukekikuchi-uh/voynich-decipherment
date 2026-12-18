# C249-P/V: can a locked label rule recognize three proposed herbal counterparts?

**None of the three proposed targets contained its small-fragment label as an exact admitted word, under any of the three transcriptions.** A spelling rule calibrated on known Latin chapter names returned a proposed target once, for fragment 95 under IT. It also returned fourteen other candidate faces for that label, and the effect was absent in ZL and RF. No plant or word was identified.

## Freeze the addresses before checking spellings

Use the two small-herb source panels f99v and f100v from the [quire 19 catalogue](https://www.voynich.nu/q19/index.html); these are distinct from the small panels tested in C244/C246. They were not randomly sampled; neither they nor the shared manuscript can be called a historically unknown validation sample. As [the catalogue's introduction to pharmaceutical pages](https://www.voynich.nu/illustr.html) explains, the catalogue uses Petersen's reference numbering.

Before checking any name, a separate reader matched ZL's editorial number comments to the locus type. Only a single Lf plant label qualifies; Lc container labels do not. Fragment 95 has a container and plant entry (95a and 95b); keep f99v.2 for the suggested f44r. Fragment 110 has two plant entries (110 and 110b), and **was excluded before scoring**, rather than picking one against f34v. Fragments 133 and 136 map to f100v.3 and f100v.6 for the proposed f13v and f90v2. Six selected annotation guards are in the ZL replay; the scoring addresses for IT and RF are those same frozen loci, not independent new identifications.

## What did the proposed rule retrieve?

From the pinned transcriptions used in C239 (link below), each selected locus yielded one pure token; unresolved or split labels would be unscorable. Apply the C244 rules for P0 prose: admit only full lowercase ASCII tokens after removing editorial comments/paragraph tags, making explicit internal breaks into separators, and splitting on dots/whitespace. Candidate faces must have the same herbal section and Currier-letter metadata as the proposed target and a running-word count between 75% and 125% of that target, inclusive. The candidate set includes the proposed target itself. The counts of other faces therefore exclude the target.

| Edition | Fragment | Candidate faces | Exact: proposed / other hits | Relaxed: proposed / other hits |
|---|---:|---:|:---|:---|
| ZL | 95 | 56 | no / 2 | no / 13 |
| ZL | 133 | 46 | no / 1 | no / 7 |
| ZL | 136 | 45 | no / 0 | no / 0 |
| IT | 95 | 63 | no / 2 | **yes / 14** |
| IT | 133 | 45 | no / 2 | no / 7 |
| IT | 136 | 53 | no / 0 | no / 0 |
| RF | 95 | 59 | no / 2 | no / 14 |
| RF | 133 | 40 | no / 1 | no / 8 |
| RF | 136 | 47 | no / 0 | no / 0 |

The C248 relaxed rule retains exact matches, or requires a common prefix of at least four ASCII characters with no more than two unmatched final characters on either item. This is a display-level similarity probe: EVA characters need not represent Latin letters, sound units or morphemes. Testing all tokens in the entire target body favors possible matches; there is no pre-identified target word. Comparison faces are not proven botanical negatives. A third possibility beyond correct/incorrect naming is that the two pictures play different roles and the prose does not mention a common name. The nine table rows represent only three proposed relations, not nine independent samples.

## Reproduce

Use the [same pinned data directory](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). The wrapper checks each input's hash and byte length. Node.js 18+, from this directory, DIR containing the three existing local files:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$DIR/$f"; done | diff - expected.jsonl
```

Each output line is [edition, three rows for 95/133/136]. A row is [candidate count including proposed target, exact proposed hit, exact other-face hits, relaxed proposed hit, relaxed other-face hits]. null means missing eligibility and must not be treated as failure; there were no nulls. The distributed replay was exercised in memory, not in a full shell session. Independently implemented computations returned the same aggregate table. Only derived counts and references are distributed, not the manuscript wording, images, or candidate lists.
